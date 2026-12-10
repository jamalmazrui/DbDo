-- Workflow-Steps.sql -- each workflow's steps with the records they use, in order.

SELECT w.title AS workflow, m.notes AS step, m.tbl2 AS kind,
  coalesce((SELECT title FROM prompts WHERE prime = m.prime2 AND m.tbl2 = 'prompts'),
           (SELECT title FROM skills WHERE prime = m.prime2 AND m.tbl2 = 'skills'),
           (SELECT title FROM configs WHERE prime = m.prime2 AND m.tbl2 = 'configs'),
           (SELECT title FROM guidelines WHERE prime = m.prime2 AND m.tbl2 = 'guidelines'),
           (SELECT title FROM resources WHERE prime = m.prime2 AND m.tbl2 = 'resources')) AS uses
FROM workflows w JOIN maps m ON m.tbl1 = 'workflows' AND m.prime1 = w.prime AND m.kind = 'uses'
ORDER BY w.title, CAST(substr(m.notes, 6) AS INTEGER), m.tbl2;
