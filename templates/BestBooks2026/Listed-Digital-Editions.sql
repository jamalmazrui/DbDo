-- Listed-Digital-Editions.sql -- formats explicitly listed by a publisher or library; not an accessibility guarantee.

SELECT title, author, listed_formats, formats_url, formats_checked, standing
FROM books
WHERE coalesce(listed_formats, '') <> ''
ORDER BY standing;
