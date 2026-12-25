"""Scrape public App Store reviews (Apple's official RSS JSON feed, India store) into data/live/*.csv.

Apps: HealthKart, MuscleBlaze (HealthKart's own brand app) and Nutrabay (closest competitor, per RESEARCH.md).
Reviewer names are dropped, and so are titles (some are just the reviewer's name): we keep rating, text,
app version and date.
Run: .venv/bin/python scraper/scrape.py
"""
import csv
from datetime import datetime, timezone
from pathlib import Path

try:
    from scraper import polite
except ImportError:  # run as a script
    import polite

OUT = Path(__file__).resolve().parent.parent / "data" / "live"
APPS = {"healthkart": 995933852, "muscleblaze": 6446626402, "nutrabay": 1583551779}
FEED = "https://itunes.apple.com/in/rss/customerreviews/page={page}/id={id}/sortby=mostrecent/json"
LOOKUP = "https://itunes.apple.com/lookup?id={id}&country=in"


def save(name: str, rows: list[dict]) -> Path:
    """Write rows to data/live/<name>.csv with a fetched_at column."""
    if not rows:
        raise SystemExit(f"{name}: no rows scraped; the page may have changed")
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    path = OUT / f"{name}.csv"
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[*rows[0].keys(), "fetched_at"])
        w.writeheader()
        w.writerows({**r, "fetched_at": stamp} for r in rows)
    return path


def reviews(app: str, app_id: int) -> list[dict]:
    rows = []
    for page in range(1, 11):  # the feed serves at most 10 pages of 50
        entries = polite.get(FEED.format(page=page, id=app_id)).json()["feed"].get("entry", [])
        if isinstance(entries, dict):  # a single entry comes back as an object
            entries = [entries]
        if not entries:
            break
        for e in entries:
            if "im:rating" not in e:  # first entry on some pages is the app itself
                continue
            rows.append({
                "app": app,
                "review_id": e["id"]["label"],
                "date": e["updated"]["label"][:10],
                "rating": int(e["im:rating"]["label"]),
                "app_version": e["im:version"]["label"],
                "text": " ".join(e["content"]["label"].split()),
            })
    return rows


def main() -> None:
    all_reviews, apps = [], []
    for app, app_id in APPS.items():
        rows = reviews(app, app_id)
        print(f"{app}: {len(rows)} reviews, {min(r['date'] for r in rows)} to {max(r['date'] for r in rows)}")
        all_reviews += rows
        a = polite.get(LOOKUP.format(id=app_id)).json()["results"][0]
        apps.append({
            "app": app,
            "app_id": app_id,
            "name": a["trackName"],
            "seller": a["sellerName"],
            "avg_rating": round(a["averageUserRating"], 2),
            "rating_count": a["userRatingCount"],
            "current_version": a["version"],
        })
    assert len({r["review_id"] for r in all_reviews}) == len(all_reviews), "duplicate review ids"
    print(save("reviews", all_reviews))
    print(save("apps", apps))


if __name__ == "__main__":
    main()
