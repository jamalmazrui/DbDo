-- Find-Listening.sql -- sources that mention listening, best match first, with the passage.
-- Change the word after MATCH to search for another.

SELECT r.title, r.topic, snippet(resources_fts, -1, '', '', ' ... ', 18) AS passage
FROM resources_fts JOIN resources r ON r.resource_id = resources_fts.rowid
WHERE resources_fts MATCH 'listen*'
ORDER BY rank, r.title;
