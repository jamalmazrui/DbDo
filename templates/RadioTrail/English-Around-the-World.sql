-- English-Around-the-World.sql -- stations that broadcast in English, country by country, the most voted first in each.
--
-- votes is an INTEGER field (retypeText, 1 December 2026), so it is sorted as it is, and the stations_votes index
-- serves the sort; a CAST kept SQLite from using the index (7 December 2026).
--
-- language is what a station says of itself, and many English stations leave it blank, so this finds most, not all.
-- For one country, Filter Records on country narrows it; for words anywhere, Full-text match searches every station.

SELECT name, country, city, genre
FROM stations
WHERE lower(coalesce(language, '')) LIKE '%english%'
ORDER BY country, votes DESC;
