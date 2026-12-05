-- Wins-by-Year.sql -- every win, newest first.

SELECT year, prize, name, credits
FROM wins
ORDER BY year DESC, prize, name;
