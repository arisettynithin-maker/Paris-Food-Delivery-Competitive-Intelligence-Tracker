-- 03_top_rated_restaurants_by_cuisine.sql
-- Nithin Arisetty
--
-- Business question: Who are Deliveroo's highest-quality merchants per cuisine?
-- Knowing who we're competing against is step one. DENSE_RANK handles ties
-- cleanly — two restaurants at 4.9 both get rank 1, not rank 1 and 2.

SELECT *
FROM (
    SELECT
        cuisine_type,
        name,
        arrondissement,
        rating,
        review_count,
        DENSE_RANK() OVER (
            PARTITION BY cuisine_type
            ORDER BY rating DESC, review_count DESC  -- break ties by volume
        ) AS rank_in_cuisine
    FROM deliveroo_listings
) ranked
WHERE rank_in_cuisine <= 3
ORDER BY cuisine_type, rank_in_cuisine;
