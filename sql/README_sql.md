# SQL Query Reference

All queries run against a `deliveroo_listings` table with schema:
`name, cuisine_type, delivery_fee, rating, review_count, arrondissement`

| File | Business Question | SQL Concept Demonstrated |
|------|-------------------|--------------------------|
| `01_restaurant_density_by_arrondissement.sql` | Which arrondissements have the most Deliveroo listings? | `COUNT`, `GROUP BY`, `RANK()` window function |
| `02_cuisine_market_share_by_area.sql` | What % share does each cuisine hold within each arrondissement? | Window function with `PARTITION BY` for running totals |
| `03_top_rated_restaurants_by_cuisine.sql` | Who are the top 3 merchants per cuisine by rating? | `DENSE_RANK() OVER (PARTITION BY ... ORDER BY ...)` |
| `04_delivery_fee_competitive_analysis.sql` | Where are Deliveroo fees highest — and where would a €0 promo land hardest? | `AVG`, `RANK()`, `CASE WHEN` for competitive signals |
| `05_cuisine_gap_identification.sql` | Which cuisine x arrondissement combinations have fewer than 3 listings? | Multi-step CTE, `CROSS JOIN`, `COALESCE` for zero-fill |
| `06_high_volume_low_rating_targets.sql` | Which merchants have lots of reviews but poor ratings — likely to churn? | `WHERE` with multiple conditions, `ORDER BY` composite |
| `07_free_delivery_penetration_by_cuisine.sql` | Which cuisine types have trained customers to expect free delivery? | `CASE WHEN` inside aggregation, `HAVING` clause |
| `08_arrondissement_momentum_proxy.sql` | Which areas show the most consumer activity by review volume? | `LAG()` window function, limitation documented inline |
| `09_competitive_concentration_index.sql` | Which arrondissements are dominated by 1–2 cuisines (vs. diverse)? | Herfindahl-style concentration index, `POWER()`, nested CTEs |
| `10_sales_priority_score.sql` | Which arrondissements should Uber's sales team hit first? | Multi-CTE composite score, normalisation within SQL, `RANK()` |

## Notes

- All queries are written for standard SQL (tested against SQLite/DuckDB syntax)
- The priority score in `10_sales_priority_score.sql` uses weights that can be adjusted — see the Streamlit app's Sales Priority Simulator page for an interactive version
- `05_cuisine_gap_identification.sql` uses a `CROSS JOIN` to generate all possible combinations before left-joining actuals — this is the cleanest way to surface zero-count gaps without needing Python
