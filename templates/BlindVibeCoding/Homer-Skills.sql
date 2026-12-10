-- Homer-Skills.sql -- the Homer Skills, whose full text is here, longest first.

SELECT title, words, description
FROM skills
WHERE coalesce(body, '') <> ''
ORDER BY words DESC, title;
