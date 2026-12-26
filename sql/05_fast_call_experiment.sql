-- Weeks 7-12: each lead was randomly assigned to 'Fast call' (target: within 1 hour) or 'Usual queue'.
-- Everyone stays in the group they were assigned to, even if the fast call was late.
SELECT test_group, COUNT(*) AS leads,
       SUM((JULIANDAY(first_call_at) - JULIANDAY(created_at)) * 24 <= 1) AS called_within_1h,
       COUNT(contacted_at) AS contacted, COUNT(applied_at) AS applied, COUNT(paid_at) AS paid,
       ROUND(100.0 * COUNT(contacted_at) / COUNT(*), 1) AS contact_pct,
       ROUND(100.0 * COUNT(applied_at) / COUNT(*), 1)   AS application_pct
FROM crm_leads WHERE test_group IS NOT NULL
GROUP BY test_group ORDER BY test_group;
