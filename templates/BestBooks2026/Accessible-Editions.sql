-- Accessible-Editions.sql -- possible digital editions: the Internet Archive's copy
-- (free, borrowable, or for print-disabled readers), or an e-book Google sells. Accessibility and availability require checking.

SELECT title, author, ebook_access, google_ebook, archive_url
FROM books
WHERE ebook_access IN ('free to read', 'borrowable', 'for print-disabled readers') OR google_ebook = 'yes'
ORDER BY title COLLATE NOCASE;
