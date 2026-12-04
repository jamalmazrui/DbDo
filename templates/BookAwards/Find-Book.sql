-- Find-Book.sql -- books whose words mention war, best match first.
-- Change the word after MATCH to search for another.

SELECT t.title, t.author
FROM books_fts JOIN books t ON t.book_id = books_fts.rowid
WHERE books_fts MATCH 'war'
ORDER BY rank;
