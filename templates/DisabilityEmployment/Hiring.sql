-- Hiring.sql -- publications for employers on recruiting and hiring people with disabilities, best matches first,
-- with the passage that matched.

SELECT p.title, snippet(pubs_fts, 3, '', '', ' ... ', 20) AS passage
FROM pubs_fts JOIN pubs p ON p.pub_id = pubs_fts.rowid
WHERE pubs_fts MATCH 'recruit* OR hiring OR "Schedule A"'
ORDER BY pubs_fts.rank;
