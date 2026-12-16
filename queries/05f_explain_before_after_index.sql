-- Tapşırıq 5f: İndeksdən əvvəl və sonra EXPLAIN QUERY PLAN / ANALYZE
-- İndeks yaratmadan əvvəlki plan:
EXPLAIN QUERY PLAN
SELECT
    person_key,
    event_date,
    SUM(line_amount) AS total_spent
FROM fact_events
WHERE person_key = 10
GROUP BY person_key, event_date;

CREATE INDEX IF NOT EXISTS idx_fact_events_person_date
ON fact_events(person_key, event_date);

-- İndeks yaradıldıqdan sonrakı plan:
EXPLAIN QUERY PLAN
SELECT
    person_key,
    event_date,
    SUM(line_amount) AS total_spent
FROM fact_events
WHERE person_key = 10
GROUP BY person_key, event_date;
