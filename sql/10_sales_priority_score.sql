-- 10_sales_priority_score.sql
-- Nithin Arisetty
--
-- Business question: If we had to rank the 10 arrondissements for sales
-- outreach priority RIGHT NOW, what's the order?
--
-- Composite score (1–10) using three components:
--   - Low Deliveroo density (weight 0.4): fewer listings = more room to win
--   - High avg delivery fee (weight 0.3): higher fees = Uber €0 promo more effective
--   - Low cuisine diversity (weight 0.3): less diversity = more gaps to fill
--
-- Built this as a single query so it's easy to drop into Salesforce or Looker
-- without needing a Python step in between.

WITH density_scores AS (
    SELECT
        arrondissement,
        COUNT(*) AS listing_count,
        -- invert rank so low density = high score
        ROUND(
            10.0 * (MAX(COUNT(*)) OVER () - COUNT(*)) /
            NULLIF((MAX(COUNT(*)) OVER () - MIN(COUNT(*)) OVER ()), 0),
            2
        ) AS density_score
    FROM deliveroo_listings
    GROUP BY arrondissement
),
fee_scores AS (
    SELECT
        arrondissement,
        ROUND(AVG(delivery_fee), 2) AS avg_fee,
        -- high fee = high score (opportunity for Uber €0 promo)
        ROUND(
            10.0 * (AVG(delivery_fee) - MIN(AVG(delivery_fee)) OVER ()) /
            NULLIF((MAX(AVG(delivery_fee)) OVER () - MIN(AVG(delivery_fee)) OVER ()), 0),
            2
        ) AS fee_score
    FROM deliveroo_listings
    GROUP BY arrondissement
),
diversity_scores AS (
    SELECT
        arrondissement,
        COUNT(DISTINCT cuisine_type) AS cuisine_count,
        -- invert so low diversity = high score (more gaps)
        ROUND(
            10.0 * (MAX(COUNT(DISTINCT cuisine_type)) OVER () - COUNT(DISTINCT cuisine_type)) /
            NULLIF((MAX(COUNT(DISTINCT cuisine_type)) OVER () - MIN(COUNT(DISTINCT cuisine_type)) OVER ()), 0),
            2
        ) AS diversity_score
    FROM deliveroo_listings
    GROUP BY arrondissement
),
combined AS (
    SELECT
        d.arrondissement,
        d.listing_count,
        d.density_score,
        f.avg_fee,
        f.fee_score,
        dv.cuisine_count,
        dv.diversity_score,
        ROUND(
            (0.4 * d.density_score) + (0.3 * f.fee_score) + (0.3 * dv.diversity_score),
            2
        ) AS raw_composite
    FROM density_scores d
    JOIN fee_scores f ON d.arrondissement = f.arrondissement
    JOIN diversity_scores dv ON d.arrondissement = dv.arrondissement
)
SELECT
    arrondissement,
    listing_count,
    avg_fee,
    cuisine_count,
    density_score,
    fee_score,
    diversity_score,
    raw_composite,
    -- normalise to 1–10 scale for readability
    ROUND(
        1.0 + 9.0 * (raw_composite - MIN(raw_composite) OVER ()) /
        NULLIF((MAX(raw_composite) OVER () - MIN(raw_composite) OVER ()), 0),
        1
    ) AS priority_score_1_to_10,
    RANK() OVER (ORDER BY raw_composite DESC) AS sales_priority_rank
FROM combined
ORDER BY sales_priority_rank;
