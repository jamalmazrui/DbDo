-- This-Week-in-History.sql -- what the Beatles did in the coming week of the year, in any year.

SELECT event_date, title, category, venue
FROM events
WHERE length(event_date) = 10
  AND (CAST(julianday(strftime('%Y', event_date) || strftime('-%m-%d', 'now')) AS INTEGER) <= CAST(julianday(event_date) AS INTEGER)
  AND CAST(julianday(event_date) AS INTEGER) <= CAST(julianday(strftime('%Y', event_date) || strftime('-%m-%d', 'now')) AS INTEGER) + 6)
ORDER BY strftime('%m-%d', event_date), event_date;
