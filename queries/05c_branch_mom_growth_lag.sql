-- Tapşırıq 5c: Filial üzrə aylıq artım faizi (LAG ilə)
WITH monthly_rev AS (
    SELECT
        b.branch_name,
        strftime('%Y-%m', f.event_date) AS year_month,
        ROUND(SUM(f.line_amount), 2) AS revenue
    FROM fact_events f
    JOIN dim_branch b ON f.branch_key = b.branch_key
    GROUP BY b.branch_name, strftime('%Y-%m', f.event_date)
),
lagged_rev AS (
    SELECT
        branch_name,
        year_month,
        revenue,
        LAG(revenue) OVER (
            PARTITION BY branch_name
            ORDER BY year_month ASC
        ) AS prev_month_revenue
    FROM monthly_rev
)
SELECT
    branch_name,
    year_month,
    revenue,
    prev_month_revenue,
    CASE
        WHEN prev_month_revenue IS NULL OR prev_month_revenue = 0 THEN NULL
        ELSE ROUND(((revenue - prev_month_revenue) * 100.0) / prev_month_revenue, 2)
    END AS mom_growth_pct
FROM lagged_rev
ORDER BY branch_name ASC, year_month ASC;
