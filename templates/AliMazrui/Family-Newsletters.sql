-- Family-Newsletters.sql -- the annual family newsletters, in order, with their length.

SELECT title, words
FROM pubs
WHERE kind = 'family newsletter'
ORDER BY title;
