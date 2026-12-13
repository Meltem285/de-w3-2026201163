WITH monthly AS (
    SELECT b.branch_name,
           d.year,
           d.month,
           COUNT(*) AS event_count,
           SUM(f.revenue) AS revenue
    FROM fact_event f
    JOIN dim_branch b ON b.branch_key = f.branch_key
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY b.branch_name, d.year, d.month
)
SELECT *
FROM monthly
WHERE branch_name = coalesce($branch_name, branch_name)
ORDER BY year, month, branch_name;
