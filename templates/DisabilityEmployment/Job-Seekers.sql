-- Job-Seekers.sql -- publications for people with disabilities looking for work: resumes, interviews, disclosure,
-- best matches first, with the passage that matched.

SELECT p.title, snippet(pubs_fts, 3, '', '', ' ... ', 20) AS passage
FROM pubs_fts JOIN pubs p ON p.pub_id = pubs_fts.rowid
WHERE pubs_fts MATCH 'resume* OR interview* OR disclos* OR "job search"'
ORDER BY pubs_fts.rank;
