-- Find-Journalist.sql -- journalists whose words mention times, best match first.
-- Change the word after MATCH to search for another.

SELECT t.name, t.kind
FROM journalists_fts JOIN journalists t ON t.journalist_id = journalists_fts.rowid
WHERE journalists_fts MATCH 'times'
ORDER BY rank;
