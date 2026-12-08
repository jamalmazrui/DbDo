-- Commendations.sql -- the resolutions that commend or thank someone, newest first.

SELECT number, title, summary
FROM resolutions
WHERE action IN ('commend', 'thank', 'congratulate', 'honor')
ORDER BY year DESC, sequence;
