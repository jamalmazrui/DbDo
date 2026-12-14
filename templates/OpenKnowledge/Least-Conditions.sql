-- Least-Conditions.sql -- the collections that ask nothing, or only credit.
--
-- These are the easiest to reuse: public domain, CC0 or CC BY, so a book you sell
-- or a podcast you make from them needs at most a line of credit.

SELECT terms, title, category
FROM collections
WHERE terms IN ('No conditions', 'Give credit')
ORDER BY terms DESC, title;
