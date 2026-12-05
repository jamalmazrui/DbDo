-- Multiple-Wins.sql -- the journalists that won more than once here, most wins first.

SELECT t.name, count(*) AS wins, group_concat(n.prize || ' ' || coalesce(n.year, ''), '; ') AS prizes
FROM journalists t
JOIN maps m ON m.tbl1 = 'journalists' AND m.prime1 = t.prime AND m.kind = 'won' AND m.tbl2 = 'wins'
JOIN wins n ON n.prime = m.prime2
GROUP BY t.journalist_id
HAVING count(*) > 1
ORDER BY wins DESC, t.name;
