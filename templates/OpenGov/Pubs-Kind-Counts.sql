-- Pubs-Kind-Counts.sql -- how many pubs records hold each kind, most first. Run it with Invoke Script, Alt+V.
-- Written by scripts\templateExtras.py; delete this line to keep your own changes.

SELECT "kind", count(*) AS records FROM "pubs" GROUP BY "kind" ORDER BY records DESC;
