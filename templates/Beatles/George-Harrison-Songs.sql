-- George-Harrison-Songs.sql -- the songs credited to George Harrison alone, with who sang them.

SELECT title, lead_vocal, category
FROM songs
WHERE writer LIKE '%Harrison%' AND writer NOT LIKE '%Lennon%' AND writer NOT LIKE '%McCartney%'
ORDER BY title;
