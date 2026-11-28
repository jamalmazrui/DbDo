-- Accommodation-Series.sql -- the publications on accommodating one condition or one kind of work, such as the Job
-- Accommodation Network's Employees with ... series, in order by title.

SELECT title, words FROM pubs
WHERE title LIKE 'Employees with %' OR title LIKE 'Accommodating %' OR title LIKE 'Workplace Accommodations for %'
   OR title LIKE 'Job Accommodations for %' OR title LIKE 'Working Effectively with %'
ORDER BY title COLLATE NOCASE;
