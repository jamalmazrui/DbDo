-- Fielders-Position-Counts.sql -- how many fielders records hold each position, most first. Run it with Invoke Script, Alt+V.
-- Written by scripts\templateExtras.py; delete this line to keep your own changes.

SELECT "position", count(*) AS records FROM "fielders" GROUP BY "position" ORDER BY records DESC;
