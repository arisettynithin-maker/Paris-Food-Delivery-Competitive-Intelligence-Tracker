-- 06_high_volume_low_rating_targets.sql
-- Nithin Arisetty
--
-- Business question: Which Deliveroo merchants are doing lots of orders
-- but have a bad experience?
-- High volume + low rating = customers ordering despite being unhappy.
-- These are the ones most likely to switch platforms if Uber offers better quality.

SELECT
    name,
    cuisine_type,
    arrondissement,
    rating,
    review_count,
    delivery_fee
FROM deliveroo_listings
WHERE review_count > 100
  AND rating < 4.0
ORDER BY review_count DESC, rating ASC;
