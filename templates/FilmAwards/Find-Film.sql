-- Find-Film.sql -- films whose words mention war, best match first.
-- Change the word after MATCH to search for another.

SELECT t.title, t.year
FROM films_fts JOIN films t ON t.film_id = films_fts.rowid
WHERE films_fts MATCH 'war'
ORDER BY rank;
