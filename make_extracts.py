"""Writes the Tableau extracts (tableau/*.csv) and the static chart for the README and report (report/chart.png)
from the named SQL queries on Neon. Run after helpers.py: .venv/bin/python make_extracts.py"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from helpers import run  # noqa: E402

ROOT = Path(__file__).parent
EXTRACTS = ["theme_share_by_month", "rating_by_month", "theme_trend", "negative_reviews", "kpi_overview"]


def main() -> None:
    for name in EXTRACTS:
        run(name).to_csv(ROOT / "tableau" / f"{name}.csv", index=False)

    t = run("theme_trend")
    t = t[t.app == "healthkart"].sort_values("share_recent")
    fig, ax = plt.subplots(figsize=(7.5, 3.2), dpi=160)
    y = range(len(t))
    ax.barh([i + 0.2 for i in y], t.share_prior, height=0.4, color="#b8c4ce", label="6 months before")
    ax.barh([i - 0.2 for i in y], t.share_recent, height=0.4, color="#007a7d", label="Last 6 full months")
    for i, (r, p) in enumerate(zip(t.share_recent, t.share_prior)):
        ax.text(r + 1, i - 0.2, f"{r:.1f}%", va="center", fontsize=8)
        ax.text(p + 1, i + 0.2, f"{p:.1f}%", va="center", fontsize=8, color="#5f6f7d")
    ax.set_yticks(list(y), t.label)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of HealthKart 1 and 2 star reviews that mention the theme")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(ROOT / "report" / "chart.png")
    print("wrote tableau extracts and report/chart.png")


if __name__ == "__main__":
    main()
