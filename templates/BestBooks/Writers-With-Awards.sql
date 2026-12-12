-- Writers-With-Awards.sql -- the writers Wikidata knows awards for, with the awards, and how many of the books are theirs.

SELECT w.name, w.country, w.awards,
       (SELECT count(*) FROM maps m WHERE m.tbl2 = 'writers' AND m.prime2 = w.prime AND m.kind = 'written_by') AS books
FROM writers w
WHERE coalesce(w.awards, '') <> ''
ORDER BY w.name COLLATE NOCASE;
