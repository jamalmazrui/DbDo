-- Find-Transcript.sql -- speeches whose words include freedom, best match first, with the passage.
-- Change the word after MATCH to search for another.

SELECT s.title, s.speaker, s.date, snippet(speeches_fts, -1, '', '', ' ... ', 20) AS passage
FROM speeches_fts JOIN speeches s ON s.speech_id = speeches_fts.rowid
WHERE speeches_fts MATCH 'freedom'
ORDER BY rank, s.date;
