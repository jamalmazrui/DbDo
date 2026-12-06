-- Playable-Songs.sql -- songs that Play Media (Control+P) plays from their official recordings. Every other song plays
-- the top match of a YouTube search for it, whose address begins https://www.youtube.com/results.

SELECT title, writer, stream_url
FROM songs
WHERE coalesce(stream_url, '') <> '' AND stream_url NOT LIKE '%youtube.com/results?%'
ORDER BY title;
