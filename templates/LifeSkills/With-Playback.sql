-- With-Playback.sql -- the sources Play Media (Control+P) plays.

SELECT title, format, stream_url
FROM resources
WHERE coalesce(stream_url, '') <> ''
ORDER BY title;
