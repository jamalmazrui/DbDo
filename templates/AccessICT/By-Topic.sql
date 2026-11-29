-- By-Topic.sql -- each topic with the publications about it, by category, then by topic.

SELECT t.category, t.name AS topic, p.title AS publication, p.kind, p.words
FROM topics t
JOIN maps m ON m.kind = 'about' AND m.tbl1 = 'pubs' AND m.tbl2 = 'topics' AND m.prime2 = t.prime
JOIN pubs p ON p.prime = m.prime1
ORDER BY t.category, t.name COLLATE NOCASE, p.title COLLATE NOCASE;
