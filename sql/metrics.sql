-- Experiment metric queries (Customer Care: AI-assisted reply drafting)
-- Written as they'd run against a warehouse table `support_tickets`.
-- These are the definitions the dashboard and the analysis both read from,
-- so "the metric" has exactly one source of truth.

-- 1) Assignment balance check (sample ratio mismatch guard).
--    If the split drifts far from 50/50, the randomization is suspect and the
--    whole readout is untrustworthy — so this runs first, every time.
SELECT
    group_name,
    COUNT(*)                                   AS tickets,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_total
FROM support_tickets
WHERE experiment_id = 'ai_draft_v1'
GROUP BY group_name;


-- 2) PRIMARY metric: mean handle time by arm, with dispersion.
SELECT
    group_name,
    COUNT(*)                          AS n,
    ROUND(AVG(handle_time_min), 2)    AS avg_handle_time,
    ROUND(STDDEV(handle_time_min), 2) AS sd_handle_time,
    ROUND(APPROX_PERCENTILE(handle_time_min, 0.5), 2) AS median_handle_time
FROM support_tickets
WHERE experiment_id = 'ai_draft_v1'
GROUP BY group_name;


-- 3) GUARDRAIL metrics: CSAT satisfaction rate and 72h reopen rate by arm.
SELECT
    group_name,
    ROUND(AVG(CASE WHEN csat >= 4 THEN 1.0 ELSE 0 END), 4) AS csat_satisfied_rate,
    ROUND(AVG(reopened_72h), 4)                            AS reopen_rate
FROM support_tickets
WHERE experiment_id = 'ai_draft_v1'
GROUP BY group_name;


-- 4) SEGMENTATION: the query that changed the recommendation.
--    CSAT change by arm, split by safety vs non-safety, so we can see WHERE
--    the harm lives instead of averaging it away.
SELECT
    CASE WHEN ticket_type = 'safety' THEN 'safety' ELSE 'non_safety' END AS segment,
    group_name,
    COUNT(*)                                                AS n,
    ROUND(AVG(CASE WHEN csat >= 4 THEN 1.0 ELSE 0 END), 4)  AS csat_satisfied_rate
FROM support_tickets
WHERE experiment_id = 'ai_draft_v1'
GROUP BY 1, 2
ORDER BY 1, 2;


-- 5) Metric trend for the dashboard: daily handle time by arm over the test window.
SELECT
    DATE_TRUNC('day', created_at) AS day,
    group_name,
    ROUND(AVG(handle_time_min), 2) AS avg_handle_time,
    COUNT(*)                       AS tickets
FROM support_tickets
WHERE experiment_id = 'ai_draft_v1'
GROUP BY 1, 2
ORDER BY 1, 2;
