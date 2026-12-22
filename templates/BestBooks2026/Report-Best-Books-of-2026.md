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

The guide is intended to help you discover books and decide what to read next. Its rankings summarize the included sources, not every book's literary merit or popularity. Coverage is incomplete across all possible publications; the source notes give the coverage of each included publication.

Coverage: 296 books from 12 publications across 26 lists.

Books are grouped by kind, with the kinds in alphabetical order. Within each kind, the books come in ranked order, highest first. Each heading is the book's title and any subtitle, linked to a search for it on Amazon; a two-sentence description follows, then **Author**, **Points** and, when known, **Contributors**, **Earlier English edition**, **Interviews** (links to interviews with the author, marked audio, video or text), **Publisher** and **Translation**. Appendixes list every book by title and by author. Titles ignore a leading "A", "An" or "The"; authors are sorted by surname; all sorting ignores case.

## Table of Contents {#contents}

- [How Books Were Chosen and Ranked](#method)
- [The sources](#sources)
- [The Top Ten in Fiction](#top-fiction)
- [The Top Ten in Nonfiction](#top-nonfiction)
{{#each groups}}
- [{{key}} ({{count}})](#{{anchor "kind" key}})
{{/each}}
- [Appendix A: Books by Title](#appendix-a)
- [Appendix B: Books by Author](#appendix-b)

## How Books Were Chosen and Ranked {#method}

### Which sources count

A source is one publication's year-end selection of the best books, however many lists it splits it into. A source counts only if it meets all five of these criteria:

1. **Serious.** It is a news or book-trade publication whose editors or critics review books as their work, or a documented year-end sales tally from an established measurer of book sales.
2. **Year-end.** It is the publication's own selection of the best books of 2026, published at the end of that year.
3. **Its own judgment.** Its staff or critics chose the books, or its count of sales did. Reader votes, paid placements, publishers' promotions, award shortlists and starred reviews do not count. An article framed for holiday reading or gifts qualifies only if it explicitly presents the publication's own independent year-end editorial selections.
4. **Open to check.** Its lists are public on the web, at addresses given below, so anyone can check them.
5. **Complete.** Every eligible book in each list used here is recorded, with its rank when the list numbers its books. Explicitly ineligible selections are identified and excluded. A publication with other lists not yet recorded is identified as partial coverage.

A source that qualifies counts exactly as much as any other. A book chosen by two lists of the same publication still has one source. The number of lists is not the number of independent sources, and a book can appear in more than one list.

### How books are ranked

Each qualifying source gives a book up to 100 points:

- **50 points for being chosen.** Every book a source chose gets these, whatever its place.
- **Up to 50 more by its place.** A book's place in the source's whole selection decides these: the top place gets all 50, the bottom place none, and the places between get a share in proportion.

A book's place is calculated from the source's own order; combined places are this guide's convention, not rankings issued by the publication. A numbered list gives its order directly. When a source has two numbered lists side by side, such as one for fiction and one for nonfiction, the two number 1 books share the first two places, the two number 2 books the next two, and so on, combining only the lists that have a book at that rank. Books a source lists without numbers share the places their list covers equally, so each gets the middle of those places. A source's headline list, such as its top ten, comes before the rest of its selection. A work repeated in a lower tier keeps its higher place and does not occupy another slot. An unranked final tier uses all remaining places in the publication’s declared selection, including places for works not imported or excluded for eligibility. Only eligible recorded books receive points. A one-book selection gives that book 100 points.

A book's points are the sum over the sources that chose it, so a book chosen by two sources can reach 200. The sum is rounded to one decimal place. Books are ordered by those points, then by how many sources chose them, then by title and author. Equal points and source counts indicate a tie in evidence; alphabetical order breaks the tie for display only. A top-ten cutoff may split a tie.

### What "best of 2026" means here

A book is eligible when a qualifying source selected it in its 2026 year-end list and a text-bearing English-language edition exists, including a translation. Books for young readers and graphic works can qualify, but explicitly wordless books do not. This is not a list limited to first publications in 2026. The source lists concern English-language editions; edition dates and language have not yet been checked title by title. A book known to have appeared in English before 2026 says so under **Earlier English edition**. Poetry and other genres can qualify.

### The sources {#sources}

This is a growing directory, not a survey of every 2026 list. Each list linked below is recorded in full for eligible works. The coverage statement for each publication counts unique works, not repeated appearances on its lists. Points use each publication's full selection, so the results may change as more lists are added.

#### ABC Arts (Australia) {#source-abc-arts-australia}

Australia’s national public broadcaster; the annual Arts roundup presents its book critics’ own selections. All eleven selections in the ABC Arts year-end article are included. The article has no numerical ranking. Recorded here: 11 of its 11 books. Checked 16 December 2026.

- [ABC Arts (Australia), Best Books of 2026](https://www.abc.net.au/news/2026-12-16/best-books-2026-half-his-age-jennette-mccurdy-kin-tayari-jones/107442950) (11 books)

#### Amazon {#source-amazon}

The Amazon Editors, who read and review books as their work, chose and ranked the year's best books on November 12. The editors' top 20, in the ranked order of Amazon's own article of 12 November, are recorded and scored as a list of 20. Amazon's full top 100 at amazon.com/bestbooks could not be read from a public page, so these points are provisional and will change when the larger list is recorded. Recorded here: 20 of its 20 books. Checked 20 December 2026.

- [Amazon, Best Books of 2026: Top 20](https://www.aboutamazon.com/news/books-and-authors/best-books-of-the-year-2026) (20 books)

#### The Atlantic {#source-the-atlantic}

A national magazine with professional book criticism; its editors chose ten new books for the annual list on December 3. All ten titles are included; the list is not ranked. Recorded here: 10 of its 10 books. Checked 16 December 2026.

- [The Atlantic, The Atlantic 10](https://www.theatlantic.com/books/2026/12/best-books-2026-emma-cline-marlon-james/689457/) (10 books)

#### Chicago Sun-Times and WBEZ {#source-chicago-sun-times-and-wbez}

A Chicago daily newspaper and its public radio partner; their staff chose one joint selection of the year's best books, counted as one source. All 23 books in the joint year-end selection of 17 December are included. They are listed alphabetically by author, not ranked. Recorded here: 23 of its 23 books. Checked 20 December 2026.

- [Chicago Sun-Times and WBEZ, Best Books of 2026](https://chicago.suntimes.com/graphics/arts-and-culture/2026/best-books-2026-new-releases-wbez-sun-times-staff-reads-gifts/) (23 books)

#### The Guardian {#source-the-guardian}

A UK newspaper; its critics chose the best fiction of the year, published December 5. All 28 titles of the best fiction roundup are included, unranked. The Guardian's other lists of the year, such as nonfiction, are not yet recorded, so coverage is partial. Recorded here: 28 of its 28 books. Checked 19 December 2026.

- [The Guardian, The Best Fiction of 2026](https://www.theguardian.com/books/2026/dec/05/the-best-fiction-of-2026) (28 books)

#### The Independent {#source-the-independent}

A UK newspaper; three named culture journalists chose and reviewed their own year-end picks in its Culture/Books/Features section. All 18 individually headed choices in the December 12 year-end editorial article were checked. The headline and introduction explicitly describe the year's best books; the URL's gift-guide label does not change the editorial nature of the selections. No numerical ranks are stated. Incidental mentions and honorable mentions do not count. Recorded here: 18 of its 18 books. Checked 16 December 2026.

- [The Independent, 18 Best Books of 2026](https://www.independent.co.uk/arts-entertainment/books/features/best-books-2026-gift-guide-b3100378.html) (18 books)

#### The New York Times {#source-the-new-york-times}

The editors of the New York Times Book Review chose the ten best books of the year, published December 1. All ten titles, five fiction and five nonfiction, are included unranked and scored as a list of 10. The 100 Notable Books of 2026 are not yet recorded, so these points are provisional and will change when the larger list is recorded. Recorded here: 10 of its 10 books. Checked 19 December 2026.

- [The New York Times, The 10 Best Books of 2026](https://www.nytimes.com/2026/12/01/books/review/10-best-books-2026.html) (10 books)

#### The New Yorker {#source-the-new-yorker}

The magazine’s editors and critics selected 24 essential reads for its December 2 year-end list. All 24 essentials (12 nonfiction and 12 fiction or poetry) are included; they are alphabetized by author, not ranked. The ongoing All Books collection is not the year-end selection. Recorded here: 24 of its 24 books. Checked 16 December 2026.

- [The New Yorker, The Essential Reads](https://www.newyorker.com/best-books-2026) (24 books)

#### NPR {#source-npr}

A national news organization with professional book criticism; Maureen Corrigan, book critic for NPR's Fresh Air, chose the ten best books of the year, published December 9. All ten titles of Fresh Air critic Maureen Corrigan's year-end list are included, unranked, and scored as a list of 10. NPR's Books We Love, more than 380 books chosen by its staff and critics, is not yet recorded, so these points reflect partial coverage of the publication's selection. Recorded here: 10 of its 10 books. Checked 21 December 2026.

- [NPR, Maureen Corrigan Picks the 10 Best Books of 2026](https://www.stlpr.org/npr/2026-12-09/maureen-corrigan-picks-the-10-best-books-of-2026) (10 books)

#### Publishers Weekly {#source-publishers-weekly}

The book trade's weekly magazine since 1872; its reviews editors choose the list each year. All 150 announced titles on thirteen lists were reviewed, including 100 adult and 50 children’s or young-adult selections. Of these, 149 eligible works are ranked; one explicitly wordless picture book (Night Ride) is excluded. The Top 10 precede the other 140 published placements; the declared size remains 150. Recorded here: 149 of its 150 books, with 1 book left out as not eligible. Checked 16 December 2026.

- [Publishers Weekly: how the selection was made](https://best-books.publishersweekly.com/pw/best-books/2026)
- [Publishers Weekly, Top 10](https://best-books.publishersweekly.com/pw/best-books/2026/top-10) (10 books)
- [Publishers Weekly, Comics](https://best-books.publishersweekly.com/pw/best-books/2026/comics) (5 books)
- [Publishers Weekly, Fiction](https://best-books.publishersweekly.com/pw/best-books/2026/fiction) (20 books)
- [Publishers Weekly, Lifestyle](https://best-books.publishersweekly.com/pw/best-books/2026/lifestyle) (5 books)
- [Publishers Weekly, Middle Grade](https://best-books.publishersweekly.com/pw/best-books/2026/middle-grade) (15 books)
- [Publishers Weekly, Mystery](https://best-books.publishersweekly.com/pw/best-books/2026/mystery) (12 books)
- [Publishers Weekly, Nonfiction](https://best-books.publishersweekly.com/pw/best-books/2026/nonfiction) (25 books)
- [Publishers Weekly, Picture Books](https://best-books.publishersweekly.com/pw/best-books/2026/picture-books) (19 books; 1 book left out: Night Ride by Christopher Myers is explicitly wordless)
- [Publishers Weekly, Poetry](https://best-books.publishersweekly.com/pw/best-books/2026/poetry) (5 books)
- [Publishers Weekly, Religion](https://best-books.publishersweekly.com/pw/best-books/2026/religion) (4 books)
- [Publishers Weekly, Romance](https://best-books.publishersweekly.com/pw/best-books/2026/romance) (6 books)
- [Publishers Weekly, Science Fiction, Fantasy and Horror](https://best-books.publishersweekly.com/pw/best-books/2026/sf-fantasy-horror) (8 books)
- [Publishers Weekly, Young Adult](https://best-books.publishersweekly.com/pw/best-books/2026/young-adult) (15 books)

#### Slate {#source-slate}

An online magazine with professional book criticism; its book critic, Laura Miller, chose the ten best books of the year, published December 6. All ten titles are included; the list is not ranked. Recorded here: 10 of its 10 books. Checked 21 December 2026.

- [Slate, The 10 Best Books of 2026](https://slate.com/culture/2026/12/best-books-2026-nonfiction-novels.html) (10 books)

#### TIME {#source-time}

A national news magazine since 1923; its books editor and staff journalists choose the list through year-round reading and debate. The full annual selection contains 100 distinct titles: 56 fiction, 38 nonfiction and 6 poetry. The two ranked top-ten lists overlap the collection; they form the joint first tier, and the remaining 80 unranked titles form the second tier. TIME does not publish a combined ranking. Recorded here: 100 of its 100 books. Checked 16 December 2026.

- [TIME: how the selection was made](https://time.com/article/2026/11/17/how-we-chose-100-must-read-books-of-2026/)
- [TIME, Top 10 Fiction](https://time.com/article/2026/12/11/the-10-best-fiction-books-of-2026/) (10 books)
- [TIME, Top 10 Nonfiction](https://time.com/article/2026/12/08/the-10-best-nonfiction-books-of-2026/) (10 books)
- [TIME, 100 Must-Read Books](https://time.com/collection/must-read-books/2026/) (100 books)

#### Also considered {#source-considered}

These publications were weighed by the same criteria. Their books do not count here, for the reason given.

- **Audible:** Its editors choose the year's best listens, judged as audio productions and including podcasts and Audible Originals, so it is not a selection of books. The books its parent company's editors chose are counted under Amazon.
- **Boston Globe:** No 2026 year-end selection of books from the Globe was found when this guide was checked on December 21.
- **Los Angeles Times:** No 2026 year-end selection of books from the Times was found when this guide was checked on December 21.
- **Royal Society:** Its Trivedi Science Book Prize names a winner and a shortlist, and award shortlists do not count (criterion 3).
- **The Times (London):** No 2026 books of the year from The Times were found when this guide was checked on December 21.
- **The Washington Post:** The Post closed its books section, Book World, in February 2026, and no 2026 year-end selection of books from it was found when this guide was checked on December 21.

## The Top Ten in Fiction {#top-fiction}

{{#eachSorted records "standing_order"}}
{{#if fiction_place}}
{{fiction_place}}. [{{title}}](#{{anchor "book" title}}), by {{author}}
{{/if}}
{{/eachSorted}}

## The Top Ten in Nonfiction {#top-nonfiction}

{{#eachSorted records "standing_order"}}
{{#if nonfiction_place}}
{{nonfiction_place}}. [{{title}}](#{{anchor "book" title}}), by {{author}}
{{/if}}
{{/eachSorted}}

{{#each groups}}
## {{key}} ({{count}}) {{headingId "kind" key}}

{{#each records}}
### [{{title}}{{#if subtitle}}: {{subtitle}}{{/if}}]({{editions_url}}) {{headingId "book" title}}

{{#if summary}}
{{summary}}{{#if summary_url}} ([Wikipedia]({{summary_url}})){{/if}}

{{/if}}
**Author:** {{author}}{{#if contributors}}\
**Contributors:** {{contributors}}{{/if}}{{#if first_published}}\
**Earlier English edition:** {{first_published}}{{/if}}{{#if interviews}}\
**Interviews:** {{interviews}}{{/if}}\
**Points:** {{points}} ({{sources}} {{plural sources "source"}}){{#if publisher}}\
**Publisher:** {{publisher}}{{/if}}{{#if translation}}\
**Translation:** {{translation}}{{/if}}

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
