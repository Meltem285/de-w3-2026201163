WITH monthly AS (
    SELECT b.branch_name,
           d.year,
           d.month,
           SUM(f.revenue) AS revenue
    FROM fact_event f
    JOIN dim_branch b ON b.branch_key = f.branch_key
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY b.branch_name, d.year, d.month
),
with_previous AS (
    SELECT *,
           LAG(revenue) OVER (
               PARTITION BY branch_name
               ORDER BY year, month
           ) AS previous_revenue
    FROM monthly
)
SELECT branch_name, year, month, revenue, previous_revenue,
       CASE WHEN previous_revenue IS NULL OR previous_revenue = 0
            THEN NULL
            ELSE ROUND((revenue - previous_revenue) * 100.0 / previous_revenue, 2)
       END AS growth_percent
FROM with_previous
WHERE branch_name = coalesce($branch_name, branch_name)
ORDER BY branch_name, year, month;
