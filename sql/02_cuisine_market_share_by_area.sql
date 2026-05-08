-- 02_cuisine_market_share_by_area.sql
-- Nithin Arisetty
--
-- Business question: Within each arrondissement, what share of listings
-- does each cuisine type hold?
-- Useful for spotting where one or two cuisines dominate an area — high
-- concentration means there's room to differentiate on Uber.

SELECT
    arrondissement,
    cuisine_type,
    COUNT(*) AS listing_count,
    SUM(COUNT(*)) OVER (PARTITION BY arrondissement) AS total_in_area,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY arrondissement),
        1
    ) AS pct_of_area
FROM deliveroo_listings
GROUP BY arrondissement, cuisine_type
ORDER BY arrondissement, pct_of_area DESC;
