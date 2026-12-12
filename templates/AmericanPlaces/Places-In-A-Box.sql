-- Places-In-A-Box.sql -- every place within about 30 miles of a point, nearest first, with plain SQL and no extension.
-- A degree of latitude is about 69 miles everywhere; a degree of longitude is that times the cosine of the latitude,
-- about 0.67 at Seattle's 47.6 degrees north. Change the point, and the 0.67, to search around another place.

SELECT name, kind, state, population, round(latitude, 3) AS latitude, round(longitude, 3) AS longitude
FROM places
WHERE latitude BETWEEN 47.62 - 0.43 AND 47.62 + 0.43
  AND longitude BETWEEN -122.33 - 0.65 AND -122.33 + 0.65
ORDER BY (latitude - 47.62) * (latitude - 47.62) + ((longitude + 122.33) * 0.67) * ((longitude + 122.33) * 0.67);
