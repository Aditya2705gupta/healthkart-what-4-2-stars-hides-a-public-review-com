-- Every query starts with "-- name: <query_name>". helpers.py runs them by name.
-- Postgres (Neon). helpers.py sets the search_path to this project's schema, so use bare table names.
-- Tables: reviews (live App Store reviews), apps (live store rating), theme_rules (one regex per theme),
-- hand_labels (100 reviews coded by hand), assumptions (labelled cost assumptions).
-- A review is "negative" at 1 or 2 stars. It carries every theme whose pattern matches its text.
-- "Last full month" is the month before the snapshot date, so a half-scraped month never leads.

-- name: kpi_overview
WITH s AS (
  SELECT app, COUNT(*) AS reviews, MIN(date) AS first_review, MAX(date) AS last_review,
         ROUND(AVG(rating), 2) AS sample_avg_rating,
         COUNT(*) FILTER (WHERE rating <= 2) AS negative_reviews,
         ROUND(100.0 * COUNT(*) FILTER (WHERE rating <= 2) / COUNT(*), 1) AS negative_pct,
         MAX(fetched_at) AS fetched_at
  FROM reviews
  GROUP BY app
), coded AS (
  SELECT r.app, COUNT(DISTINCT r.review_id) AS coded_negative
  FROM reviews r JOIN theme_rules t ON COALESCE(r.text, '') ~* t.pattern
  WHERE r.rating <= 2
  GROUP BY r.app
)
SELECT s.app, a.name, a.avg_rating AS store_rating, a.rating_count AS store_ratings, s.reviews,
       s.first_review, s.last_review, s.sample_avg_rating, s.negative_reviews, s.negative_pct,
       ROUND(100.0 * COALESCE(c.coded_negative, 0) / NULLIF(s.negative_reviews, 0), 1) AS coded_pct, s.fetched_at
FROM s JOIN apps a USING (app) LEFT JOIN coded c USING (app)
ORDER BY s.reviews DESC, s.app;

-- name: theme_share_by_month
WITH neg AS (
  SELECT app, date_trunc('month', date::date)::date AS month, COALESCE(text, '') AS text
  FROM reviews WHERE rating <= 2
), months AS (
  SELECT app, month, COUNT(*) AS neg_reviews FROM neg GROUP BY app, month
), hits AS (
  SELECT n.app, n.month, t.theme, COUNT(*) AS theme_reviews
  FROM neg n JOIN theme_rules t ON n.text ~* t.pattern
  GROUP BY n.app, n.month, t.theme
), grid AS (
  SELECT m.app, m.month, m.neg_reviews, t.theme, t.label, t.sort, COALESCE(h.theme_reviews, 0) AS theme_reviews
  FROM months m CROSS JOIN theme_rules t LEFT JOIN hits h USING (app, month, theme)
), w AS (
  SELECT *,
         LAG(100.0 * theme_reviews / neg_reviews) OVER (PARTITION BY app, theme ORDER BY month) AS prev_share,
         SUM(theme_reviews) OVER r3 AS theme_3m, SUM(neg_reviews) OVER r3 AS neg_3m
  FROM grid
  WINDOW r3 AS (PARTITION BY app, theme ORDER BY month RANGE BETWEEN INTERVAL '2 months' PRECEDING AND CURRENT ROW)
)
SELECT app, month, theme, label, sort, neg_reviews, theme_reviews,
       ROUND(100.0 * theme_reviews / neg_reviews, 1) AS share_pct,
       ROUND(100.0 * theme_reviews / neg_reviews - prev_share, 1) AS change_pp,
       ROUND(100.0 * theme_3m / neg_3m, 1) AS share_3m_pct
FROM w
ORDER BY app, month, sort;

-- name: rating_by_month
WITH last_full AS (
  SELECT (date_trunc('month', MAX(fetched_at)::timestamptz AT TIME ZONE 'UTC') - INTERVAL '1 month')::date AS m FROM reviews
), m AS (
  SELECT app, date_trunc('month', date::date)::date AS month, COUNT(*) AS reviews,
         ROUND(AVG(rating), 2) AS avg_rating, COUNT(*) FILTER (WHERE rating <= 2) AS neg_reviews,
         COUNT(*) FILTER (WHERE rating = 5) AS five_star
  FROM reviews GROUP BY 1, 2
), typical AS (
  SELECT app, PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY five_star) AS median_five_star FROM m GROUP BY app
)
SELECT m.app, m.month, m.reviews, m.avg_rating, m.neg_reviews, m.five_star,
       ROUND(100.0 * m.neg_reviews / m.reviews, 1) AS neg_pct,
       m.month > (SELECT l.m FROM last_full l) AS partial_month,
       ROUND((m.five_star / NULLIF(t.median_five_star, 0))::numeric, 1) AS five_star_vs_typical
FROM m JOIN typical t USING (app)
ORDER BY m.app, m.month;

-- name: theme_by_rating
WITH r AS (
  SELECT app, rating, COUNT(*) AS reviews FROM reviews GROUP BY app, rating
), h AS (
  SELECT r.app, r.rating, t.theme, COUNT(*) AS theme_reviews
  FROM reviews r JOIN theme_rules t ON COALESCE(r.text, '') ~* t.pattern
  GROUP BY 1, 2, 3
)
SELECT r.app, r.rating, r.reviews, t.theme, t.label, COALESCE(h.theme_reviews, 0) AS theme_reviews,
       ROUND(100.0 * COALESCE(h.theme_reviews, 0) / r.reviews, 1) AS share_pct
FROM r CROSS JOIN theme_rules t LEFT JOIN h USING (app, rating, theme)
ORDER BY r.app, r.rating, t.sort;

-- name: theme_trend
-- Last 6 full months against the 6 before: which complaint is growing, which is shrinking.
WITH last_full AS (
  SELECT (date_trunc('month', MAX(fetched_at)::timestamptz AT TIME ZONE 'UTC') - INTERVAL '1 month')::date AS m FROM reviews
), neg AS (
  SELECT r.app, r.review_id, COALESCE(r.text, '') AS text,
         CASE WHEN date_trunc('month', r.date::date) > l.m - INTERVAL '6 months' THEN 'recent' ELSE 'prior' END AS half
  FROM reviews r, last_full l
  WHERE r.rating <= 2 AND date_trunc('month', r.date::date) <= l.m
    AND date_trunc('month', r.date::date) > l.m - INTERVAL '12 months'
), tot AS (
  SELECT app, COUNT(*) FILTER (WHERE half = 'recent') AS neg_recent, COUNT(*) FILTER (WHERE half = 'prior') AS neg_prior
  FROM neg GROUP BY app
), hits AS (
  SELECT n.app, t.theme, COUNT(*) FILTER (WHERE half = 'recent') AS hit_recent, COUNT(*) FILTER (WHERE half = 'prior') AS hit_prior
  FROM neg n JOIN theme_rules t ON n.text ~* t.pattern GROUP BY 1, 2
), s AS (
  SELECT tot.app, t.theme, t.label, t.sort, tot.neg_recent, tot.neg_prior,
         COALESCE(h.hit_recent, 0) AS hit_recent, COALESCE(h.hit_prior, 0) AS hit_prior,
         ROUND(100.0 * COALESCE(h.hit_recent, 0) / NULLIF(tot.neg_recent, 0), 1) AS share_recent,
         ROUND(100.0 * COALESCE(h.hit_prior, 0) / NULLIF(tot.neg_prior, 0), 1) AS share_prior
  FROM tot CROSS JOIN theme_rules t LEFT JOIN hits h ON h.app = tot.app AND h.theme = t.theme
)
SELECT s.*, share_recent - share_prior AS change_pp,
       RANK() OVER (PARTITION BY app ORDER BY share_recent DESC NULLS LAST) AS rank_recent,
       CASE WHEN share_recent - share_prior >= 5 THEN 'growing'
            WHEN share_recent - share_prior <= -5 THEN 'shrinking' ELSE 'flat' END AS direction
FROM s
ORDER BY app, rank_recent, sort;

-- name: worst_month
-- Per theme, the full month (of the last 12, with at least 5 negative reviews) where it took the largest share.
WITH last_full AS (
  SELECT (date_trunc('month', MAX(fetched_at)::timestamptz AT TIME ZONE 'UTC') - INTERVAL '1 month')::date AS m FROM reviews
), neg AS (
  SELECT app, date_trunc('month', date::date)::date AS month, COALESCE(text, '') AS text
  FROM reviews, last_full l
  WHERE rating <= 2 AND date_trunc('month', date::date) <= l.m AND date_trunc('month', date::date) > l.m - INTERVAL '12 months'
), months AS (
  SELECT app, month, COUNT(*) AS neg_reviews FROM neg GROUP BY 1, 2 HAVING COUNT(*) >= 5
), hits AS (
  SELECT n.app, n.month, t.theme, t.label, COUNT(*) AS theme_reviews
  FROM neg n JOIN theme_rules t ON n.text ~* t.pattern GROUP BY 1, 2, 3, 4
), ranked AS (
  SELECT h.*, m.neg_reviews, ROUND(100.0 * h.theme_reviews / m.neg_reviews, 1) AS share_pct,
         ROW_NUMBER() OVER (PARTITION BY h.app, h.theme ORDER BY 1.0 * h.theme_reviews / m.neg_reviews DESC, h.theme_reviews DESC, h.month DESC) AS rn
  FROM hits h JOIN months m USING (app, month)
)
SELECT app, theme, label, month, neg_reviews, theme_reviews, share_pct
FROM ranked WHERE rn = 1
ORDER BY app, share_pct DESC;

-- name: negative_reviews
-- Every 1 and 2 star review with its themes, newest first: the example wording behind each cell.
SELECT r.app, r.review_id, r.date, date_trunc('month', r.date::date)::date AS month, r.rating,
       COALESCE(string_agg(t.theme, ',' ORDER BY t.sort), '') AS themes,
       LEFT(COALESCE(r.text, ''), 320) AS text
FROM reviews r LEFT JOIN theme_rules t ON COALESCE(r.text, '') ~* t.pattern
WHERE r.rating <= 2
GROUP BY r.app, r.review_id, r.date, r.rating, r.text
ORDER BY r.app, r.date DESC, r.review_id;

-- name: coder_accuracy
-- The regex coder against hand labels. "rules_written" is the HealthKart sample read while writing the
-- rules (optimistic); "held_out" is a MuscleBlaze sample labelled before the coder ever ran on it.
WITH p AS (
  SELECT h.split, t.theme, t.sort, h.text ~* t.pattern AS predicted,
         CASE t.theme WHEN 'delivery' THEN h.delivery WHEN 'refund' THEN h.refund WHEN 'support' THEN h.support
                      WHEN 'authenticity' THEN h.authenticity WHEN 'app' THEN h.app END = 1 AS actual
  FROM hand_labels h CROSS JOIN theme_rules t
)
SELECT split, COALESCE(theme, 'all') AS theme, MIN(sort) AS sort,
       COUNT(*) FILTER (WHERE actual) AS labelled,
       COUNT(*) FILTER (WHERE predicted AND actual) AS true_pos,
       COUNT(*) FILTER (WHERE predicted AND NOT actual) AS false_pos,
       COUNT(*) FILTER (WHERE NOT predicted AND actual) AS false_neg,
       ROUND(100.0 * COUNT(*) FILTER (WHERE predicted AND actual) / NULLIF(COUNT(*) FILTER (WHERE predicted), 0), 1) AS precision_pct,
       ROUND(100.0 * COUNT(*) FILTER (WHERE predicted AND actual) / NULLIF(COUNT(*) FILTER (WHERE actual), 0), 1) AS recall_pct,
       ROUND(100.0 * COUNT(*) FILTER (WHERE predicted = actual) / COUNT(*), 1) AS agreement_pct
FROM p
GROUP BY GROUPING SETS ((split, theme), (split))
ORDER BY split, theme IS NULL, MIN(sort);

-- name: largest_theme_cost
-- Per 1,000 orders that go wrong, using the last 12 full months: the theme mix from negative reviews
-- (assumes reviewers' complaints mirror problem orders), times the labelled assumptions.
WITH last_full AS (
  SELECT (date_trunc('month', MAX(fetched_at)::timestamptz AT TIME ZONE 'UTC') - INTERVAL '1 month')::date AS m FROM reviews
), neg AS (
  SELECT r.app, r.review_id, COALESCE(r.text, '') AS text
  FROM reviews r, last_full l
  WHERE r.rating <= 2 AND date_trunc('month', r.date::date) <= l.m AND date_trunc('month', r.date::date) > l.m - INTERVAL '12 months'
), tagged AS (
  SELECT n.app, n.review_id, t.theme, t.label FROM neg n JOIN theme_rules t ON n.text ~* t.pattern
), per_theme AS (
  SELECT t.app, t.theme, t.label, COUNT(*) AS theme_reviews,
         COUNT(*) FILTER (WHERE EXISTS (SELECT 1 FROM tagged x WHERE x.review_id = t.review_id AND x.theme = 'refund')) AS with_refund
  FROM tagged t GROUP BY 1, 2, 3
), a AS (
  SELECT MAX(value) FILTER (WHERE name = 'avg_order_value_rs') AS aov,
         MAX(value) FILTER (WHERE name = 'contacts_per_issue') AS contacts
  FROM assumptions
), ranked AS (
  SELECT p.*, (SELECT COUNT(*) FROM neg WHERE neg.app = p.app) AS neg_reviews,
         RANK() OVER (PARTITION BY p.app ORDER BY p.theme_reviews DESC) AS rnk
  FROM per_theme p
)
SELECT r.app, r.theme, r.label, r.neg_reviews, r.theme_reviews, r.with_refund,
       ROUND(100.0 * r.theme_reviews / r.neg_reviews, 1) AS share_pct,
       ROUND(1000.0 * r.theme_reviews / r.neg_reviews) AS issues_per_1000,
       ROUND(1000.0 * r.theme_reviews / r.neg_reviews * a.contacts) AS contacts_per_1000,
       ROUND(1000.0 * r.with_refund / r.neg_reviews * a.aov) AS refund_rs_per_1000,
       a.aov AS avg_order_value_rs, a.contacts AS contacts_per_issue
FROM ranked r, a
WHERE r.rnk = 1
ORDER BY r.app;
