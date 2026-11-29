-- Screen-Reader-Testing.sql -- publications on testing with a screen reader, best matches first, with the passage
-- that matched.

SELECT p.title, p.kind, snippet(pubs_fts, 3, '', '', ' ... ', 20) AS passage
FROM pubs_fts JOIN pubs p ON p.pub_id = pubs_fts.rowid
WHERE pubs_fts MATCH 'NEAR("screen reader" test*, 10)'
ORDER BY pubs_fts.rank;
