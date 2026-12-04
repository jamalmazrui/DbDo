-- Triple-Heritage.sql -- the documents that speak of the triple heritage, best match first, with the passage.
-- Change the words after MATCH to search for others.

SELECT p.title, p.kind, snippet(pubs_fts, -1, '', '', ' ... ', 20) AS passage
FROM pubs_fts JOIN pubs p ON p.pub_id = pubs_fts.rowid
WHERE pubs_fts MATCH '"triple heritage"'
ORDER BY rank, p.title;
