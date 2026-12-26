# Late delivery is behind most of HealthKart's 1 and 2 star reviews, and its share is rising

An independent project on **HealthKart**, built with public information by Aditya Gupta, B.Tech, NSUT.
It is not affiliated with or endorsed by HealthKart.

**Live prototype:** https://healthkart-what-4-2-stars-hides-a-p.vercel.app  ·  **Report:** [report/report.pdf](report/report.pdf)

> Live data: public App Store (India) reviews, fetched 25 Dec 2026 through Apple's RSS feed, with no reviewer names.
> The theme coding is mine (regex rules, checked against 100 hand-labelled reviews). The cost figures use two
> labelled assumptions, not HealthKart numbers.

![Theme share of HealthKart 1 and 2 star reviews, last 6 full months against the 6 before](report/chart.png)

## Problem

HealthKart's Android app holds about 4.2 stars from about 120K ratings
([Google Play](https://play.google.com/store/apps/details?id=com.healthkart.healthkart&hl=en_SG)), and its iOS
app holds 4.48 from 25,280 ratings (App Store, fetched 25 Dec 2026). An average like that hides the problems.
Of the 500 most recent written App Store reviews, 37.6% give 1 or 2 stars and their average is 3.41. Research on
the app's reviews names four complaint themes: delivery failure, unreachable support, refunds that take weeks,
and fake or expired product
([AppBrain](https://www.appbrain.com/app/healthkart-fitness-for-all/com.healthkart.healthkart),
[Quash, Oct 2026](https://quashbugs.com/release-health/healthkart)). No public source says how big each one
is, or which way each is moving, so a team can't rank the fixes.

## The customer

The product or customer experience manager who has to choose the next fix: delivery communication, refunds or
authenticity proof. The person they're fixing it for is a customer like this one:

1. Pays in advance for a supplement order. The app promises a date.
2. The date passes. Tracking still says "Out for delivery".
3. Opens help. The chat assistant replies "24 to 48 hours". There is no call option and no complaint button.
4. Asks again and gets the same reply. The order is later cancelled or arrives late.
5. Leaves a 1 star review.

> "I placed my order on 3rd December and paid the full amount in advance. The promised delivery date was 12th
> December, but my order was never delivered... there is no proper complaint option or customer support to
> resolve this issue." ([Google Play, Dec 2026](https://play.google.com/store/apps/details?id=com.healthkart.healthkart&hl=en_SG))

The same reviews also contain the counterweight: "the app is simple to use, product options are great, and
everything is well-organized" ([Google Play, Nov 2026](https://play.google.com/store/apps/details?id=com.healthkart.healthkart&hl=en_SG)).
In this sample, the app itself (screens, payment, coupons) comes up in only 8.2% of negative reviews.

## Business questions

- Which complaint theme takes the largest share of 1 and 2 star reviews, and is it growing or shrinking?
- Which month was worst for each theme, and what did reviewers actually write?
- What do 1 star reviews mention that 5 star reviews don't?
- Does the same method work on HealthKart's own brand app (MuscleBlaze) and on a competitor (Nutrabay)?
- What could the largest theme cost in support contacts and refunds, under stated assumptions?

## Findings

All figures are for HealthKart's App Store reviews over the last 12 full months (Dec 2025 to Nov 2026, 73
negative reviews) unless marked otherwise.

1. **Delivery leads: 58.9%** of 1 and 2 star reviews (43 of 73) mention a late or failed delivery. Next come
   support unreachable at 42.5%, fake, expired or wrong product at 32.9%, refund or return at 23.3%, and
   app or payment at 8.2%. One review can mention several themes.
2. **Delivery and support are rising, refunds and authenticity are falling.** Compared with the 6 months before,
   the last 6 full months show delivery at 55.3% → 62.9% and support at 39.5% → 45.7%. Refund fell from 28.9% to
   17.1% and authenticity from 36.8% to 28.6%. Each half has fewer than 40 reviews, so a 6 to 8 point move is
   within noise. The order is the stable result: delivery was first in both halves.
3. **Delivery and support go together.** 25 of the 43 delivery reviews also mention support. The complaint
   reads as "late, and nobody to ask", not only "late".
4. **Worst month: July 2026.** All 7 negative reviews that month mention delivery, and 5 of the 7 mention
   support.
5. **The average hides a burst.** January 2026 had 79 five star reviews, 11.3 times the median month. The share
   of reviews at 1 or 2 stars fell to 2.4% that month and was back to 58.8% by March. This is why the audit
   tracks theme share within negative reviews rather than the rating.
6. **Topic is not sentiment.** Delivery words appear in 51.1% of 5 star reviews ("fast delivery"), so the
   scorecard counts themes only inside 1 and 2 star reviews.
7. **Same method, other apps.** For MuscleBlaze, support unreachable is the largest theme in the last 6 months
   (79.3% of 29 reviews, up from 42.3%). For Nutrabay, delivery leads at 73.9% of 23 reviews.
8. **What the largest theme could cost.** Suppose 1,000 orders go wrong and they split like the negative reviews.
   Then 589 involve delivery. At 3 contacts per issue that is 1,767 support contacts. 9 of the 43 delivery
   reviews also ask for a refund, so at a Rs 2,000 order value about Rs 2.47 lakh sits in refunds. Both inputs
   are assumptions and can be changed in the prototype.
9. **The coder is good on the big themes and weak on authenticity.** On 40 held-out MuscleBlaze reviews it
   reaches 86.6% precision and 90.6% recall overall. Delivery scores 95.8% precision and 95.8% recall, and support
   96.3% and 89.7%. Authenticity scores only 37.5% precision: "fake" also gets used for fake delivery messages and
   fake service.

## Recommendations

| Change | Owner | Expected impact (this sample) | How to test |
|---|---|---|---|
| When the promised date passes, show the delay on the order screen. Offer "Raise a complaint", which gives a ticket number and a reply time, and "Cancel and refund now" | Product manager, post-order experience | Targets the theme in 58.9% of negative reviews, and the 25 of 43 where support also failed | A/B on prepaid orders past their promised date. Metric: share of those orders followed by a 1 or 2 star review. Guardrail: cancellation rate |
| Run this scorecard monthly and review the delivery and support shares alongside the rating | Customer experience lead | Catches a month like July 2026 (7 of 7 negative reviews on delivery) in the next review instead of later | Two months in shadow mode. Check that flagged months match support ticket spikes |
| Don't lead with authenticity proof yet. Fix the coder's "fake" rule first, then re-rank | Analyst owning the audit | Authenticity shrank from 36.8% to 28.6% and the coder over-counts it on held-out reviews | Re-score on a new hand-labelled set. Ship the rule change only if authenticity precision passes 80% |
| Replace the regex coder with a language model coder | Data team | Better recall on Hinglish and indirect wording | Must beat 86.6% precision and 90.6% recall on `data/hand_labels.csv` before it replaces the rules |

## Product thinking

- **Why this first:** the team can't choose between delivery messaging, refunds and authenticity proof until
  it knows which complaint is largest and which way each is moving. Counting comes before fixing.
- **Success metric:** delivery share of 1 and 2 star reviews by month, read alongside the store rating.
  **Guardrail:** total negative reviews per month. A shrinking delivery share means nothing if the count of angry
  reviews rises.
- **Smallest version worth shipping:** one scorecard page with the theme by month grid, the worst month marked,
  and the reviews behind each cell. No dashboard sprawl and no sentiment score.
- **Trade-off:** public reviews over-represent unhappy customers, and the App Store feed serves only the 500
  most recent. So the audit ranks problems against each other and never claims to measure all customers. I chose
  ranking honesty over a bigger-sounding number.
- **Test next:** label 100 Google Play reviews by hand, since Android is the larger base, and check that the
  ranking holds there.

## SQL queries

| Query | Purpose | Rows |
|---|---|---|
| `kpi_overview` | Store rating, reviews scraped, share at 1 or 2 stars, share the coder could code, per app | 3 |
| `theme_share_by_month` | The heatmap: theme share of negative reviews per month, LAG change, 3-month rolling window | 425 |
| `rating_by_month` | Average stars and negative share per month, 5 star count against the median month | 97 |
| `theme_by_rating` | Theme mentions by star rating (topic is not sentiment) | 75 |
| `theme_trend` | Last 6 full months against the 6 before, RANK, growing or shrinking | 15 |
| `worst_month` | Each theme's worst full month with 5 or more negative reviews (ROW_NUMBER) | 14 |
| `negative_reviews` | Every 1 and 2 star review with its themes, the example wording behind each cell | 392 |
| `coder_accuracy` | Precision and recall per theme against hand labels, rules sample and held-out sample (GROUPING SETS) | 12 |
| `largest_theme_cost` | Largest theme per app, support contacts and refund rupees per 1,000 problem orders | 3 |

## Walkthrough

1. Customer view, "With the fix" is selected. Tap **Raise a complaint** in the phone. The order shows "6 days
   late", and the complaint gets ticket HK-58213 with a reply time.
2. Tap **Cancel and refund now**. The refund shows a date.
3. Tap **Today's app**, then **Need help** and **Ask again**. The assistant repeats "24 to 48 hours" and there is
   no complaint option. A real 1 star review appears.
4. Flip the switch to the **HealthKart team view**. You see the store rating, the written-review average, the
   share at 1 or 2 stars and the largest theme. Below is a theme by month grid with the worst month outlined.
5. Tap a cell to read the reviews behind it. Change **App** to MuscleBlaze or Nutrabay, or **Period** to 6
   months. The grid, the ranking and the "vs months before" badges recompute. For 12 months, the earlier
   window starts at the first scraped review (Feb 2025), so it holds 10 months, not 12.
6. Drag the **order value** and **contacts per issue** sliders to see what the largest theme costs under your
   assumptions.
7. **Check the numbers** links each figure to its SQL lines and CSV file.

## Tested with

`tests/test_project.py` loads three small made-up review sets into a scratch schema on Neon and runs the real
queries on them. All pass.

1. **A month with no refund complaints.** The refund share is 0, not missing. The month still counts 4 negative
   reviews, and the change against October (all refunds) is −100 points.
2. **Delivery jumps in the last full month.** `theme_trend` marks delivery "growing" and ranks it first.
   `worst_month` picks November, not the half-scraped December, which has the same 100% share.
3. **Multi-theme and positive reviews.** "Late delivery and no refund yet" counts as delivery and refund. "bad"
   counts as neither, so 50% of the negatives are coded. Three 5 star "fast delivery" reviews never enter the
   negative shares.

Plus: the data reproduces, every query returns rows on the real data, and the headline cost arithmetic matches.

## How I used AI

Claude (an AI assistant) wrote the scraper changes, SQL, tests, prototype and this README from my brief and
RESEARCH.md. It also proposed the regex rules after reading HealthKart's negative reviews, and typed the hand
labels for the 100-review check set. I checked the labels by reading each review against its five yes/no
columns in `data/hand_labels.csv`.

The check is honest about what it can prove. The 60 HealthKart reviews were read while the rules were written,
so their 88.3% precision is optimistic. The 40 MuscleBlaze reviews were labelled before the coder ever ran on
them, and those are the numbers I quote. One correction: the first authenticity rule matched any "fake", which
tagged "fake promises" and "clearly fake ratings" as product complaints. I added a negative lookahead for
promise, rating and review. The held-out set shows the problem isn't fully solved ("fake delivery timelines",
"fake service"), and the findings say so.

## Decisions

- **App Store, not Google Play.** Google's terms forbid automated access to Play store pages, so they're on
  the "Not allowed" list for this project's scraper. Apple's RSS feed is official and public. The Play figures (about 4.2
  stars, about 120K ratings, about 9.1 million installs) are used only as scale anchors from RESEARCH.md.
- **MuscleBlaze and Nutrabay included.** MuscleBlaze is HealthKart's own brand app, and Nutrabay is the closest
  competitor in RESEARCH.md. They show the method carries across the cluster, and MuscleBlaze provides a
  held-out set the rules were never tuned on.
- **Coding in SQL, not Python.** The rules live in `data/theme_rules.csv`, and SQL tags reviews with `~*`. The
  weekly refresh re-runs the scraper and reloads the tables, so new reviews get coded without a Python step.
- **Multi-label, 1 and 2 stars only.** A review can raise several complaints, so shares add to more than
  100%. 3 star reviews (9 in the sample) are left out to keep "negative" unambiguous.
- **Full months only for trends.** The month being scraped is shown with a * but never used for a trend or a
  worst month.
- **Cost per 1,000 problem orders.** RESEARCH.md has no order volume, complaint rate or order value for
  HealthKart, so I report per 1,000 orders that go wrong and keep order value and contacts per issue as labelled
  slider assumptions.
- **Font.** I couldn't read healthkart.com's CSS without web access, so the page uses Roboto, a neutral
  e-commerce sans. Swap it if the site's font differs.
- **The phone mock** uses a sample order for a MuscleBlaze product named on HealthKart's site. Its dates match
  the real Google Play review quoted above, and Rs 2,000 is the same order-value assumption as the cost panel.

## Limitations

- The App Store feed serves only the 500 most recent reviews per app. For HealthKart that reaches back to Feb
  2025, and monthly counts are small (2 to 23 negative reviews), so read single months with care.
- iOS reviewers aren't the whole customer base. Android is far larger (about 120K Play ratings against 25,280 on
  the App Store), and its review mix may differ.
- Public reviews over-represent unhappy customers. The audit ranks themes against each other. It doesn't measure
  how many orders fail.
- The regex coder misses indirect wording and some Hinglish, and over-counts authenticity (37.5% precision on
  held-out reviews). One person labelled the check set, so there was no second labeller to measure agreement.
- The cost figures rest on two assumptions (order value, contacts per issue) and on reviewers' complaints
  mirroring problem orders.

## Reproduce

Needs a Postgres connection string in `.env` as `DATABASE_URL` (a free Neon database works).

```bash
pip install -r requirements.txt
python scraper/scrape.py        # optional: fetches fresh reviews into data/live/ (else uses the snapshot)
python generate_dataset.py      # writes data/theme_rules.csv and data/assumptions.csv
python helpers.py               # loads the CSVs into Postgres and runs every query in sql/queries.sql
python make_extracts.py         # Tableau extracts and report/chart.png
python -m pytest -q
```
