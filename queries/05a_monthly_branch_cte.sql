-- Tapşırıq 5a: Filial üzrə aylıq hadisə sayı və gəlir (CTE ilə)
WITH monthly_branch_stats AS (
    SELECT
        b.branch_name,
        strftime('%Y-%m', f.event_date) AS year_month,
        COUNT(*) AS event_count,
        ROUND(SUM(f.line_amount), 2) AS total_revenue
    FROM fact_events f
    JOIN dim_branch b ON f.branch_key = b.branch_key
    GROUP BY b.branch_name, strftime('%Y-%m', f.event_date)
)
SELECT
    branch_name,
    year_month,
    event_count,
    total_revenue
FROM monthly_branch_stats
ORDER BY year_month ASC, branch_name ASC;
