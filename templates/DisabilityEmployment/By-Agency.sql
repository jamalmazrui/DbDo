-- By-Agency.sql -- how many publications name each federal agency, most first.

WITH RECURSIVE split(tag, rest) AS (
  SELECT '', tags || char(10) FROM pubs WHERE tags IS NOT NULL
  UNION ALL
  SELECT substr(rest, 1, instr(rest, char(10)) - 1), substr(rest, instr(rest, char(10)) + 1) FROM split WHERE rest <> ''
)
SELECT tag AS agency, count(*) AS publications FROM split WHERE tag <> '' GROUP BY tag ORDER BY publications DESC, agency;
