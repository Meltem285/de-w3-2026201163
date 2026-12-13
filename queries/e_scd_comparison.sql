WITH scd2 AS (
    SELECT b.branch_name,
           SUM(f.revenue) AS scd2_revenue
    FROM fact_event f
    JOIN dim_person p ON p.person_key = f.person_key
    JOIN dim_branch b ON b.branch_name = p.branch
    GROUP BY b.branch_name
),
scd1 AS (
    SELECT b.branch_name,
           SUM(f.revenue) AS scd1_revenue
    FROM fact_event f
    JOIN dim_person p ON p.person_key = f.person_key
    JOIN dim_person current_p
      ON current_p.person_id = p.person_id
     AND current_p.is_current = true
    JOIN dim_branch b ON b.branch_name = current_p.branch
    GROUP BY b.branch_name
)
SELECT scd2.branch_name,
       scd2.scd2_revenue,
       scd1.scd1_revenue,
       scd2.scd2_revenue - scd1.scd1_revenue AS absolute_difference
FROM scd2
JOIN scd1 ON scd1.branch_name = scd2.branch_name
ORDER BY scd2.branch_name;
