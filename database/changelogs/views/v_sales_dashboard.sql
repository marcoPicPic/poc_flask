WITH base AS (
    SELECT
        DATE_TRUNC('month', d.closed_at)::date AS month_start,
        TO_CHAR(DATE_TRUNC('month', d.closed_at), 'YYYY-MM') AS month_label,
        d.status,
        d.amount,
        d.customer_id
    FROM deals d
)
SELECT
    month_start,
    month_label,
    SUM(CASE WHEN status = 'won' THEN amount ELSE 0 END) AS revenue_won,
    SUM(CASE WHEN status = 'pipeline' THEN amount ELSE 0 END) AS pipeline_amount,
    COUNT(*) AS deals_total,
    COUNT(*) FILTER (WHERE status = 'won') AS deals_won,
    COUNT(*) FILTER (WHERE status = 'lost') AS deals_lost,
    COUNT(DISTINCT customer_id) AS customers_count
FROM base
GROUP BY month_start, month_label
ORDER BY month_start
