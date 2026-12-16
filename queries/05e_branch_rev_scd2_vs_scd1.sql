-- Tapşırıq 5e: Filial üzrə gəlir — SCD Tip 2 vs SCD 1 (cari filial) və fərq
WITH scd2_rev AS (
    SELECT
        p.branch AS branch_name,
        ROUND(SUM(f.line_amount), 2) AS rev_scd2
    FROM fact_events f
    JOIN dim_person p ON f.person_key = p.person_key
    GROUP BY p.branch
),
current_person_branch AS (
    SELECT
        person_id,
        branch AS current_branch
    FROM dim_person
    WHERE is_current = 1
),
scd1_rev AS (
    SELECT
        cpb.current_branch AS branch_name,
        ROUND(SUM(f.line_amount), 2) AS rev_scd1_current_branch
    FROM fact_events f
    JOIN dim_person p ON f.person_key = p.person_key
    JOIN current_person_branch cpb ON p.person_id = cpb.person_id
    GROUP BY cpb.current_branch
)
SELECT
    s2.branch_name,
    COALESCE(s2.rev_scd2, 0.0) AS rev_scd2,
    COALESCE(s1.rev_scd1_current_branch, 0.0) AS rev_scd1_current_branch,
    ROUND(COALESCE(s2.rev_scd2, 0.0) - COALESCE(s1.rev_scd1_current_branch, 0.0), 2) AS diff_scd2_minus_scd1
FROM scd2_rev s2
LEFT JOIN scd1_rev s1 ON s2.branch_name = s1.branch_name
ORDER BY s2.branch_name ASC;
