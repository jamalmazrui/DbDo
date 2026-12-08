-- Find-Braille.sql -- resolutions that mention braille, best match first, with the passage.
-- Change the word after MATCH to search for another.

SELECT r.number, r.title, snippet(resolutions_fts, -1, '', '', ' ... ', 18) AS passage
FROM resolutions_fts JOIN resolutions r ON r.resolution_id = resolutions_fts.rowid
WHERE resolutions_fts MATCH 'braille'
ORDER BY rank, r.number DESC;
