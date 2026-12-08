-- Tracks-Top-Milliseconds.sql -- the ten tracks records with the highest milliseconds. Run it with Invoke Script, Alt+V.
-- Written by scripts\templateExtras.py; delete this line to keep your own changes.

SELECT * FROM "tracks" ORDER BY "milliseconds" DESC LIMIT 10;
