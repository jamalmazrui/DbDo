-- Translated-Books.sql -- the books first written in another language, with who translated them.

SELECT title, author, translation, genre
FROM books
WHERE coalesce(translation, '') <> ''
ORDER BY title COLLATE NOCASE;
