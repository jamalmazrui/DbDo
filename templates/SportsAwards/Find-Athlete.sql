-- Find-Athlete.sql -- athletes whose words mention basketball, best match first.
-- Change the word after MATCH to search for another.

SELECT t.name, t.sport
FROM athletes_fts JOIN athletes t ON t.athlete_id = athletes_fts.rowid
WHERE athletes_fts MATCH 'basketball'
ORDER BY rank;
