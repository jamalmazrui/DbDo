-- On-Both-Publications.sql -- the books that both Publishers Weekly and TIME chose, the year's surest picks.

SELECT b.title, b.author, b.genre, b.topic
FROM books b
WHERE (SELECT count(DISTINCT l.publication) FROM maps m JOIN lists l ON l.prime = m.prime2
       WHERE m.tbl1 = 'books' AND m.prime1 = b.prime AND m.kind = 'on_list' AND m.tbl2 = 'lists') > 1
ORDER BY b.title COLLATE NOCASE;
