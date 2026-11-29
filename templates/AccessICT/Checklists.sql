-- Checklists.sql -- every checklist, toolkit, template and playbook: the publications to work through, shortest first.

SELECT kind, title, words
FROM pubs
WHERE kind IN ('checklist', 'playbook', 'template', 'toolkit')
ORDER BY kind, words;
