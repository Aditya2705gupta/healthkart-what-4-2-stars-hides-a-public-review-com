"""The two small tables the audit needs besides the live reviews. Fixed content, so it reproduces exactly.

- data/theme_rules.csv: the review coder. One Postgres regex per theme; SQL tags a review with every theme whose
  pattern matches its text (case-insensitive), so a review can carry several themes. `\\y` is a word boundary.
  The five themes come from RESEARCH.md (delivery failure, refund friction, unreachable support, authenticity
  anxiety, and the app itself, which positive reviews praise). Scored against hand labels in data/hand_labels.csv.
- data/assumptions.csv: the labelled assumptions behind the cost estimate. None of these are HealthKart numbers.

The reviews themselves are live: data/live/reviews.csv from scraper/scrape.py.
"""
import csv
from pathlib import Path

DATA = Path(__file__).parent / "data"

THEMES = [
    ("delivery", "Delivery late or failed",
     r"deliver|shipment|shipped|courier|dispatch|not (yet )?received|never (came|arrived|received)|haven.t received"
     r"|didn.t (get|receive|send)|\ydelay|\ylate\y|serviceab|operational issue|cancel|\ytrack|blue ?dart|delhivery"
     r"|\yrto\y|ni aaya|nahi aaya|in process"),
    ("refund", "Refund or return",
     r"refund|money (back|stuck|refunded)|my money|reimburs|\yreturn|replacement|exchange|pick ?up|cash ?back"),
    ("support", "Support unreachable",
     r"customer (care|service|support)|support|help ?line|help cent|call cent|call option|chat|complain|e-?mail"
     r"|\ymails?\y|\yagents?\y|executive|ticket|escalat|no response|not respond|no one|no reply|contact"
     r"|reach (out|you|them)|follow(ing)? up|resolution|redressal|clich|copy paste|no action|koi action"),
    ("authenticity", "Fake, expired or wrong product",
     r"fake(?! promise| rating| review)|duplicate|counterfeit|\yoriginal|authentic|expir|\yseal|tamper|batch"
     r"|wrong (item|product|protein|flavou?r)|different (product|flavou?r)|instead of|damage|al(ready|rdy) used"
     r"|opened|open product|waste material|altered|barcode|filthy|dusty|wheat flour|lab test"),
    ("app", "App, payment or checkout",
     r"payment (page|fail|gateway|issue|not)|not able to (make )?pay|unable to pay|card payments?"
     r"|payment\w* (were |was |got )?deducted|crash|\ybug|glitch|\ylog ?in\y|sign ?in|coupon|promo ?code"
     r"|not working|\yslow\y|loading|\yhang|interface|\yui\y|checkout|notification|\ysms\y|whatsapp|optimi[sz]ed"
     r"|search|option to (change|cancel)"),
]

# Labelled assumptions for "what the largest theme costs", per 1,000 orders that go wrong. The prototype lets
# the reader change both. Neither is a HealthKart number: RESEARCH.md has no order value or contact count.
ASSUMPTIONS = [
    ("avg_order_value_rs", 2000, "Assumption: a typical supplement order (about one whey tub). Not a HealthKart figure."),
    ("contacts_per_issue", 3, "Assumption: reviewers describe raising the same issue several times before it closes."),
]


def generate() -> Path:
    DATA.mkdir(exist_ok=True)
    out = DATA / "theme_rules.csv"
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["theme", "label", "sort", "pattern"])
        for n, (theme, label, pattern) in enumerate(THEMES, 1):
            w.writerow([theme, label, n, pattern])
    with (DATA / "assumptions.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "value", "note"])
        w.writerows(ASSUMPTIONS)
    return out


if __name__ == "__main__":
    print(f"wrote {generate()}")
