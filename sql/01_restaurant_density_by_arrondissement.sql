-- 01_restaurant_density_by_arrondissement.sql
-- Nithin Arisetty
--
-- Business question: Where is Deliveroo's coverage densest?
-- This is the baseline view the sales team would use to prioritise outreach —
-- before diving into cuisine gaps, you need to know which arrondissements are
-- already contested vs. which are open field.

SELECT
    arrondissement,
    COUNT(*) AS restaurant_count,
    RANK() OVER (ORDER BY COUNT(*) DESC) AS density_rank
FROM deliveroo_listings
GROUP BY arrondissement
ORDER BY density_rank;
