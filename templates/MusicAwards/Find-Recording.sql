-- Find-Recording.sql -- recordings whose words mention love, best match first.
-- Change the word after MATCH to search for another.

SELECT t.title, t.artist
FROM recordings_fts JOIN recordings t ON t.recording_id = recordings_fts.rowid
WHERE recordings_fts MATCH 'love'
ORDER BY rank;
