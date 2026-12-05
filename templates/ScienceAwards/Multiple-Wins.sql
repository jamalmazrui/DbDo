-- Multiple-Wins.sql -- the scientists that won more than once here, most wins first.

SELECT t.name, count(*) AS wins, group_concat(n.prize || ' ' || coalesce(n.year, ''), '; ') AS prizes
FROM scientists t
JOIN maps m ON m.tbl1 = 'scientists' AND m.prime1 = t.prime AND m.kind = 'won' AND m.tbl2 = 'wins'
JOIN wins n ON n.prime = m.prime2
GROUP BY t.scientist_id
HAVING count(*) > 1
ORDER BY wins DESC, t.name;
