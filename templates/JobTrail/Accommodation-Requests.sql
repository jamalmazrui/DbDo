-- Accommodation-Requests.sql -- every accommodation you asked for, and what came of it.
--
-- Each step whose kind is accommodation, or that names an accommodation, with
-- its job. Steps still open come first, newest first, so the request that is
-- waiting on an answer is at the top. The interactive process is a back and
-- forth: an outcome of alternative offered is worth a follow-up step.

SELECT a.action_date AS date,
       j.employer,
       j.title AS job,
       a.accommodation,
       a.outcome,
       CASE WHEN a.done = 1 THEN 'done' ELSE 'open' END AS state
FROM actions a
LEFT JOIN jobs j ON j.job_id = a.job_id
WHERE a.kind = 'accommodation' OR (a.accommodation IS NOT NULL AND a.accommodation <> '')
ORDER BY a.done, a.action_date DESC;
