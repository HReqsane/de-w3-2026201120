-- Tapşırıq 5b: Hər ayın top-3 elementi (DENSE_RANK ilə)
-- Əsaslandırma: Eyni gəlirə malik iki kitab eyni pilləni bölüşdükdə ardıcıl sıralamanı qırmamaq üçün DENSE_RANK seçilib.
WITH monthly_item_rev AS (
    SELECT
        strftime('%Y-%m', f.event_date) AS year_month,
        i.item_id,
        i.title,
        i.category,
        ROUND(SUM(f.line_amount), 2) AS item_revenue
    FROM fact_events f
    JOIN dim_item i ON f.item_key = i.item_key
    GROUP BY strftime('%Y-%m', f.event_date), i.item_id, i.title, i.category
),
ranked_items AS (
    SELECT
        year_month,
        item_id,
        title,
        category,
        item_revenue,
        DENSE_RANK() OVER (
            PARTITION BY year_month
            ORDER BY item_revenue DESC, item_id ASC
        ) AS rev_rank
    FROM monthly_item_rev
)
SELECT
    year_month,
    rev_rank,
    item_id,
    title,
    category,
    item_revenue
FROM ranked_items
WHERE rev_rank <= 3
ORDER BY year_month ASC, rev_rank ASC, item_id ASC;
