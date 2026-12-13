WITH monthly_item AS (
    SELECT d.year,
           d.month,
           i.item_id,
           i.title,
           SUM(f.revenue) AS revenue
    FROM fact_event f
    JOIN dim_item i ON i.item_key = f.item_key
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY d.year, d.month, i.item_id, i.title
),
ranked AS (
    SELECT *,
           DENSE_RANK() OVER (
               PARTITION BY year, month
               ORDER BY revenue DESC
           ) AS revenue_rank
    FROM monthly_item
)
SELECT year, month, item_id, title, revenue, revenue_rank
FROM ranked
WHERE revenue_rank <= 3
ORDER BY year, month, revenue_rank;
