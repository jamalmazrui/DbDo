-- Most-Voted.sql -- the 100 stations Radio Browser's listeners have voted for most.
--
-- votes is an INTEGER field (retypeText, 1 December 2026), so it is sorted as it is, and the stations_votes index
-- serves the sort; a CAST kept SQLite from using the index (7 December 2026).

SELECT name, genre, state, country, votes
FROM stations
ORDER BY votes DESC
LIMIT 100;
