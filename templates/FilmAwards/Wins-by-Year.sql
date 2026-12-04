-- Wins-by-Year.sql -- every win, newest first.

SELECT year, prize, title, credits
FROM wins
ORDER BY year DESC, prize, title;
