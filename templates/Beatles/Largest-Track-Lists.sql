-- Largest-Track-Lists.sql -- the releases with the most tracks listed.

SELECT title, market, release_date, track_count
FROM albums
WHERE track_count > 0
ORDER BY track_count DESC, title, market
LIMIT 100;
