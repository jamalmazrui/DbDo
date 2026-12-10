-- Beginner-Resources.sql -- the resources for someone who uses a screen reader well but has not programmed.

SELECT title, category, platforms, cost
FROM resources
WHERE level LIKE '%Beginner%'
ORDER BY category, title;
