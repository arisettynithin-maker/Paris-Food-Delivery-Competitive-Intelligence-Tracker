-- 04_delivery_fee_competitive_analysis.sql
-- Nithin Arisetty
--
-- Business question: Where is Deliveroo most expensive to order from?
-- Anything above €2 avg is where Uber's €0 promo would actually move the needle —
-- customers feel the difference. Below €1.50, fee is not the lever to pull.

SELECT
    arrondissement,
    ROUND(AVG(delivery_fee), 2) AS avg_delivery_fee,
    MIN(delivery_fee) AS min_fee,
    MAX(delivery_fee) AS max_fee,
    COUNT(CASE WHEN delivery_fee = 0 THEN 1 END) AS free_delivery_count,
    COUNT(*) AS total_listings,
    RANK() OVER (ORDER BY AVG(delivery_fee) DESC) AS fee_rank,
    CASE
        WHEN AVG(delivery_fee) > 2.0 THEN 'High — run promo here'
        WHEN AVG(delivery_fee) BETWEEN 1.0 AND 2.0 THEN 'Moderate'
        ELSE 'Low — fee not the lever'
    END AS competitive_signal
FROM deliveroo_listings
GROUP BY arrondissement
ORDER BY avg_delivery_fee DESC;
