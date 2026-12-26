-- Where do people drop off between first visit and payment, by channel?
WITH visits AS (
  SELECT channel, SUM(visits) AS visits FROM traffic_spend GROUP BY channel
), stages AS (
  SELECT channel, COUNT(*) AS leads, COUNT(contacted_at) AS contacted, COUNT(qualified_at) AS qualified,
         COUNT(applied_at) AS applied, COUNT(paid_at) AS paid
  FROM crm_leads GROUP BY channel
)
SELECT v.channel, v.visits, s.leads, s.contacted, s.qualified, s.applied, s.paid,
       ROUND(100.0 * s.leads / v.visits, 1)        AS visit_to_lead_pct,
       ROUND(100.0 * s.contacted / s.leads, 1)     AS lead_to_contacted_pct,
       ROUND(100.0 * s.qualified / s.contacted, 1) AS contacted_to_qualified_pct,
       ROUND(100.0 * s.applied / s.qualified, 1)   AS qualified_to_applied_pct,
       ROUND(100.0 * s.paid / s.applied, 1)        AS applied_to_paid_pct
FROM visits v JOIN stages s USING (channel)
ORDER BY s.paid DESC;
