EXPLAIN ANALYZE
SELECT i.category, SUM(f.revenue) AS revenue
FROM fact_event f
JOIN dim_item i ON i.item_key = f.item_key
WHERE i.category = $category
GROUP BY i.category;
