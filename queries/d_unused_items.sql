SELECT i.item_id, i.title, i.category
FROM dim_item i
WHERE NOT EXISTS (
    SELECT 1
    FROM fact_event f
    WHERE f.item_key = i.item_key
)
  AND i.category = coalesce($category, i.category)
ORDER BY i.item_id;
