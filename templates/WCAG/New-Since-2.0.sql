-- New-Since-2.0.sql -- the criteria WCAG 2.1 and 2.2 added, newest first, then in WCAG's order.
--
-- WCAG 2.1 added 17 to 2.0's 61, and WCAG 2.2 added 9: what a site that met WCAG 2.0 has still to check.

SELECT version, number, name, level, goal
FROM criteria
WHERE version <> '2.0'
ORDER BY version DESC, seq;
