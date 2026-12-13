WITH changed_counts AS (
    SELECT person_id, COUNT(*) AS version_count
    FROM dim_person
    GROUP BY person_id
)
SELECT p.person_id,
       p.person_key,
       p.name,
       p.branch,
       p.plan,
       p.effective_from,
       p.effective_to,
       p.is_current
FROM dim_person p
JOIN changed_counts c ON c.person_id = p.person_id
WHERE c.version_count = (
    SELECT MAX(version_count)
    FROM changed_counts
)
ORDER BY p.person_id, p.effective_from;
