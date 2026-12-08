-- Most-Cited.sql -- the resolutions later resolutions name most often.

SELECT r.number, r.title, count(*) AS cited_by
FROM resolutions r JOIN maps m ON m.tbl2 = 'resolutions' AND m.prime2 = r.prime AND m.kind = 'cites' AND m.tbl1 = 'resolutions'
GROUP BY r.resolution_id
ORDER BY cited_by DESC, r.number DESC;
