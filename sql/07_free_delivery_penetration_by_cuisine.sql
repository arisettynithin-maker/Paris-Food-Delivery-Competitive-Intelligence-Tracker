-- 07_free_delivery_penetration_by_cuisine.sql
-- Nithin Arisetty
--
-- Business question: Which cuisine types have trained customers to expect
-- free delivery, and how saturated is free delivery in each?
-- Pizza and burger have trained customers to expect free delivery —
-- in those categories, you can't compete on fee, you have to compete on selection.

SELECT
    cuisine_type,
    COUNT(*) AS total_listings,
    SUM(CASE WHEN delivery_fee = 0 THEN 1 ELSE 0 END) AS free_delivery_count,
    ROUND(
        100.0 * SUM(CASE WHEN delivery_fee = 0 THEN 1 ELSE 0 END) / COUNT(*),
        1
    ) AS pct_free_delivery,
    ROUND(AVG(CASE WHEN delivery_fee > 0 THEN delivery_fee END), 2) AS avg_paid_fee
FROM deliveroo_listings
GROUP BY cuisine_type
HAVING COUNT(*) >= 5  -- filter out categories with too few listings to be meaningful
ORDER BY pct_free_delivery DESC;
