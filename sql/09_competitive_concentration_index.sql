-- 09_competitive_concentration_index.sql
-- Nithin Arisetty
--
-- Business question: Which arrondissements are dominated by 1-2 cuisine types?
-- High concentration (Herfindahl-style index close to 1.0) means the market
-- is dominated by a few categories — which is both a risk (hard to displace
-- incumbents in those categories) and an opportunity (everything else is wide open).

WITH cuisine_shares AS (
    SELECT
        arrondissement,
        cuisine_type,
        COUNT(*) AS listing_count,
        SUM(COUNT(*)) OVER (PARTITION BY arrondissement) AS total_arr_listings
    FROM deliveroo_listings
    GROUP BY arrondissement, cuisine_type
),
shares_squared AS (
    SELECT
        arrondissement,
        cuisine_type,
        listing_count,
        total_arr_listings,
        ROUND(1.0 * listing_count / total_arr_listings, 4) AS market_share,
        ROUND(POWER(1.0 * listing_count / total_arr_listings, 2), 6) AS share_squared
    FROM cuisine_shares
),
hhi AS (
    SELECT
        arrondissement,
        ROUND(SUM(share_squared), 4) AS herfindahl_index,
        COUNT(DISTINCT cuisine_type) AS cuisine_diversity,
        SUM(listing_count) AS total_listings
    FROM shares_squared
    GROUP BY arrondissement
)
SELECT
    arrondissement,
    herfindahl_index,
    cuisine_diversity,
    total_listings,
    CASE
        WHEN herfindahl_index > 0.25 THEN 'High concentration — 1-2 cuisines dominate'
        WHEN herfindahl_index BETWEEN 0.15 AND 0.25 THEN 'Moderate concentration'
        ELSE 'Diverse — spread across many cuisines'
    END AS concentration_label
FROM hhi
ORDER BY herfindahl_index DESC;
