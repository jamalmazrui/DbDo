-- Disclosure-By-Job.sql -- what each employer knows, and how you would get there.
--
-- One line a job still in play: how you came in, whether and when you told the
-- employer about your disability, and the trip. Disclosure is your choice for
-- each employer, so this shows the choices side by side before an interview.

SELECT employer,
       title AS job,
       status,
       hiring_path,
       coalesce(nullif(disclosure, ''), 'not recorded') AS disclosure,
       coalesce(nullif(commute, ''), 'not recorded') AS commute
FROM jobs
WHERE status NOT IN ('closed', 'rejected', 'withdrawn')
ORDER BY employer, title;
