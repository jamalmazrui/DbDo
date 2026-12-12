-- Ranked-Lists.sql -- TIME's numbered lists, best first: each list, its rank and its book.

SELECT l.name AS list, CAST(substr(m.notes, 8) AS INTEGER) AS rank, b.title, b.author
FROM maps m
JOIN lists l ON l.prime = m.prime2
JOIN books b ON b.prime = m.prime1
WHERE m.kind = 'on_list' AND m.notes LIKE 'number %'
ORDER BY l.name, rank;
