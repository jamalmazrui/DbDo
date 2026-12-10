-- Prompts-with-Answers.sql -- prompts that answer the AI's questions in advance, a habit worth copying.

SELECT title, task, words
FROM prompts
WHERE body LIKE '%Q. %' AND body LIKE '%A. %'
ORDER BY words DESC, title;
