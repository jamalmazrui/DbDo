-- Impact-Index.sql -- every speech by the kind of effect it had, then by date.

SELECT title, speaker, date, impact_type, evidence_grade
FROM speeches
ORDER BY impact_type, date;
