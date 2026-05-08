-- 08_arrondissement_momentum_proxy.sql
-- Nithin Arisetty
--
-- Business question: Which arrondissements are showing the most consumer
-- activity, as a signal of where delivery demand is growing?
--
-- Limitation: review count is a trailing indicator — it reflects historical
-- order volume, not current momentum. Restaurants open longer accumulate more
-- reviews regardless of recent trends. Without date-stamped order data, this
-- is the best proxy we have from public listing info.

WITH arrondissement_volume AS (
    SELECT
        arrondissement,
        SUM(review_count) AS total_reviews,
        COUNT(*) AS listing_count,
        ROUND(AVG(review_count), 0) AS avg_reviews_per_listing,
        SUM(review_count) / COUNT(*) AS reviews_per_listing_int
    FROM deliveroo_listings
    GROUP BY arrondissement
),
ranked AS (
    SELECT
        *,
        RANK() OVER (ORDER BY total_reviews DESC) AS volume_rank,
        LAG(total_reviews) OVER (ORDER BY total_reviews DESC) AS next_highest_volume
    FROM arrondissement_volume
)
SELECT
    arrondissement,
    total_reviews,
    listing_count,
    avg_reviews_per_listing,
    volume_rank,
    -- gap to the arrondissement ranked above — large gap means clear leader
    next_highest_volume - total_reviews AS gap_to_next_rank
FROM ranked
ORDER BY volume_rank;
