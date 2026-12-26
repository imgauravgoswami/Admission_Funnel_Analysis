-- Which campaigns bring leads that convert, not just cheap leads?
-- Uses the CRM's campaign tag, so leads with a wrong source tag count under Organic (see 03).
WITH spend AS (
  SELECT campaign, channel, SUM(spend) AS spend FROM traffic_spend GROUP BY campaign, channel
), stages AS (
  SELECT campaign, COUNT(*) AS leads, COUNT(qualified_at) AS qualified, COUNT(applied_at) AS applied,
         COUNT(paid_at) AS paid
  FROM crm_leads GROUP BY campaign
)
SELECT campaign, channel, spend, leads, qualified, applied, paid,
       ROUND(1.0 * spend / leads)                AS cost_per_lead,
       ROUND(1.0 * spend / qualified)            AS cost_per_qualified,
       ROUND(1.0 * spend / NULLIF(applied, 0))   AS cost_per_application,
       ROUND(1.0 * spend / NULLIF(paid, 0))      AS cost_per_payment,
       RANK() OVER (ORDER BY 1.0 * spend / leads)     AS rank_by_cost_per_lead,
       RANK() OVER (ORDER BY 1.0 * spend / qualified) AS rank_by_cost_per_qualified
FROM spend JOIN stages USING (campaign)
WHERE spend > 0
ORDER BY cost_per_qualified;
