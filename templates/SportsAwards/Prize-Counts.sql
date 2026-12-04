-- Prize-Counts.sql -- each prize, with how many of its wins are here and the years they span.

SELECT prize, count(*) AS wins, min(year) AS first, max(year) AS last
FROM wins
GROUP BY prize
ORDER BY prize;
