-- 05_cuisine_gap_identification.sql
-- Nithin Arisetty
--
-- Business question: Which cuisine x arrondissement combinations are genuinely
-- underserved on Deliveroo?
-- These are the whitespace opportunities — where signing even one good merchant
-- gives Uber a visible advantage in category breadth.

WITH all_combos AS (
    -- cross join to get every possible arrondissement x cuisine combination
    SELECT DISTINCT
        a.arrondissement,
        c.cuisine_type
    FROM (SELECT DISTINCT arrondissement FROM deliveroo_listings) a
    CROSS JOIN (SELECT DISTINCT cuisine_type FROM deliveroo_listings) c
),
actual_counts AS (
    SELECT
        arrondissement,
        cuisine_type,
        COUNT(*) AS listing_count
    FROM deliveroo_listings
    GROUP BY arrondissement, cuisine_type
),
filled AS (
    SELECT
        ac.arrondissement,
        ac.cuisine_type,
        COALESCE(actual.listing_count, 0) AS listing_count
    FROM all_combos ac
    LEFT JOIN actual_counts actual
        ON ac.arrondissement = actual.arrondissement
        AND ac.cuisine_type = actual.cuisine_type
)
SELECT
    arrondissement,
    cuisine_type,
    listing_count,
    CASE
        WHEN listing_count = 0 THEN 'No presence — priority target'
        WHEN listing_count = 1 THEN 'Single listing — fragile coverage'
        ELSE 'Thin but present'
    END AS gap_label
FROM filled
WHERE listing_count < 3
ORDER BY arrondissement, listing_count;
