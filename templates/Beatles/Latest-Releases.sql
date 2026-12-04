-- Latest-Releases.sql -- the newest releases first.

SELECT title, release_date, market, category
FROM albums
WHERE release_date IS NOT NULL
ORDER BY release_date DESC, title
LIMIT 100;
