-- Tapşırıq 4: Ən çox dəyişiklik olan şəxsin bütün SCD Tip 2 versiyaları
WITH change_counts AS (
    SELECT
        person_id,
        COUNT(*) - 1 AS version_changes
    FROM dim_person
    GROUP BY person_id
),
top_person AS (
    SELECT person_id
    FROM change_counts
    ORDER BY version_changes DESC, person_id ASC
    LIMIT 1
)
SELECT
    p.person_key,
    p.person_id,
    p.name,
    p.branch,
    p.plan,
    p.effective_from,
    p.effective_to,
    p.is_current
FROM dim_person p
JOIN top_person tp ON p.person_id = tp.person_id
ORDER BY p.effective_from ASC, p.person_key ASC;
