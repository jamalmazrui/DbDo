-- Compare-Planning.sql -- the sources on goals and priorities, side by side by the kind of evidence each is.

SELECT title, lens, exercise
FROM resources
WHERE topic = 'Goals and priorities'
ORDER BY lens, title;
