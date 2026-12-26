-- Do the ad platforms and the CRM agree? People are matched on the last 10 digits of the phone number.
WITH ads AS (
  SELECT ad_lead_id, campaign, channel,
         SUBSTR(REPLACE(REPLACE(phone, ' ', ''), '-', ''), -10) AS phone10,
         ROW_NUMBER() OVER (PARTITION BY SUBSTR(REPLACE(REPLACE(phone, ' ', ''), '-', ''), -10)
                            ORDER BY submitted_at, ad_lead_id) AS submission_no
  FROM ad_platform_leads
), crm AS (
  SELECT SUBSTR(REPLACE(REPLACE(phone, ' ', ''), '-', ''), -10) AS phone10, channel FROM crm_leads
), checked AS (
  SELECT a.campaign,
         CASE WHEN a.submission_no > 1        THEN 'Duplicate'
              WHEN c.phone10 IS NULL          THEN 'Missing in CRM'
              WHEN c.channel <> a.channel     THEN 'Wrong source'
              ELSE 'Matched' END AS result
  FROM ads a LEFT JOIN crm c USING (phone10)
)
SELECT campaign, COUNT(*) AS ad_platform_leads,
       SUM(result = 'Matched')        AS matched,
       SUM(result = 'Duplicate')      AS duplicate,
       SUM(result = 'Missing in CRM') AS missing_in_crm,
       SUM(result = 'Wrong source')   AS wrong_source,
       ROUND(100.0 * SUM(result = 'Matched') / COUNT(*), 1) AS matched_pct
FROM checked GROUP BY campaign ORDER BY campaign;
