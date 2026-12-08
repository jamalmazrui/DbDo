-- Latest-Convention.sql -- the newest convention's resolutions, in their order.

SELECT number, title, status, action
FROM resolutions
WHERE year = (SELECT max(year) FROM resolutions)
ORDER BY sequence;
