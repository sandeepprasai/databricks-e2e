-- Replace <catalog> and <schema> with your catalog and schema.
-- These figures describe the uploaded snapshot, not all NYC 311 requests.

SET TIME ZONE 'UTC';

SELECT borough, SUM(request_count) AS requests
FROM `<catalog>`.`<schema>`.nyc311_gold_daily
GROUP BY borough
ORDER BY requests DESC, borough;

SELECT complaint_type, SUM(request_count) AS requests
FROM `<catalog>`.`<schema>`.nyc311_gold_daily
GROUP BY complaint_type
ORDER BY requests DESC, complaint_type;

SELECT created_day, SUM(request_count) AS requests
FROM `<catalog>`.`<schema>`.nyc311_gold_daily
GROUP BY created_day
ORDER BY created_day;

-- A one-day sample has only one daily point; inspect within-day activity instead.
SELECT date_trunc('HOUR', created_at) AS created_hour, COUNT(*) AS requests
FROM `<catalog>`.`<schema>`.nyc311_silver
GROUP BY date_trunc('HOUR', created_at)
ORDER BY created_hour;

-- Weight group averages by their eligible closure counts.
SELECT
  SUM(request_count) AS requests,
  SUM(with_closure_timestamp) AS with_closure_timestamp,
  SUM(without_closure_timestamp) AS without_closure_timestamp,
  SUM(avg_closure_hours * with_closure_timestamp)
    / NULLIF(SUM(with_closure_timestamp), 0) AS avg_closure_hours
FROM `<catalog>`.`<schema>`.nyc311_gold_daily;
