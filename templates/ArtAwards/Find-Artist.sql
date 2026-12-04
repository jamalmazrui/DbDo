-- Find-Artist.sql -- artists whose words mention portrait, best match first.
-- Change the word after MATCH to search for another.

SELECT t.name
FROM artists_fts JOIN artists t ON t.artist_id = artists_fts.rowid
WHERE artists_fts MATCH 'portrait'
ORDER BY rank;
