---
table: view_books_most_recommended
filter: year = 2026
sort: genre COLLATE NOCASE, standing
group: genre
description: The best books of 2026, as qualifying year-end lists chose them, ranked by an open method, by kind of book, each with a search for it on Amazon.
---
# The Best Books of 2026

{{!-- Report-Best-Books-of-2026.md: the year's round-up, to read, to paste into an email, or to attach as a Word file.
     Save it from Run Report as a Word document, and DbDo keeps the Markdown beside it. makeBestBooks2026 writes the
     criteria and the sources into it from sCriteria and lists.tsv, and the public page says the same. --}}
An accessible guide to the books chosen by year-end best-books lists of 2026, ranked by an open method, gathered with DbDo, a database program made for people who use a screen reader. Prepared {{today}}.

This guide covers **{{count}} {{plural count "book"}}**, grouped by kind of book, with the kinds in alphabetical order. Within each kind, the books come in ranked order, highest first. Under each title come its details: **Author**, **Chosen by**, **Points**, and then, when known, **First published**, **Publisher**, **Subtitle**, **Topic** and **Translation**. Each entry ends with a link that searches Amazon for the book; the search shows whatever editions Amazon has, which may or may not include an e-book or audiobook. Appendixes list every book by title and by author. Titles ignore a leading "A", "An" or "The"; authors are sorted by surname; all sorting ignores case.

## Table of Contents {#contents}

- [How Books Were Chosen and Ranked](#method)
- [The Top Ten](#top-ten)
- [Chosen by More Than One Source](#more-than-one)
{{#each groups}}
- [{{key}} ({{count}})](#{{anchor "kind" key}})
{{/each}}
- [Appendix A: Books by Title](#appendix-a)
- [Appendix B: Books by Author](#appendix-b)

## How Books Were Chosen and Ranked {#method}

### Which sources count

A source is one publication's year-end selection of the best books, however many lists it splits it into. A source counts only if it meets all five of these criteria:

1. **Serious.** It is a news or book-trade publication whose editors or critics review books as their work, or a sales tally from an established measurer of book sales.
2. **Year-end.** It is the publication's own selection of the best books of 2026, published at the end of that year.
3. **Its own judgment.** Its staff or critics chose the books, or its count of sales did. Reader votes, paid placements, publishers' promotions, award shortlists and starred reviews do not count.
4. **Open to check.** Its lists are public on the web, at addresses given below, so anyone can check them.
5. **Complete.** Every book in the lists used here is recorded, with its rank when the list numbers its books.

A source that qualifies counts exactly as much as any other. A book chosen by two lists of the same publication still has one source.

### How books are ranked

Each qualifying source gives a book up to 100 points:

- **50 points for being chosen.** Every book a source chose gets these, whatever its place.
- **Up to 50 more by its place.** A book's place in the source's whole selection decides these: the top place gets all 50, the bottom place none, and the places between get a share in proportion.

A book's place comes from the source's own order. A numbered list gives its order directly. When a source has two numbered lists side by side, such as one for fiction and one for nonfiction, the two number 1 books share the first two places, the two number 2 books the next two, and so on. Books a source lists without numbers share the places their list covers equally, so each gets the middle of those places. A source's headline list, such as its top ten, comes before the rest of its selection.

A book's points are the sum over the sources that chose it, so a book chosen by two sources can reach 200. Books are ranked by points, then by how many sources chose them, then by title. Within each kind of book, the books come in that order, so books with equal points come in title order. The place shown with each book is its place among all the books.

### What "best of 2026" means here

A book is here because a qualifying source chose it as one of the best books of 2026. That is the test; the year of each book's first edition was not checked one by one. A book known to have come out in English before 2026 says so, under **First published**.

### The sources

**Publishers Weekly.** The book trade's weekly magazine since 1872; its reviews editors choose the list each year. Its editors picked the 150 best books of the year, 50 of them for children and teens; its Top 10 come first, the rest share the places after them.

**TIME.** A national news magazine since 1923; its books editor and staff journalists choose the list through year-round reading and debate. TIME names 100 must-read books each year; its two numbered top-ten lists, fiction and nonfiction, are taken as the head of those 100, side by side.

Two sources qualify so far. Each list below links to the list itself; the lists were checked on 16 December 2026. These are the adult books in each source's selection: Publishers Weekly's poetry, comics and children's lists, and the rest of TIME's 100 must-read books, are not yet included.

- [Publishers Weekly, Top 10](https://best-books.publishersweekly.com/pw/best-books/2026/top-10) (10 books)
- [Publishers Weekly, Fiction](https://best-books.publishersweekly.com/pw/best-books/2026/fiction) (20 books)
- [Publishers Weekly, Lifestyle](https://best-books.publishersweekly.com/pw/best-books/2026/lifestyle) (5 books)
- [Publishers Weekly, Mystery](https://best-books.publishersweekly.com/pw/best-books/2026/mystery) (12 books)
- [Publishers Weekly, Nonfiction](https://best-books.publishersweekly.com/pw/best-books/2026/nonfiction) (25 books)
- [Publishers Weekly, Religion](https://best-books.publishersweekly.com/pw/best-books/2026/religion) (4 books)
- [Publishers Weekly, Romance](https://best-books.publishersweekly.com/pw/best-books/2026/romance) (6 books)
- [Publishers Weekly, Science Fiction, Fantasy and Horror](https://best-books.publishersweekly.com/pw/best-books/2026/sf-fantasy-horror) (8 books)
- [TIME, Top 10 Fiction](https://time.com/article/2026/12/11/the-10-best-fiction-books-of-2026/) (10 books)
- [TIME, Top 10 Nonfiction](https://time.com/article/2026/12/08/the-10-best-nonfiction-books-of-2026/) (10 books)

## The Top Ten {#top-ten}

{{#eachSorted records "standing_order"}}
{{#if top_ten}}
{{standing}}. [{{title}}](#{{anchor "book" title}}), by {{author}} ({{points}} points)
{{/if}}
{{/eachSorted}}

## Chosen by More Than One Source {#more-than-one}

{{#eachSorted records "standing_order"}}
{{#if multiple}}
- [{{title}}](#{{anchor "book" title}}), by {{author}} ({{points}} points)
{{/if}}
{{/eachSorted}}

{{#each groups}}
## {{key}} ({{count}}) {{headingId "kind" key}}

{{#each records}}
### {{title}} {{headingId "book" title}}

**Author:** {{author}}

**Chosen by:** {{chosen_by}}

**Points:** {{points}}, from {{sources}} {{plural sources "source"}}; place {{standing}} of {{books}}

{{#if first_published}}
**First published:** {{first_published}}

{{/if}}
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
[Search Amazon for {{title}} by {{author}}]({{editions_url}})

{{/each}}
{{/each}}
## Appendix A: Books by Title {#appendix-a}

{{#eachSorted records "title"}}
- [{{title}}](#{{anchor "book" title}}), by {{author}}
{{/eachSorted}}

## Appendix B: Books by Author {#appendix-b}

{{#eachSorted records "author" "surname"}}
- {{author}}: [{{title}}](#{{anchor "book" title}})
{{/eachSorted}}
