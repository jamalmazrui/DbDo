-- By-Topic.sql -- each topic with the documents about it, then those that mention it most.

SELECT t.name AS topic, m.kind AS link, p.title, p.kind
FROM topics t
JOIN maps m ON m.tbl2 = 'topics' AND m.prime2 = t.prime AND m.tbl1 = 'pubs'
JOIN pubs p ON p.prime = m.prime1
ORDER BY t.name, m.kind, p.title;
