-- Usual-process leads only (weeks 1-6, before the test). This is a correlation, not proof: see 05 for the test.
WITH timed AS (
  SELECT *, (JULIANDAY(first_call_at) - JULIANDAY(created_at)) * 24 AS hours
  FROM crm_leads WHERE test_group IS NULL
)
SELECT CASE WHEN hours <= 1 THEN '1) within 1h' WHEN hours <= 4 THEN '2) 1-4h'
            WHEN hours <= 24 THEN '3) 4-24h' ELSE '4) over 24h' END AS first_call,
       COUNT(*) AS leads, COUNT(contacted_at) AS contacted, COUNT(applied_at) AS applied,
       ROUND(100.0 * COUNT(contacted_at) / COUNT(*), 1) AS contact_pct,
       ROUND(100.0 * COUNT(applied_at) / COUNT(*), 1)   AS application_pct
FROM timed GROUP BY 1 ORDER BY 1;
