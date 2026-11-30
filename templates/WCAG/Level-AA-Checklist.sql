-- Level-AA-Checklist.sql -- what a site must meet for Level AA, the level most laws and policies require.
--
-- Every Level A and Level AA criterion of WCAG 2.2, in WCAG's order, with what to do. 55 rows.

SELECT number, name, level, what_to_do
FROM criteria
WHERE level IN ('A', 'AA')
ORDER BY seq;
