-- Search-Recording-Credits.sql -- every recording that credits George Martin, best match first.
-- Change the words after MATCH to search for another person, song or instrument.

SELECT r.title, r.version, snippet(recordings_fts, -1, '', '', ' ... ', 18) AS passage
FROM recordings_fts JOIN recordings r ON r.recording_id = recordings_fts.rowid
WHERE recordings_fts MATCH '"george martin"'
ORDER BY rank, r.title, r.version
LIMIT 100;
