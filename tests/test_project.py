import os
import sys
from pathlib import Path

import pandas as pd
import pytest
from sqlalchemy import text

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from generate_dataset import generate  # noqa: E402
from helpers import SCHEMA, engine, load, queries, run  # noqa: E402

needs_db = pytest.mark.skipif(not os.environ.get("DATABASE_URL") and not (ROOT / ".env").exists(),
                              reason="needs DATABASE_URL (Neon)")
FETCHED = "2026-12-20T00:00:00+00:00"  # so the last full month is November 2026


def test_data_reproduces():
    assert generate().read_text() == generate().read_text()


def test_queries_are_named():
    assert queries(), "sql/queries.sql has no '-- name:' queries"


@needs_db
def test_every_query_runs_on_neon():
    generate()
    load()
    for name in queries():
        assert len(run(name)), f"{name} returned no rows"


@needs_db
def test_key_metrics():
    shares = run("theme_share_by_month")
    assert shares.share_pct.between(0, 100).all()
    cost = run("largest_theme_cost").set_index("app")
    trend = run("theme_trend")
    hk = trend[trend.app == "healthkart"]
    assert len(cost) == 3 and cost.loc["healthkart", "issues_per_1000"] <= 1000
    assert hk[hk.rank_recent == 1].share_recent.iloc[0] == hk.share_recent.max()
    assert cost.loc["healthkart", "issues_per_1000"] == round(1000 * cost.loc["healthkart", "theme_reviews"] / cost.loc["healthkart", "neg_reviews"])
    acc = run("coder_accuracy")
    assert set(acc.split) == {"held_out", "rules_written"}


# ---- Scenarios on small made-up review sets, loaded into a separate schema ----

def review(app, day, rating, words, n=1):
    return [{"app": app, "review_id": f"{app}-{day}-{rating}-{words[:12]}-{i}", "date": day, "rating": rating,
             "app_version": "1.0", "text": words, "fetched_at": FETCHED} for i in range(n)]


def run_scenario(rows, names):
    """Load rows as the reviews table into a scratch schema with the real rules, run the named queries."""
    generate()
    eng, schema = engine(), f"{SCHEMA}_scenario"
    tables = {
        "reviews": pd.DataFrame(rows),
        "apps": pd.DataFrame([{"app": "testapp", "app_id": 1, "name": "Test", "seller": "x", "avg_rating": 4.5,
                               "rating_count": 100, "current_version": "1.0", "fetched_at": FETCHED}]),
        "theme_rules": pd.read_csv(ROOT / "data" / "theme_rules.csv"),
        "assumptions": pd.read_csv(ROOT / "data" / "assumptions.csv"),
        "hand_labels": pd.read_csv(ROOT / "data" / "hand_labels.csv"),
    }
    with eng.begin() as con:
        con.execute(text(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE'))
        con.execute(text(f'CREATE SCHEMA "{schema}"'))
        for name, df in tables.items():
            df.to_sql(name, con, schema=schema, index=False)
    try:
        out = {}
        with eng.begin() as con:
            con.execute(text(f'SET LOCAL search_path TO "{schema}"'))
            for n in names:
                out[n] = pd.read_sql(text(queries()[n]), con)
        return out
    finally:
        with eng.begin() as con:
            con.execute(text(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE'))


@needs_db
def test_scenario_month_with_no_refund_complaints():
    rows = (review("testapp", "2026-11-05", 1, "late delivery again", 2)
            + review("testapp", "2026-11-09", 1, "customer care gives no response", 2)
            + review("testapp", "2026-10-03", 2, "refund still pending", 2))
    s = run_scenario(rows, ["theme_share_by_month"])["theme_share_by_month"]
    nov = s[s.month.astype(str) == "2026-11-01"].set_index("theme")
    assert nov.loc["refund", "share_pct"] == 0 and nov.loc["refund", "neg_reviews"] == 4
    assert nov.loc["delivery", "share_pct"] == 50
    assert nov.loc["refund", "change_pp"] == -100  # October was all refunds


@needs_db
def test_scenario_delivery_jumps_in_last_full_month():
    rows = (review("testapp", "2026-03-10", 1, "late delivery", 1) + review("testapp", "2026-03-11", 1, "fake product", 5)
            + review("testapp", "2026-11-10", 1, "order never delivered", 6)
            + review("testapp", "2026-12-15", 1, "courier delay", 6))  # December is still being scraped
    s = run_scenario(rows, ["theme_trend", "worst_month"])
    trend = s["theme_trend"].set_index("theme")
    assert trend.loc["delivery", "direction"] == "growing" and trend.loc["delivery", "rank_recent"] == 1
    worst = s["worst_month"].set_index("theme")
    assert str(worst.loc["delivery", "month"]) == "2026-11-01"


@needs_db
def test_scenario_multi_theme_and_positive_reviews():
    rows = (review("testapp", "2026-11-02", 1, "Late delivery and no refund yet")
            + review("testapp", "2026-11-03", 2, "bad")
            + review("testapp", "2026-11-04", 5, "fast delivery, genuine product", 3))
    s = run_scenario(rows, ["negative_reviews", "kpi_overview", "theme_share_by_month"])
    neg = s["negative_reviews"].set_index("text")
    assert len(neg) == 2
    assert neg.loc["Late delivery and no refund yet", "themes"] == "delivery,refund"
    assert neg.loc["bad", "themes"] == ""
    assert s["kpi_overview"].coded_pct.iloc[0] == 50
    month = s["theme_share_by_month"].set_index("theme")
    assert month.loc["delivery", "share_pct"] == 50 and month.loc["delivery", "neg_reviews"] == 2
