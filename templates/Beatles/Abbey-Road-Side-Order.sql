-- Abbey-Road-Side-Order.sql -- Abbey Road as first released in the United Kingdom, side by side.

SELECT t.medium_part, t.position, t.title, t.length
FROM tracks t JOIN albums a ON a.album_id = t.album_id
WHERE lower(a.title) = 'abbey road' AND a.market = 'United Kingdom' AND t.medium_part LIKE 'Side %'
ORDER BY t.medium_part, t.position;
