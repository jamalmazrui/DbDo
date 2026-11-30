-- Failures-By-Criterion.sql -- the W3C's documented failures, each beside the criterion it fails, in WCAG's order.
--
-- A failure is a common way content fails a criterion, so this is a checklist of mistakes to look for. 117 rows.

SELECT c.number, c.name, t.code, t.title
FROM maps m
JOIN techniques t ON t.code = m.prime1
JOIN criteria c ON c.number = m.prime2
WHERE m.tbl1 = 'techniques' AND m.kind = 'failure_of'
ORDER BY c.seq, t.code;
