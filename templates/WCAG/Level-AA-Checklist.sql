-- Level-AA-Checklist.sql -- what a site must meet for Level AA, the level most laws and policies require.
--
-- Every current Level A and Level AA criterion, in WCAG's order, with what to do. 4.1.1 Parsing, removed in WCAG 2.2,
-- is left out. 55 rows.

SELECT number, name, level, what_to_do
FROM criteria
WHERE level IN ('A', 'AA') AND coalesce(tags, '') NOT LIKE '%obsolete%'
ORDER BY seq;
