---
table: view_books_most_recommended
filter: year = 2026
sort: lists DESC, CASE WHEN lower(title) LIKE 'the %' THEN substr(title, 5) WHEN lower(title) LIKE 'an %' THEN substr(title, 4) WHEN lower(title) LIKE 'a %' THEN substr(title, 3) ELSE title END COLLATE NOCASE
group: genre
description: The best English-language books of 2026, as Publishers Weekly and TIME chose them, by kind of book with the most recommended first, each title linked to its editions on Amazon.
---
# The Best Books of 2026

{{!-- Report-Best-Books-of-2026.md: the year's round-up, to read, to paste into an email, or to attach as a Word file.
     Save it from Run Report as a Word document, and DbDo keeps the Markdown beside it. --}}
A round-up of the books that Publishers Weekly and TIME named the best of 2026, gathered with DbDo, a database program made for people who use a screen reader. Prepared {{today}}.

This round-up covers **{{count}} {{plural count "book"}}**, grouped by kind of book, with the kinds in alphabetical order. Within each kind, a book chosen by more than one list comes first, then the rest by title. Each title links to the book on Amazon, where its hardcover, paperback, Kindle and audiobook editions are listed. Below each title comes the publisher's description of the book, when one was found, and then the details on record, one per line, in alphabetical order: **Author**, **Chosen by**, **Publisher**, **Subtitle**, **Topic** and **Translation**, each shown only when known. Appendixes list every book by title and by author. Titles ignore a leading "A", "An" or "The"; authors are sorted by surname; all sorting ignores case.

## Table of Contents {#contents}

{{#each groups}}
- [{{key}} ({{count}})](#{{anchor "kind" key}})
{{/each}}
- [Appendix A: Books by Title](#appendix-a-books-by-title)
- [Appendix B: Books by Author](#appendix-b-books-by-author)

{{#each groups}}
## {{key}} ({{count}}) {{headingId "kind" key}}

{{#each records}}
### [{{title}}]({{editions_url}}) {{headingId "book" title}}

{{#if summary}}
{{summary}}

{{/if}}
**Author:** {{author}}

**Chosen by:** {{chosen_by}}

{{#if publisher}}
**Publisher:** {{publisher}}

{{/if}}
{{#if subtitle}}
**Subtitle:** {{subtitle}}

{{/if}}
{{#if topic}}
**Topic:** {{topic}}

{{/if}}
{{#if translation}}
**Translation:** {{translation}}

{{/if}}
{{/each}}
{{/each}}
## Appendix A: Books by Title {#appendix-a-books-by-title}

{{#eachSorted records "title"}}
- [{{title}}](#{{anchor "book" title}}), by {{author}}
{{/eachSorted}}

## Appendix B: Books by Author {#appendix-b-books-by-author}

{{#eachSorted records "author" "surname"}}
- {{author}}: [{{title}}](#{{anchor "book" title}})
{{/eachSorted}}
