-- Find-Keyboard.sql -- the skills that mention the keyboard, best match first, with the passage.
-- Change the word after MATCH to search for another.

SELECT s.title, s.publisher, snippet(skills_fts, -1, '', '', ' ... ', 18) AS passage
FROM skills_fts JOIN skills s ON s.skill_id = skills_fts.rowid
WHERE skills_fts MATCH 'keyboard'
ORDER BY rank, s.title;
