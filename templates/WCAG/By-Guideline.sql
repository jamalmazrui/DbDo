-- By-Guideline.sql -- how many criteria each guideline holds at each level.

SELECT g.number, g.name,
       sum(c.level = 'A') AS level_a,
       sum(c.level = 'AA') AS level_aa,
       sum(c.level = 'AAA') AS level_aaa,
       count(*) AS criteria
FROM guidelines g
JOIN criteria c ON c.guideline = g.number || ' ' || g.name
GROUP BY g.number, g.name
ORDER BY g.number;
