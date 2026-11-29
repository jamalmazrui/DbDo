-- Concerns.sql -- questions and barriers you may want to raise, with the days since.
--
-- Each step whose kind is concern, such as a medical question asked before an
-- offer or a test you could not take. A charge with the EEOC usually has to be
-- filed within 180 days of what happened, or 300 days in many states, so the
-- days since are counted for you. This is a reminder, not legal advice.

SELECT a.action_date AS date,
       j.employer,
       a.summary,
       CAST(julianday('now') - julianday(a.action_date) AS INTEGER) AS days_since,
       a.evidence,
       a.outcome
FROM actions a
LEFT JOIN jobs j ON j.job_id = a.job_id
WHERE a.kind = 'concern'
ORDER BY a.action_date DESC;
