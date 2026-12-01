-- English-Around-the-World.sql -- stations that broadcast in English, country by country, the most voted first in each.
--
-- language is what a station says of itself, and many English stations leave it blank, so this finds most, not all.
-- For one country, Filter Records on country narrows it; for words anywhere, Full-text match searches every station.

SELECT name, country, city, genre
FROM stations
WHERE lower(coalesce(language, '')) LIKE '%english%'
ORDER BY country, CAST(votes AS INTEGER) DESC;
