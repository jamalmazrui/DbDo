-- Playable-Songs.sql -- songs that Play Media (Control+P) plays from their official recordings.

SELECT title, writer, stream_url
FROM songs
WHERE coalesce(stream_url, '') <> ''
ORDER BY title;
