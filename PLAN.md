# Plan: What 4.2 stars hides

## Who uses it
The product or customer experience manager at HealthKart who has to pick the next fix: delivery communication,
refunds, or authenticity proof. They need counts by month, not a few loud anecdotes.

## The one question
Which complaint theme takes the largest share of 1 and 2 star app reviews, and is it growing or shrinking?

## Data
- Live: `data/live/reviews.csv`, the most recent public App Store (India) reviews from Apple's RSS feed for
  HealthKart, MuscleBlaze (HealthKart's own brand app) and Nutrabay (closest competitor in RESEARCH.md). Rating,
  text, app version, date, `fetched_at`. No reviewer names. `data/live/apps.csv`: store rating and rating count.
- Google Play has no public feed we may fetch, so the Play numbers (about 4.2 stars, about 120K ratings) are
  scale anchors from RESEARCH.md only.
- `data/theme_rules.csv` (from `generate_dataset.py`): one Postgres regex per theme. Five themes from RESEARCH.md:
  delivery, refund or return, support unreachable, fake or wrong product, app or payment.
- `data/hand_labels.csv`: 100 negative reviews labelled by hand. 60 HealthKart (read while writing the rules) and
  40 MuscleBlaze (held out, labelled before the coder ran on them).
- `data/assumptions.csv`: order value and contacts per issue for the cost estimate, labelled as assumptions.

## Analysis
- SQL codes reviews by joining `reviews` to `theme_rules` on `text ~* pattern` (multi-label), so the weekly
  refresh re-codes new reviews with no Python step.
- Queries: totals per app, theme share by month (LAG change, 3-month rolling window), rating by month (5-star
  bursts against the median month), theme by star rating, last 6 full months against the 6 before (RANK,
  growing/shrinking), worst month per theme (ROW_NUMBER), every negative review with its themes, coder accuracy
  against hand labels (GROUPING SETS), and the largest theme's cost per 1,000 problem orders.
- Model: the regex coder, scored on the held-out set (precision and recall per theme). An LLM coder is the next
  step; the hand-labelled set is what it has to beat.

## Prototype screen
Stage band with the headline number and a Today/Fix flowchart. Customer view: a late prepaid order in the
HealthKart app, today (chat repeats "24 to 48 hours") against the fix (the app shows the delay, a complaint
gets a ticket, refund in one tap). Team view: a theme by month heatmap that recomputes for the chosen app and
period, example wording for the tapped cell, cost sliders, coder accuracy, and "Check the numbers".

## Test scenarios (different from the main data)
1. A month where no negative review mentions refunds: refund share is 0, not missing, and the month still counts.
2. Delivery complaints jump in the last full month: the trend query marks delivery "growing" and the worst
   month is that month; a half-scraped current month is never picked.
3. A review that matches two themes counts in both, a review with no theme words counts in none, and positive
   reviews never enter the negative shares.

## Headline number
Share of HealthKart's 1 and 2 star reviews in the last 12 full months that mention a late or failed delivery
(from `largest_theme_cost`), with its change over the last 6 months (from `theme_trend`).
