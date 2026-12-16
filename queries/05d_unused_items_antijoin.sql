-- Tapşırıq 5d: Heç vaxt istifadə olunmamış elementlər (anti-join)
SELECT
    i.item_id,
    i.title,
    i.category,
    i.price
FROM dim_item i
LEFT JOIN fact_events f ON i.item_key = f.item_key
WHERE f.event_id IS NULL
ORDER BY i.item_id ASC;
