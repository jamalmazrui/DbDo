-- Find-Scientist.sql -- scientists whose words mention quantum, best match first.
-- Change the word after MATCH to search for another.

SELECT t.name, t.field
FROM scientists_fts JOIN scientists t ON t.scientist_id = scientists_fts.rowid
WHERE scientists_fts MATCH 'quantum'
ORDER BY rank;
