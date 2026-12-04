-- Multiple-Wins.sql -- the recordings that won more than once here, most wins first.

SELECT t.title, count(*) AS wins, group_concat(n.prize || ' ' || coalesce(n.year, ''), '; ') AS prizes
FROM recordings t
JOIN maps m ON m.tbl1 = 'recordings' AND m.prime1 = t.prime AND m.kind = 'won' AND m.tbl2 = 'wins'
JOIN wins n ON n.prime = m.prime2
GROUP BY t.recording_id
HAVING count(*) > 1
ORDER BY wins DESC, t.title;
