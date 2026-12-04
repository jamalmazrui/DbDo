-- Source-Trail.sql -- each speech with the evidence for its effect.

SELECT s.title AS speech, c.title AS source, c.publisher, c.kind, c.url
FROM speeches s
JOIN maps m ON m.tbl1 = 'speeches' AND m.prime1 = s.prime AND m.kind = 'has_evidence' AND m.tbl2 = 'citations'
JOIN citations c ON c.prime = m.prime2
ORDER BY s.date, c.title;
