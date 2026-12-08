-- News-and-Talk.sql -- news and talk stations in the United States, the most voted first.
--
-- votes is an INTEGER field (retypeText, 1 December 2026), so it is sorted as it is, and the stations_votes index
-- serves the sort; a CAST kept SQLite from using the index (7 December 2026).

SELECT name, state, genre, votes
FROM stations
WHERE countrycode = 'US' AND (genre LIKE '%news%' OR genre LIKE '%talk%')
ORDER BY votes DESC
LIMIT 300;
