-- Accommodation-Series.sql -- each condition with the guide that is about it, such as the Job Accommodation Network's
-- Employees with ... series, by category, then by condition (29 November 2026: from the conditions and their maps,
-- in place of a match on titles).

SELECT c.category, c.name AS condition, p.title AS guide, p.words
FROM conditions c
JOIN maps m ON m.kind = 'about' AND m.tbl1 = 'pubs' AND m.tbl2 = 'conditions' AND m.prime2 = c.prime
JOIN pubs p ON p.prime = m.prime1
ORDER BY c.category, c.name COLLATE NOCASE, p.title COLLATE NOCASE;
