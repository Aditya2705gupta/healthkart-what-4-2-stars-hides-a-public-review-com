# Tableau dashboard spec: HealthKart review complaint scorecard

Aditya publishes this on Tableau Public from the extracts in this folder. `make_extracts.py` writes them from
the named SQL queries, so they match the prototype.

- **Data source:** `theme_share_by_month.csv` (main, one row per app, month and theme). Relate
  `rating_by_month.csv` on `app` + `month`, and `negative_reviews.csv` on `app` + `month` (its `themes` column
  is comma-separated: use `CONTAINS([themes], [theme])` in a calculated field). `theme_trend.csv` and
  `kpi_overview.csv` stand alone, joined on `app`.
- **Parameters and filters:** `App` (single value list: healthkart, muscleblaze, nutrabay; default healthkart),
  applied to every sheet. `Month` relative filter: last 12 full months (exclude the month where
  `rating_by_month.partial_month` is true).

## Sheets

1. **Heatmap:** rows `label` (sorted by SUM(theme_reviews) descending), columns MONTH(`month`), colour
   SUM(theme_reviews)/SUM(neg_reviews) (teal sequential, 0–100%), label the same as a percentage. Tooltip: theme
   reviews of negative reviews.
2. **Trend bars:** `theme_trend.csv`, rows `label`, columns `share_prior` and `share_recent` side by side (grey
   and teal), colour by `direction` on the label.
3. **Rating line:** `rating_by_month.csv`, columns MONTH(`month`), rows AVG(`avg_rating`) as a line and
   `neg_pct` as bars on a dual axis. Mark January 2026 with an annotation: "79 five star reviews, 11.3 times the
   median month".
4. **KPI tiles:** `kpi_overview.csv`: `store_rating`, `sample_avg_rating`, `negative_pct`; plus the top row of
   the trend sheet (largest theme and its share).
5. **Example wording:** `negative_reviews.csv`, text table of `date`, `rating`, `text`, filtered by the
   heatmap.

## Dashboard layout (1200 × 800)

- Top band: title "Which complaint is growing", the App parameter, then four KPI tiles: App Store rating,
  written-review average, share at 1 or 2 stars, largest theme. The one number on the band is the largest
  theme's share (HealthKart: 58.9% delivery, last 12 full months).
- Middle: the heatmap, full width.
- Bottom left: trend bars. Bottom right: example wording.
- Dashboard action: select a heatmap cell, filter Example wording on `theme` and `month`.

## Click steps

1. Connect to Text file, choose `theme_share_by_month.csv`. Add `rating_by_month.csv` and
   `negative_reviews.csv` as related tables on `app` and `month`.
2. Create the `App` parameter and a filter `[app] = [App]`. Apply it to all sheets using this data source.
3. Create a calculated field `Share` = `SUM([theme_reviews]) / SUM([neg_reviews])`, formatted as a percentage
   with 0 decimals.
4. Build the five sheets above. Use teal `#007a7d` for the accent and grey `#b8c4ce` for comparison.
5. New dashboard, fixed size 1200 × 800. Lay out as above. Add the filter action from Heatmap to Example
   wording.
6. Publish to Tableau Public as "HealthKart review complaint scorecard".

## Published link

Paste here after publishing.
