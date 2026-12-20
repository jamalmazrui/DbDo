r"""makeBestBooks2026.py -- builds templates\BestBooks2026\BestBooks2026.db: the books that qualifying sources named the best
of the year, each linked to the lists that chose it, with a status field to keep your own reading list.

WHY (12 December 2026, Jamal: "enhance this from ChatGPT as an optional public db", with 2026BookRecommendations.db,
which ChatGPT made from Publishers Weekly's ten Best Books of 2026 lists and TIME's two top-ten lists). Its 106 books,
10 lists and 110 picks are the data here, in data\BestBooks2026 as three tab-separated files that travel with the repository:

    lists.tsv   publication, name, year, selections, url -- one line per published list
    books.tsv   title, subtitle, author, category, topic, publisher, translation, first_published, contributors -- one line per book
    picks.tsv   title, author, publication, list, year, rank -- one line per book on a list; rank only where the
                list numbers its books (TIME's do, from 10 down to 1; Publishers Weekly's are alphabetical)

Next December, adding that year's lists and picks to the same files keeps every year in one database. The picks were
checked against the lists themselves on 12 December 2026: Publishers Weekly's fiction and Top 10 lists and both of
TIME's, ranks included.

WHAT CHANGED FROM CHATGPT'S DATABASE, by the Homer database rules:
    - tables are books and lists, with DbDo's standard fields (added, edited, notes, tags, url, marked, look, prime);
      a book's lists are maps, so Enter on a book lists them and Enter on a list lists its books;
    - the counts ChatGPT stored (ListCount, Selections) are worked out, not typed, so they cannot disagree;
    - genre comes from the Publishers Weekly list a book is on (Mystery, Romance and so on), else its category;
    - a book's url is a Kindle search for it, and audio_search an Audible search, as ChatGPT gave; the Seattle library
      search is left out of a public database, since it serves one city;
    - status (want to read, reading, read) keeps your own reading list; ReadingStatus and Notes were empty;
    - each book's notes say it all in words, with its lists and ranks, and Control+Shift+H shows them as a page.

PUBLIC FACTS (12 December 2026, Jamal: "For each book recommended, did you gather as much public metadata as possible
about its sources of digital editions (accessible electronic text or audio) and about the author/writer?" -- it had not;
and then his biblio.py, which asked the same free sources). scripts\bookFacts.py asks Open Library, Google Books,
Wikidata and Wikipedia, with no key or sign-in, and keeps the answers in data\BestBooks2026\cache for 30 days:
    - a book's published date, pages, ISBN, Open Library and Google Books pages, and its e-book access: free to read,
      borrowable, or for print-disabled readers through the Internet Archive, with the Archive's copy; whether Google
      sells it as an e-book; searches at WorldCat, OverDrive (Libby), Libro.fm and Audible, and a Kindle search as its url;
    - a writers table: each writer's description, birth, death, countries, occupations, awards with years, Wikipedia and
      Wikidata, and the opening of the Wikipedia article in the notes, credited; Enter on a book lists its writers.
A source that does not answer leaves the book as the lists give it. The NLS BARD API is probed once a build and logged,
to learn its endpoints for the next cycle. --offline uses the cache alone.

BESTBOOKS BECAME BESTBOOKS2026 (16 December 2026, Jamal: "rename BestBooks to BestBooks2026 throughout Homer, and make
improvements after reviewing ChatGPT feedback"; then "I want both BestBooks2026.db (the new name) and BestBooks2026 as a
GH page"; then "create and implement an explicit ranking algorithm ... each source carries the same weight"). One year
per database now, named for its year; iYear below is the one place the year is set, so BestBooks2027 is a copy of this
script and its data folder with iYear changed. What changed:
    - sources.tsv names each source publication that qualifies, by the inclusion criteria in sCriteria below, with how
      many books its full selection holds (its size) and why it qualifies; a list whose publication is not in it stops
      the build, so no list counts without a source that meets the criteria;
    - lists.tsv gains tier: 1 for a source's headline lists (PW's Top 10, TIME's two numbered top tens), 2 for the
      rest of its selection; books.tsv gains first_published, for a book whose first English edition came out before
      the lists' year (Padma's All American, 4 November 2025, by Knopf's own page);
    - every book gets points, sources and standing by the algorithm in scoreBooks, explained in words in sCriteria;
    - the round-up report no longer reprints publishers' descriptions; since 19 December 2026 the summary field holds the opening of the book's English Wikipedia article, linked and shared under CC BY-SA 4.0, when there is one (bookFacts.wikipediaBook), else the original topic, and the page and reports show it first, under a heading that carries the subtitle after a colon; its links say what they are: "Search Amazon for <title> by <author>";
    - writePage writes the public page, BestBooks2026.md, from the database just built, into MyPages' pages folder
      when C:\MyPages sits beside DbDo, so both products derive from the same records;
    - a co-author line such as "Avital Norman Nathman, with Deborah Wage" splits into two clean names.

CLAUDE2 (16 December 2026, night; Jamal: "fully respond to ChatGPT suggestions"). ChatGPT4's builder is the base:
its input validation, exclusions, contributors, staged page and metadataStatus fact are kept. Changed here: The
Independent is not a source (its list is a gift guide, which fails criterion 2, and its page could not be checked);
the noise check looks for the words again, not only headings; the writers index takes the source's spelling of each
name; a database not yet packed is not a failure, since DbDo's build packs it; "place" replaces "display position";
the sources section groups each source with its own lists.

CLAUDE3 (16 December 2026, night): ChatGPT5's builder is the base. Accepted: The Independent restored (ChatGPT read
the primary article: a December 12 culture-desk selection of 18 books of 2026 by named critics, which meets criteria 2
and 3); listed_formats, formats_url and formats_checked, with their checks; the sharper topics; the coverage sentence;
source subheadings. Changed: format check dates are written out on the page, as source dates are.

CLAUDE4 (17 December 2026): ChatGPT6's builder and data are the base, with all 100 of TIME's selection. Changed: the
TIME source note no longer tells readers how the titles were gathered (collection filters, a separate index); that is
working detail for the notes, not the page.

    scripts\makeBestBooks2026 [--due]

The log goes to logs\DbDo-makeBestBooks2026-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import datetime, io, os, re, sys, time, traceback, urllib.parse

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import bookFacts
import kbCore

iYear = 2026
sPageVersion = "v1.10.0"
sDbName = "BestBooks%d" % iYear
sData = os.path.join(kbCore.sProject, "data", sDbName)
lsStatuses = ["want to read", "reading", "read"]

dSpecs = {
    "books": (["title", "subtitle", "author", "category", "genre", "topic", "summary", "summary_url", "interviews", "publisher", "translation", "contributors", "year", "first_published", "points", "sources", "standing", "status",
               "published", "pages", "isbn", "listed_formats", "formats_url", "formats_checked", "ebook_access", "google_ebook", "archive_url", "audio_search", "librofm_search",
               "overdrive_search", "library_search", "open_library", "google_books"],
              ["title", "author"], ["title", "author"]),
    "lists": (["publication", "name", "year", "selections", "tier"], ["publication", "name", "year"], ["publication", "name", "year"]),
    "writers": (["name", "description", "born", "died", "country", "occupation", "awards", "wikipedia", "wikidata"], ["name"], ["name"]),
}
dIds = {"books": "book_id", "lists": "list_id", "writers": "writer_id"}
sCache = os.path.join(sData, "cache")
dTypes = {"audio_search": "TEXTURL", "author": "TEXTLINE", "category": "TEXTLINE", "genre": "TEXTLINE", "name": "TEXTLINE",
          "publication": "TEXTLINE", "publisher": "TEXTLINE", "selections": "INTEGER", "status": "TEXTLINE", "subtitle": "TEXTLINE",
          "title": "TEXTLINE", "topic": "TEXTLINE", "summary": "TEXTMEMO", "summary_url": "TEXTURL", "interviews": "TEXTMEMO", "translation": "TEXTLINE", "contributors": "TEXTLINE", "year": "INTEGER", "first_published": "TEXTLINE",
          "points": "REAL", "sources": "INTEGER", "standing": "INTEGER", "tier": "INTEGER",
          "archive_url": "TEXTURL", "awards": "TEXTMEMO", "born": "TEXTLINE", "country": "TEXTLINE", "description": "TEXTLINE",
          "died": "TEXTLINE", "ebook_access": "TEXTLINE", "google_books": "TEXTURL", "google_ebook": "TEXTLINE", "isbn": "TEXTLINE",
          "listed_formats": "TEXTLINE", "formats_url": "TEXTURL", "formats_checked": "TEXTDATE",
          "library_search": "TEXTURL", "librofm_search": "TEXTURL", "occupation": "TEXTLINE", "open_library": "TEXTURL",
          "overdrive_search": "TEXTURL", "pages": "INTEGER", "published": "TEXTLINE", "wikidata": "TEXTLINE", "wikipedia": "TEXTURL"}
dKinds = {"on_list": "A list that named this book among the year's best; the link's notes give its rank when the list numbers its books.",
          "written_by": "A writer of this book, as the selecting source credits them."}
dEbookAccess = {"public": "free to read", "borrowable": "borrowable", "printdisabled": "for print-disabled readers", "no_ebook": "none"}

dDescriptions = {
    ("*", ""): ("The books qualifying year-end lists named the best of the year, each linked to the lists that chose it. Mark "
                "the ones you want, or set their status, to keep your own reading list; Enter on a book lists its lists."),
    ("books", ""): "Every book on the lists. Enter lists the lists that chose it; Control+P is not needed, but Control+Shift+U opens a Kindle search for it.",
    ("lists", ""): "Every published list of the year's best books. Enter lists its books; Control+Shift+U opens the list itself.",
    ("books", "title"): "The book's title.",
    ("books", "subtitle"): "Its subtitle, when it has one.",
    ("books", "author"): "Its author, or authors, as the list names them.",
    ("books", "category"): "Fiction, Nonfiction, Poetry or another category. Control+F2 lists them.",
    ("books", "genre"): "The Publishers Weekly list it is on, such as Mystery or Romance, else its category. Control+F2 lists them.",
    ("books", "topic"): "What the book is about, in a few words.",
    ("books", "summary"): "What the book is about, in two sentences: written for this guide when it has them, else the opening of its English Wikipedia article, shared under CC BY-SA 4.0, else its topic.",
    ("books", "summary_url"): "The Wikipedia article the summary comes from; blank when the summary is the book's own topic.",
    ("books", "interviews"): "Links to interviews with the author about the book, at most one each of audio, video and text, such as \"[NPR (audio)](url)\"; blank when none was found.",
    ("books", "publisher"): "Its publisher.",
    ("books", "listed_formats"): "Selected digital or large-print formats listed by a publisher or library; blank means not checked, not unavailable. This is not a screen reader accessibility test.",
    ("books", "formats_url"): "The publisher or library record supporting the listed formats.",
    ("books", "formats_checked"): "The date the linked format evidence was checked.",
    ("books", "contributors"): "Illustrators or editors specifically credited by a source, with their roles; separate from authors.",
    ("books", "translation"): "Who translated it, and from what language, for a book first written in another.",
    ("books", "year"): "The year of the lists that chose it.",
    ("books", "first_published"): "A documented English edition before the lists' year; not necessarily the earliest known anywhere.",
    ("books", "points"): "Its ranking points: up to 100 from each qualifying source that chose it, 50 for being chosen and up to 50 more by its place.",
    ("books", "sources"): "How many qualifying sources chose it.",
    ("books", "standing"): "Its place among all the books by points, then sources, title and author; 1 is the highest.",
    ("lists", "tier"): "1 for a source's headline list, such as a top ten; 2 for the rest of its selection.",
    ("books", "status"): "Your own reading status: want to read, reading, or read. Control+F2 picks one.",
    ("books", "audio_search"): "An Audible search for the book, to find its audiobook.",
    ("books", "published"): "When it was published, from Google Books.",
    ("books", "pages"): "How many pages it has, from Google Books or Open Library.",
    ("books", "isbn"): "Its ISBN, the number a library or store finds it by.",
    ("books", "ebook_access"): ("Open Library's e-book access: free to read, borrowable, for print-disabled readers (through the "
                                "Internet Archive), or none. Control+F2 lists them."),
    ("books", "google_ebook"): "Whether Google Books sells it as an e-book: yes or no.",
    ("books", "archive_url"): "The Internet Archive's copy, when it has one, to read or borrow.",
    ("books", "librofm_search"): "A Libro.fm search for its audiobook, bought through an independent bookstore.",
    ("books", "overdrive_search"): "An OverDrive search, for the e-book or audiobook your public library lends through Libby.",
    ("books", "library_search"): "A WorldCat search, to find it in a library near you.",
    ("books", "open_library"): "Its Open Library page.",
    ("books", "google_books"): "Its Google Books page.",
    ("writers", ""): "Every writer of the books, with facts from Open Library, Wikidata and Wikipedia. Enter lists their books.",
    ("writers", "name"): "The writer's name.",
    ("writers", "description"): "Who they are, in a few words, from Wikidata.",
    ("writers", "born"): "When they were born.",
    ("writers", "died"): "When they died, for a writer no longer living.",
    ("writers", "country"): "The countries they are citizens of, from Wikidata.",
    ("writers", "occupation"): "Their occupations, from Wikidata.",
    ("writers", "awards"): "The awards they have won, with years, from Wikidata; one to a line.",
    ("writers", "wikipedia"): "Their English Wikipedia article; its opening is in the notes.",
    ("writers", "wikidata"): "Their Wikidata item, such as Q42.",
    ("lists", "publication"): "Who published the list, such as Publishers Weekly or TIME.",
    ("lists", "name"): "The list's name, such as Mystery or Top 10 Fiction.",
    ("lists", "year"): "The year the list chose its books from.",
    ("lists", "selections"): "How many books it chose, counted from its links.",
}

dCompanions = {
    "BestBooks2026.inix": """; BestBooks2026.inix -- how this database opens, and how each table is heard.
;
; BESTBOOKS. The books qualifying year-end lists named the best of the year. The window opens on books, by title. The
; question mark reads a book's topic and the lists that chose it; Enter lists those lists, and Backspace comes back.
; Control+Shift+U opens a Kindle search for the book. Set status, or mark the books you want, to keep a reading list.
;
; scripts\\makeBestBooks2026 in DbDo's development folder builds this database and writes this file.

[Database]
; A REFERENCE DATABASE: rebuilt from the lists, so the copy DbDo opens follows each newer build.
FollowTemplate = yes

InitialTable = books

[Table:books]

SelectFields = title, author, genre, status
OrderFields = title

[Table:lists]

SelectFields = publication, name, year, selections
OrderFields = year DESC, publication, name
""",
    "Report-Reading-List.md": """---
table: books
filter: marked = 1 OR status IN ('want to read', 'reading')
sort: genre, title
group: genre
description: The books you marked or want to read, by genre, with what each is about and where to find it.
---
# My Reading List

Prepared {{today}} from BestBooks2026.

{{#each groups}}
## {{key}}

{{#each records}}
### {{title}}{{#if subtitle}}: {{subtitle}}{{/if}}, by {{author}}

{{#if summary}}{{summary}}{{else}}{{topic}}.{{/if}}{{#if translation}} Translated {{translation}}.{{/if}}

- Kindle: {{url}}
- Audiobook: {{audio_search}}

{{/each}}
{{count}} {{plural count "book"}} in this genre.

{{/each}}
**{{count}} {{plural count "book"}} in all.**
""",
    # THE YEAR'S ROUND-UP (13 December 2026, Jamal: "a report that produces a report of the best (most recommended,
    # English) books of 2026 ... in both a .md and a .docx format ... Each book heading should be an h3 and each book
    # category should be an h2"). It reads view_books_most_recommended in templateViews, which counts each book's lists
    # and makes its Amazon link to every edition; Run Report saves it as Word with the Markdown beside it.
    "Report-Best-Books-of-2026.md": """---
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

<<COVERAGE>>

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

<<CRITERIA>>

### The sources {#sources}

<<SOURCES>>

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
**Author:** {{author}}{{#if contributors}}\\
**Contributors:** {{contributors}}{{/if}}{{#if first_published}}\\
**Earlier English edition:** {{first_published}}{{/if}}{{#if interviews}}\\
**Interviews:** {{interviews}}{{/if}}\\
**Points:** {{points}} (rank {{standing}} of {{books}}, {{sources}} {{plural sources "source"}}){{#if publisher}}\\
**Publisher:** {{publisher}}{{/if}}{{#if translation}}\\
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
""",
    "On-Both-Publications.sql": """-- On-Both-Publications.sql -- the books that more than one qualifying source chose.

SELECT b.title, b.author, b.genre, b.topic
FROM books b
WHERE (SELECT count(DISTINCT l.publication) FROM maps m JOIN lists l ON l.prime = m.prime2
       WHERE m.tbl1 = 'books' AND m.prime1 = b.prime AND m.kind = 'on_list' AND m.tbl2 = 'lists') > 1
ORDER BY b.title COLLATE NOCASE;
""",
    "Writers-With-Awards.sql": """-- Writers-With-Awards.sql -- the writers Wikidata knows awards for, with the awards, and how many of the books are theirs.

SELECT w.name, w.country, w.awards,
       (SELECT count(*) FROM maps m WHERE m.tbl2 = 'writers' AND m.prime2 = w.prime AND m.kind = 'written_by') AS books
FROM writers w
WHERE coalesce(w.awards, '') <> ''
ORDER BY w.name COLLATE NOCASE;
""",
    "Ranked-Lists.sql": """-- Ranked-Lists.sql -- numbered lists, best first: each list, its rank and its book.

SELECT l.name AS list, CAST(substr(m.notes, 8) AS INTEGER) AS rank, b.title, b.author
FROM maps m
JOIN lists l ON l.prime = m.prime2
JOIN books b ON b.prime = m.prime1
WHERE m.kind = 'on_list' AND m.notes LIKE 'number %'
ORDER BY l.name, rank;
""",
    "Accessible-Editions.sql": """-- Accessible-Editions.sql -- possible digital editions: the Internet Archive's copy
-- (free, borrowable, or for print-disabled readers), or an e-book Google sells. Accessibility and availability require checking.

SELECT title, author, ebook_access, google_ebook, archive_url
FROM books
WHERE ebook_access IN ('free to read', 'borrowable', 'for print-disabled readers') OR google_ebook = 'yes'
ORDER BY title COLLATE NOCASE;
""",
    "Listed-Digital-Editions.sql": """-- Listed-Digital-Editions.sql -- formats explicitly listed by a publisher or library; not an accessibility guarantee.

SELECT title, author, listed_formats, formats_url, formats_checked, standing
FROM books
WHERE coalesce(listed_formats, '') <> ''
ORDER BY standing;
""",
    "Translated-Books.sql": """-- Translated-Books.sql -- the books first written in another language, with who translated them.

SELECT title, author, translation, genre
FROM books
WHERE coalesce(translation, '') <> ''
ORDER BY title COLLATE NOCASE;
""",
    "Want-to-Read.dbdo": """; Want-to-Read.dbdo -- the books whose status is want to read, by title.

table = books
where = status = 'want to read'
order = title
""",
}



# INCLUSION CRITERIA AND THE RANKING ALGORITHM (16 December 2026, Jamal: "create and implement an explicit ranking
# algorithm ... each source best-books list, which you thought was serious enough in terms of journalism or best-seller
# counts, is counted as a single source ... each source carries the same weight ... higher ranked books do count for
# more ... Prepare inclusion criteria and then adhere to them"). sCriteria is the explanation readers get, word for word,
# in the round-up report and on the public page; scoreBooks does what it says. Change one, change the other.
sCriteria = """### Which sources count

A source is one publication's year-end selection of the best books, however many lists it splits it into. A source counts only if it meets all five of these criteria:

1. **Serious.** It is a news or book-trade publication whose editors or critics review books as their work, or a documented year-end sales tally from an established measurer of book sales.
2. **Year-end.** It is the publication's own selection of the best books of %(year)s, published at the end of that year.
3. **Its own judgment.** Its staff or critics chose the books, or its count of sales did. Reader votes, paid placements, publishers' promotions, award shortlists and starred reviews do not count. An article framed for holiday reading or gifts qualifies only if it explicitly presents the publication's own independent year-end editorial selections.
4. **Open to check.** Its lists are public on the web, at addresses given below, so anyone can check them.
5. **Complete.** Every eligible book in each list used here is recorded, with its rank when the list numbers its books. Explicitly ineligible selections are identified and excluded. A publication with other lists not yet recorded is identified as partial coverage.

A source that qualifies counts exactly as much as any other. A book chosen by two lists of the same publication still has one source. The number of lists is not the number of independent sources, and a book can appear in more than one list.

### How books are ranked

Each qualifying source gives a book up to 100 points:

- **50 points for being chosen.** Every book a source chose gets these, whatever its place.
- **Up to 50 more by its place.** A book's place in the source's whole selection decides these: the top place gets all 50, the bottom place none, and the places between get a share in proportion.

A book's place is calculated from the source's own order; combined places are this guide's convention, not rankings issued by the publication. A numbered list gives its order directly. When a source has two numbered lists side by side, such as one for fiction and one for nonfiction, the two number 1 books share the first two places, the two number 2 books the next two, and so on, combining only the lists that have a book at that rank. Books a source lists without numbers share the places their list covers equally, so each gets the middle of those places. A source's headline list, such as its top ten, comes before the rest of its selection. A work repeated in a lower tier keeps its higher place and does not occupy another slot. An unranked final tier uses all remaining places in the publication’s declared selection, including places for works not imported or excluded for eligibility. Only eligible recorded books receive points. A one-book selection gives that book 100 points.

A book's points are the sum over the sources that chose it, so a book chosen by two sources can reach 200. The sum is rounded to one decimal place. Books are ordered by those points, then by how many sources chose them, then by title and author. Equal points and source counts indicate a tie in evidence; alphabetical order breaks the tie for display only. The place shown with each book is its place among all the recorded books. A top-ten cutoff may split a tie.

### What "best of %(year)s" means here

A book is eligible when a qualifying source selected it in its %(year)s year-end list and a text-bearing English-language edition exists, including a translation. Books for young readers and graphic works can qualify, but explicitly wordless books do not. This is not a list limited to first publications in %(year)s. The source lists concern English-language editions; edition dates and language have not yet been checked title by title. A book known to have appeared in English before %(year)s says so under **Earlier English edition**. Poetry and other genres can qualify."""


def bookKey(d):
    return (d["title"].strip().casefold(), d["author"].strip().casefold())


def listKey(d):
    return (d["publication"], d.get("list", d.get("name")), d["year"])


def validateSelection(lSources, lLists, lPicks, lBooks=None):
    """Stop on inconsistent source, list or book data before fetching facts or writing products."""
    dSources, dLists, dMembers = {}, {}, {}
    for d in lSources:
        sPub = d["publication"]
        if not sPub or sPub in dSources: raise ValueError("duplicate or blank source: " + sPub)
        if int(d["size"]) < 1: raise ValueError("invalid selection size: " + sPub)
        if d["kind"] not in ("editorial", "sales"): raise ValueError("invalid source kind: " + sPub)
        if not all(d.get(k) for k in ("basis", "size_basis", "checked", "url")):
            raise ValueError("missing source evidence: " + sPub)
        dSources[sPub] = d
    for d in lLists:
        k = listKey(d)
        if k in dLists or k[0] not in dSources: raise ValueError("duplicate list or unknown source: %s" % (k,))
        if int(d["selections"]) < 1 or int(d["tier"]) < 1 or not d["url"]:
            raise ValueError("invalid list: %s" % (k,))
        iExcluded = int(d.get("excluded") or 0)
        if iExcluded < 0 or bool(iExcluded) != bool(d.get("exclusion_reason", "").strip()):
            raise ValueError("list exclusions require a count and reason: %s" % (k,))
        dLists[k], dMembers[k] = d, {}
    dWorks = {s: set() for s in dSources}
    for d in lPicks:
        k, b = listKey(d), bookKey(d)
        if k not in dLists: raise ValueError("unknown list: %s" % (k,))
        if not all(b) or b in dMembers[k]: raise ValueError("duplicate or blank pick: %s %s" % (k, b))
        dMembers[k][b] = d["rank"]
        dWorks[k[0]].add(b)
    for k, d in dLists.items():
        ranks = list(dMembers[k].values())
        if len(ranks) != int(d["selections"]):
            raise ValueError("incomplete list: %s: expected %s, got %d" % (k, d["selections"], len(ranks)))
        if any(ranks) and int(d.get("excluded") or 0):
            raise ValueError("ranked list with exclusions needs explicit original-position policy: %s" % (k,))
        if any(ranks) and (not all(ranks) or sorted(map(int, ranks)) != list(range(1, len(ranks) + 1))):
            raise ValueError("ranks must be all blank or consecutive from 1: %s" % (k,))
    for sPub, works in dWorks.items():
        lsMine = [d for d in lLists if d["publication"] == sPub]
        iExcluded = sum(int(d.get("excluded") or 0) for d in lsMine)
        if iExcluded and any(int(d.get("excluded") or 0) and int(d["tier"]) != max(int(x["tier"]) for x in lsMine) for d in lsMine):
            raise ValueError("exclusions outside final unranked tier need explicit positions: " + sPub)
        if not works or len(works) + iExcluded > int(dSources[sPub]["size"]):
            raise ValueError("observed selection empty or exceeds declared size: " + sPub)
    if lBooks is not None:
        lKeys = [bookKey(d) for d in lBooks]
        if len(lKeys) != len(set(lKeys)) or any(not all(b) for b in lKeys):
            raise ValueError("duplicate or blank book key")
        observed = set().union(*dWorks.values())
        if observed != set(lKeys): raise ValueError("books and picks do not match: %s" % (observed.symmetric_difference(lKeys),))
        for d in lBooks:
            lsFormat = [d.get(k, "").strip() for k in ("listed_formats", "formats_url", "formats_checked")]
            if any(lsFormat):
                if not all(lsFormat) or not lsFormat[1].startswith("https://") or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", lsFormat[2]):
                    raise ValueError("incomplete format evidence: %s" % (bookKey(d),))
                time.strptime(lsFormat[2], "%Y-%m-%d")
    return dMembers


def scoreBooks(lSources, lLists, lPicks):
    """One contribution per work/source; only distinct works occupy ranking slots.
    Overlap with a higher tier never uses another slot. Parallel ranked lists
    interleave only while they have a book at that rank. Unranked final tiers
    use the declared full selection size, including unimported works.
    """
    dMembers = validateSelection(lSources, lLists, lPicks)
    dBest = {}
    for dSource in lSources:
        sSource, iSize = dSource["publication"], int(dSource["size"])
        lMine = [d for d in lLists if d["publication"] == sSource]
        lsTiers = sorted(set(int(d["tier"]) for d in lMine))
        iOffset, setSeen = 0, set()
        def award(b, place):
            if not 1 <= place <= iSize: raise ValueError("place outside declared selection: " + sSource)
            points = 50.0 + (50.0 * (iSize - place) / (iSize - 1) if iSize > 1 else 50.0)
            dBest.setdefault(b, {})[sSource] = (sSource, points, place, iSize)
            setSeen.add(b)
        for iTier, iLevel in enumerate(lsTiers):
            lTier = [dMembers[listKey(d)] for d in lMine if int(d["tier"]) == iLevel]
            lRanked = [m for m in lTier if any(m.values())]
            lUnranked = [m for m in lTier if not any(m.values())]
            if lRanked and lUnranked:
                raise ValueError("separate ranked and unranked lists into explicit tiers: " + sSource)
            if lRanked:
                allRanked = [b for m in lRanked for b in m]
                if len(allRanked) != len(set(allRanked)) or set(allRanked) & setSeen:
                    raise ValueError("overlapping ranked lists need a documented tier policy: " + sSource)
                for rank in range(1, max(map(len, lRanked)) + 1):
                    group = [b for m in lRanked for b, r in m.items() if int(r) == rank]
                    place = iOffset + (len(group) + 1) / 2.0
                    for b in group: award(b, place)
                    iOffset += len(group)
            else:
                fresh = set().union(*(set(m) for m in lUnranked)) - setSeen
                slots = len(fresh)
                if iTier == len(lsTiers) - 1: slots = iSize - iOffset
                if slots < len(fresh): raise ValueError("distinct tier exceeds declared size: " + sSource)
                for b in fresh: award(b, iOffset + (slots + 1) / 2.0)
                iOffset += slots
    dOut = {}
    for b, by in dBest.items():
        detail = sorted(by.values(), key=lambda t: (-t[1], t[0]))
        dOut[b] = {"points": round(sum(t[1] for t in detail), 1), "sources": len(detail), "detail": detail}
    return dOut


def sourceMarkdown(lSources, lLists, lPicks):
    """State precise coverage and separate declared population from observed works. CLAUDE2 (16 December 2026): each
    source's own lists now sit right under its paragraph, sources in alphabetical order, coverage in plain words and
    dates written out, so a reader moving by paragraph meets a source, its coverage and its lists together."""
    def dateText(s):
        return time.strftime("%d %B %Y", time.strptime(s, "%Y-%m-%d")).lstrip("0")
    lines = ["This is a growing directory, not a survey of every 2026 list. Each list linked below is recorded in full for eligible works. "
             "The coverage statement for each publication counts unique works, not repeated appearances on its lists. Points use each publication's full selection, "
             "so the results may change as more lists are added.", ""]
    for d in sorted(lSources, key=lambda d: re.sub(r"^the\s+", "", d["publication"], flags=re.I).casefold()):
        pub = d["publication"]
        n = len({bookKey(p) for p in lPicks if p["publication"] == pub})
        lMine = sorted([l for l in lLists if l["publication"] == pub], key=lambda l: (int(l["tier"]), l["name"].casefold()))
        iExcluded = sum(int(l.get("excluded") or 0) for l in lMine)
        coverage = "Recorded here: %s of its %s." % (kbCore.plural(n, "book").replace(" books", "").replace(" book", ""), kbCore.plural(int(d["size"]), "book"))
        if iExcluded: coverage = coverage[:-1] + ", with %s left out as not eligible." % kbCore.plural(iExcluded, "book")
        lines.extend(["#### %s {#%s}" % (pub, anchorOf("source", pub)), "",
                      "%s %s %s Checked %s." % (d["basis"], d["size_basis"], coverage, dateText(d["checked"])), ""])
        if d["url"] not in {l["url"] for l in lMine}:
            lines.append("- [%s: how the selection was made](%s)" % (pub, d["url"]))
        for l in lMine:
            count = kbCore.plural(int(l["selections"]), "book")
            if int(l.get("excluded") or 0): count += "; " + kbCore.plural(int(l["excluded"]), "book") + " left out: " + l["exclusion_reason"].rstrip(".")
            lines.append("- [%s, %s](%s) (%s)" % (pub, l["name"], l["url"], count))
        lines.append("")
    # SOURCES CONSIDERED (19 December 2026, Jamal: "Did you consider ... Amazon ... the Royal Society ... NPR ... the NY
    # Times, LA Times, Chicago Sun, Washington Post, The Guardian, and London Times, and Boston Globe?"). Each
    # publication weighed by the same five criteria and not counted, or not yet recorded, is named with the reason, so
    # a reader who follows one of them can see it was not overlooked.
    if os.path.isfile(os.path.join(sData, "considered.tsv")):
        lConsidered = sorted(readTsv("considered.tsv"), key=lambda d: re.sub(r"^the\s+", "", d["publication"], flags=re.I).casefold())
        if lConsidered:
            lines += ["#### Also considered {#source-considered}", "",
                      "These publications were weighed by the same criteria. Their books do not count here, for the reason given.", ""]
            lines += ["- **%s:** %s" % (d["publication"], d["reason"]) for d in lConsidered] + [""]
    return "\n".join(lines).rstrip("\n")

def titleKey(sTitle):
    """A title as it is filed: case ignored, a leading A, An or The set aside."""
    return re.sub(r"^(a|an|the)\s+", "", (sTitle or "").strip(), flags=re.I).lower()


# NAMES FILED AS THEIR OWNERS FILE THEM (20 December 2026, ChatGPT's audit): a family name that comes first, or has two
# words, cannot be found by taking the last word. Each is filed here as its owner's own publishers and agents give it.
dFiledNames = {"Kim Hyo-eun": ("Kim", "Hyo-eun"), "Yáng Shuāng-zǐ": ("Yáng", "Shuāng-zǐ"), "Xiong Liang": ("Xiong", "Liang"),
               "Layli Long Soldier": ("Long Soldier", "Layli"), "Doireann Ní Ghríofa": ("Ní Ghríofa", "Doireann")}


def surnameKey(sName):
    """A person's name as it is filed, surname first: "Ahamed Liaquat" for "Liaquat Ahamed"; a lone name as it is."""
    if (sName or "").strip() in dFiledNames: return " ".join(dFiledNames[sName.strip()]).lower()
    lsWords = [s for s in re.sub(r"^[\u2019']", "", (sName or "").strip()).split() if s]
    while len(lsWords) > 1 and re.match(r"^(jr|sr|ii|iii|iv)\.?$", lsWords[-1], re.I): lsWords.pop()
    if len(lsWords) < 2: return " ".join(lsWords).lower()
    return (lsWords[-1] + " " + " ".join(lsWords[:-1])).lower()


def filedName(sName):
    """"Lee, Chang-rae" for "Chang-rae Lee", as an index shows it; a lone name as it is."""
    if sName.strip() in dFiledNames: return "%s, %s" % dFiledNames[sName.strip()]
    lsWords = sName.split()
    if len(lsWords) < 2: return sName
    lsTail = []
    while len(lsWords) > 2 and re.match(r"^(jr|sr|ii|iii|iv)\.?$", lsWords[-1], re.I): lsTail.insert(0, lsWords.pop())
    return lsWords[-1] + ", " + " ".join(lsWords[:-1] + lsTail)


def anchorOf(sPrefix, sText):
    """The same id the kit's report helper anchor makes: "book" and "The Wager" give "book-the-wager"."""
    sWords = re.sub(r"[^\w]+|_", "-", (sText or "").lower()).strip("-")
    return sPrefix + "-" + sWords if sWords else sPrefix


def placeText(nPlace):
    return ("%d" % nPlace) if nPlace == int(nPlace) else ("%.1f" % nPlace)


def coverageText(oDb):
    """One concise, computed coverage statement for the public page and report."""
    iSources = oDb.execute("SELECT count(DISTINCT publication) FROM lists WHERE year = ?", (iYear,)).fetchone()[0]
    iLists = oDb.execute("SELECT count(*) FROM lists WHERE year = ?", (iYear,)).fetchone()[0]
    iBooks = oDb.execute("SELECT count(*) FROM books WHERE year = ?", (iYear,)).fetchone()[0]
    iFormats = oDb.execute("SELECT count(*) FROM books WHERE year = ? AND coalesce(listed_formats, '') <> ''", (iYear,)).fetchone()[0]
    return ("Coverage: %s from %s across %s."
            % (kbCore.plural(iBooks, "book"), kbCore.plural(iSources, "publication"), kbCore.plural(iLists, "list")))


def writePage(oKb, oDb, sPath, sSourcesMd):
    """THE PUBLIC PAGE (16 December 2026, Jamal: "I want both BestBooks2026.db ... and BestBooks2026 as a GH page"),
    written from the database just built, so the two always agree. Same order and wording as the round-up report,
    plus an index of every writer, co-authors included, which a report of one table cannot make."""
    lRows = [dict(zip([c[0] for c in oCur.description], r)) for oCur in [oDb.execute(
        "SELECT prime, title, subtitle, author, category, genre, publisher, topic, summary, summary_url, interviews, translation, contributors, first_published, points, sources, standing, url, listed_formats, formats_url, formats_checked "
        "FROM books WHERE year = ? ORDER BY standing", (iYear,))] for r in oCur.fetchall()]
    dChosen, dWriters = {}, {}
    for sPrime, sPub, sList, sNotes in oDb.execute(
            "SELECT m.prime1, l.publication, l.name, m.notes FROM maps m JOIN lists l ON l.prime = m.prime2 "
            "WHERE m.kind = 'on_list' AND m.tbl1 = 'books' ORDER BY l.publication, l.name"):
        dChosen.setdefault(sPrime, []).append("%s, %s%s" % (sPub, sList, (", " + sNotes) if sNotes else ""))
    for sPrime, sWriter in oDb.execute("SELECT m.prime1, w.name FROM maps m JOIN writers w ON w.prime = m.prime2 WHERE m.kind = 'written_by' AND m.tbl1 = 'books'"):
        dWriters.setdefault(sPrime, []).append(sWriter)
    lsGenres = sorted(set(d["genre"] for d in lRows), key=str.lower)
    iBooks = len(lRows)
    setQuoted = set()   # lines that quote Wikipedia, left out of the noise check below
    # A MYPAGES PAGE (16 December 2026): front matter as every MyPages page has it, the subtitle beginning "A Directory
    # of <count>" as MyPages' build requires, and no level-one heading, since the banner gives the title. Its version is
    # sPageVersion, raised by hand when the page's form changes; the data's changes show in its counts.
    lsOut = ["---", 'title: "The Best Books of %d"' % iYear,
             'subtitle: "A Directory of %d Books Chosen by Year-End Lists of %d, Ranked by an Open Method"' % (iBooks, iYear),
             'description: "The books chosen by qualifying year-end best-books lists of %d, ranked by points under written criteria, grouped by kind of book, with indexes by title and by writer."' % iYear,
             'author: "Jamal Mazrui"', 'date: "December %d"' % iYear, 'version: "%s"' % sPageVersion, "lang: en-US",
             'license: "CC BY-SA 4.0"', 'license_url: "https://creativecommons.org/licenses/by-sa/4.0/"',
             "keywords:", "  - best books of %d" % iYear, "  - book recommendations", "  - year-end book lists", "  - accessible reading guide", "---", "",
             "## Introduction {#introduction}", "",
             "The Best Books of %d is an accessible guide to the books chosen by year-end best-books lists of %d, ranked by an open method. "
             "It is prepared by Jamal Mazrui for use with DbDo, a database program made for people who use a screen reader." % (iYear, iYear), "",
             "The guide is intended to help you discover books and decide what to read next. Its rankings summarize the included sources, not every book's literary merit or popularity. Coverage is incomplete across all possible publications; the source notes give the coverage of each included publication.", "",
             coverageText(oDb), "",
             "This directory was published in December %d. Books are grouped by kind, the kinds in alphabetical order, and ranked within each kind, highest first. "
             "Each book's heading is its title and any subtitle, and it links to the book's editions on Amazon. The paragraph under it says what the book is about: "
             "two sentences written for this guide when it has them, else the opening of its English Wikipedia article, shared under CC BY-SA 4.0. "
             "Its details follow in alphabetical order; **Interviews** links to talks with the author about the book, each marked audio, video or text. Illustrated books and comics may rely on pictures. "
             "Appendixes list every book by title and every writer by surname; titles ignore a leading \"A\", \"An\" or \"The\", and all sorting ignores case." % iYear, "",
             "BestBooks%d.db is the companion database for DbDo, distributed through the [BestBooks2026 in the DbDo Library](https://JamalMazrui.github.io/DbDoLibrary/#db-bestbooks2026), "
             "for searching, sorting and keeping a reading list." % iYear, "",
             "Which books the lists chose, and their ranks, are facts about the lists, linked below. This guide's own text and arrangement are available under "
             "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).", "",
             "## Table of Contents {#contents}", "",
             "- [Introduction](#introduction)", "- [How Books Were Chosen and Ranked](#method)", "- [The sources](#sources)", "- [The Top Ten in Fiction](#top-fiction)", "- [The Top Ten in Nonfiction](#top-nonfiction)"]
    dCount = dict((s, sum(1 for d in lRows if d["genre"] == s)) for s in lsGenres)
    for s in lsGenres: lsOut.append("- [%s (%d)](#%s)" % (s, dCount[s], anchorOf("kind", s)))
    lsOut += ["- [Appendix A: Books by Title](#appendix-a)", "- [Appendix B: Writers by Surname](#appendix-b)", "",
              "## How Books Were Chosen and Ranked {#method}", "", sCriteria % {"year": iYear}, "",
              "### The sources {#sources}", "", sSourcesMd, "",
              ]
    # NO MORE-THAN-ONE-SOURCE LIST (19 December 2026, Jamal: "drop the list of books that appeared in at least two
    # sources, which seemed repetitive"). The books at the top were all chosen by more than one source, so it mostly
    # repeated them; the source count stays in each book's Points line, and On-Both-Publications finds them in the database.
    # A TOP TEN EACH IN FICTION AND NONFICTION (19 December 2026, Jamal: "Rather than the 20 top books, how about the top
    # 10 fiction and the top 10 nonfiction?"). Numbered within the category; a book's overall rank stays in its Points
    # line. Poetry, a category of its own, has its own section below.
    for sCategory, sAnchor in (("Fiction", "top-fiction"), ("Nonfiction", "top-nonfiction")):
        lsOut += ["## The Top Ten in %s {#%s}" % (sCategory, sAnchor), ""]
        for iPlace, d in enumerate([d for d in lRows if d["category"] == sCategory][:10], 1):
            lsOut.append("%d. [%s](#%s), by %s" % (iPlace, d["title"], anchorOf("book", d["title"]), d["author"]))
        lsOut.append("")
    for sGenre in lsGenres:
        lsOut += ["## %s (%d) {#%s}" % (sGenre, dCount[sGenre], anchorOf("kind", sGenre)), ""]
        for d in [d for d in lRows if d["genre"] == sGenre]:
            # THE SUBTITLE IN THE HEADING AND THE SUMMARY FIRST (19 December 2026, Jamal: "The subtitle of a book should be
            # part of the same h3 heading separated by a colon and space from the title ... the topic or publisher summary
            # should come in the first paragraph after the h3 heading, without a field name"). The heading's id still comes
            # from the title alone, so links into the page keep working.
            # THE HEADING IS THE LINK, AND ONLY WHAT A READER NEEDS FOLLOWS (19 December 2026, Jamal: "Evidence for
            # decisions in preparing of the data and page are not to be shown to the user ... The h3 for each book is
            # supposed to be a link ... so the title: subtitle serve double duty. This is how such directories have worked
            # with Homer"). As in TechTraining and the other MyPages directories: a linked heading, the description with no
            # label, then the fields in alphabetical order. The format evidence and the date it was checked stay in the
            # database; the page says once, up front, when it was published.
            sHeading = d["title"] + ((": " + d["subtitle"]) if d["subtitle"] else "")
            lsOut += ["### [%s](%s) {#%s}" % (sHeading, d["url"].replace("i=digital-text&", ""), anchorOf("book", d["title"])), ""]
            sAbout = (d["summary"] or d["topic"] or "").strip()
            if sAbout:
                if not sAbout.endswith((".", "!", "?", '"', "\u201d")): sAbout += "."
                if d["summary_url"]:
                    sAbout += " ([Wikipedia](%s))" % d["summary_url"]
                    setQuoted.add(len(lsOut))
                lsOut += [sAbout, ""]
            # LESS TO HEAR (19 December 2026, Jamal: "Drop the chosen-by field and value. Drop the point count mentions
            # except for once within each book entry ... drop the field about available formats"; a blind reader can
            # nearly always find a book as e-text or audio through Bookshare, NLS or Audible now). Which lists chose a
            # book stays in the database and its notes; points appear once, here.
            lFields = [("Author", d["author"]),
                       ("Points", "%.1f (rank %d of %d, %s)" % (d["points"], d["standing"], iBooks, kbCore.plural(d["sources"], "source"))),
                       ("Earlier English edition", d["first_published"]), ("Publisher", d["publisher"]), ("Translation", d["translation"]),
                       ("Contributors", d["contributors"]), ("Interviews", d["interviews"])]
            # ONE LINE A FIELD, NO BLANK LINE BETWEEN (19 December 2026, Jamal: "JAWS is reading a blank line between each
            # field: value line, which is unnecessary"). The fields are one paragraph, each line ended by a backslash, the
            # hard line break that Pandoc and GitHub both read, so each field is still a line of its own.
            lsLines = ["**%s:** %s" % (sLabel, sValue) for sLabel, sValue in sorted(lFields, key=lambda t: t[0].lower()) if sValue]
            lsOut += [s + "\\" for s in lsLines[:-1]] + lsLines[-1:] + [""]
    lsOut += ["## Appendix A: Books by Title {#appendix-a}", ""]
    for d in sorted(lRows, key=lambda d: titleKey(d["title"])):
        lsOut.append("- [%s](#%s), by %s" % (d["title"], anchorOf("book", d["title"]), d["author"]))
    lsOut += ["", "## Appendix B: Writers by Surname {#appendix-b}", ""]
    lPeople = []
    for d in lRows:
        for sWriter in dWriters.get(d["prime"], []) or [d["author"]]: lPeople.append((surnameKey(sWriter), sWriter, d))
    for sKey, sWriter, d in sorted(lPeople, key=lambda t: (t[0], titleKey(t[2]["title"]))):
        lsOut.append("- %s: [%s](#%s)" % (filedName(sWriter), d["title"], anchorOf("book", d["title"])))
    lsOut += ["", "[Back to the table of contents](#contents)", ""]
    sText = "\n".join(lsOut).replace("\r\n", "\n").replace("\n", "\r\n")
    # A quoted Wikipedia opening may name anything, an AI included, so the noise check reads the page without them.
    sOwnText = "\n".join(s for i, s in enumerate(lsOut) if i not in setQuoted)
    # NO EDITORIAL NOTES IN THE PUBLIC PAGE (16 December 2026, Jamal: the final products "without the editorial notes en
    # route, which is noise for most readers"): the two AIs' notes to each other live only in the notes folder of their
    # exchange zips. Only declared TSV data and generated prose reach the page. CLAUDE2 (16 December 2026) restored the
    # word check beside ChatGPT4's heading check: a note can leak as a sentence as easily as a heading, and no title,
    # writer or list in the data uses these words. If a real book ever does, name it here as an exception.
    oNoise = (re.search(r"(?im)^#{1,6}\s+(?:editorial notes?|decision log|private working notes)\b", sOwnText)
              or re.search(r"(?i)\b(chatgpt|claude|editorial note|decision log)\b", sOwnText))
    if oNoise: raise ValueError("the page holds an editorial note (%s); it belongs in the notes, not the page" % oNoise.group(0))
    lsIds = re.findall(r"\{#([^}]+)\}", sText)
    if len(lsIds) != len(set(lsIds)): raise ValueError("the page has a heading id twice: %s" % sorted(set(s for s in lsIds if lsIds.count(s) > 1)))
    lsMissing = sorted(set(re.findall(r"\]\(#([^)]+)\)", sText)) - set(lsIds))
    if lsMissing: raise ValueError("the page links to headings it lacks: %s" % ", ".join(lsMissing))
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    io.open(sPath, "wb").write(b"\xef\xbb\xbf" + sText.encode("utf-8"))
    oKb.log("PAGE %s: %s, %d headings, %d internal links, all resolved; %d summaries from Wikipedia, %d from topics" % (sPath, kbCore.plural(iBooks, "book"), len(lsIds), len(re.findall(r"\]\(#", sText)),
            sum(1 for d in lRows if d["summary_url"]), sum(1 for d in lRows if not d["summary_url"])))
    return sPath


def readTsv(sName):
    """The rows of a data file, each a dict by its header."""
    sText = io.open(os.path.join(sData, sName), "rb").read().decode("utf-8-sig")
    lsLines = [s for s in sText.replace("\r\n", "\n").split("\n") if s.strip()]
    if not lsLines: raise ValueError("empty TSV: " + sName)
    lsHeader = lsLines[0].split("\t")
    if len(lsHeader) != len(set(lsHeader)): raise ValueError("duplicate TSV columns: " + sName)
    lRows = []
    for iLine, sLine in enumerate(lsLines[1:], 2):
        lsCells = sLine.split("\t")
        if len(lsCells) != len(lsHeader): raise ValueError("TSV column count: %s line %d" % (sName, iLine))
        lRows.append(dict(zip(lsHeader, lsCells)))
    return lRows


def twoSentences(sText):
    """A Wikipedia opening cut to its first two sentences (19 December 2026, Jamal: "The optimum length of the
    description paragraph, after the book title, is two sentences"). AN INITIAL IS NOT A SENTENCE'S END (20 December
    2026, ChatGPT's audit): One Leg on Earth's summary stopped at "by W." of W. W. Norton; a full stop after a lone
    capital letter, or after Mr, Mrs, Ms, Dr, St or Jr, no longer ends a sentence."""
    lsParts = re.split(r"(?<![\s.][A-Z]\.)(?<!\b(?:Mr|Ms|Dr|St|Jr)\.)(?<!\bMrs\.)(?<=[.!?])\s+(?=[A-Z\u201c\"])", " " + (sText or "").strip())
    lsParts[0] = lsParts[0].lstrip()
    return " ".join(lsParts[:2]).strip()


def writtenSummaries():
    """WRITTEN SUMMARIES COME FIRST (19 December 2026, Jamal: "Make sure that the book summary is a meaningful description
    of the content of the book ... Be careful, however, about descriptions that include spoilers ... The optimum length
    ... is two sentences"). summaries.tsv holds this guide's own two-sentence descriptions, written from the publishers'
    descriptions and reviews without giving away endings, and shared under the guide's license; a publisher's own words
    are its copyright, so they stay out. {(title, author) folded: summary}; empty when the file is absent."""
    if not os.path.isfile(os.path.join(sData, "summaries.tsv")): return {}
    return dict(((d["title"].strip().casefold(), d["author"].strip().casefold()), d["summary"].strip()) for d in readTsv("summaries.tsv") if d["summary"].strip())


def curatedInterviews():
    """interviews.tsv: interviews with a book's author about it, found by hand and checked at their own pages. {(title,
    author) folded: [{"kind", "outlet", "url"}]}; empty when the file is absent."""
    if not os.path.isfile(os.path.join(sData, "interviews.tsv")): return {}
    dOut = {}
    for d in readTsv("interviews.tsv"):
        if d["url"].strip(): dOut.setdefault((d["title"].strip().casefold(), d["author"].strip().casefold()), []).append(d)
    return dOut


lsInterviewKinds = ["audio", "video", "text"]


def interviewLinks(lCurated, lFound):
    """At most one interview of each kind, audio then video then text; one found by hand comes before one a catalog
    matched. As Markdown links whose words name the outlet and the kind: "[NPR (audio)](url); [Monocle (text)](url)"."""
    dByKind = {}
    for d in list(lCurated) + list(lFound):
        if d["kind"] in lsInterviewKinds and d["kind"] not in dByKind: dByKind[d["kind"]] = d
    return "; ".join("[%s (%s)](%s)" % (dByKind[k]["outlet"].replace("[", "(").replace("]", ")"), k, dByKind[k]["url"]) for k in lsInterviewKinds if k in dByKind)


def searchUrl(sBase, sTitle, sAuthor):
    return sBase + urllib.parse.quote_plus(sTitle + " " + sAuthor)


def insert(oDb, sTable, dValues):
    return oDb.execute('INSERT INTO "%s" (%s) VALUES (%s) RETURNING prime' % (sTable, ", ".join('"%s"' % k for k in dValues), ", ".join("?" for k in dValues)),
                       [v if v != "" else None for v in dValues.values()]).fetchone()[0]


def build(oKb, bOffline=False):
    lLists, lBooks, lPicks, lSources = readTsv("lists.tsv"), readTsv("books.tsv"), readTsv("picks.tsv"), readTsv("sources.tsv")
    dWritten = writtenSummaries()
    dCuratedInterviews = curatedInterviews()
    # ONLY QUALIFYING SOURCES COUNT: a list whose publication sources.tsv does not name stops the build.
    setQualified = set(d["publication"] for d in lSources)
    for dList in lLists:
        if dList["publication"] not in setQualified:
            raise ValueError("the list %s, %s is from a publication sources.tsv does not name as qualifying" % (dList["publication"], dList["name"]))
    lLists = [d for d in lLists if d["year"] == str(iYear)]
    lPicks = [d for d in lPicks if d["year"] == str(iYear)]
    validateSelection(lSources, lLists, lPicks, lBooks)
    dScores = scoreBooks(lSources, lLists, lPicks)
    for dSource in lSources:
        oKb.log("SOURCE %s: %s, selection of %s, checked %s" % (dSource["publication"], dSource["kind"], dSource["size"], dSource["checked"]))
    oKb.log("DATA %d lists, %d books, %d picks from %s" % (len(lLists), len(lBooks), len(lPicks), sData))
    dListKey = dict(((d["publication"], d["name"], d["year"]), d) for d in lLists)
    dBookKey = dict(((d["title"].strip().casefold(), d["author"].strip().casefold()), d) for d in lBooks)
    for dPick in lPicks:
        if (dPick["publication"], dPick["list"], dPick["year"]) not in dListKey:
            raise ValueError("a pick names a list that lists.tsv lacks: %s %s %s" % (dPick["publication"], dPick["list"], dPick["year"]))
        if (dPick["title"].strip().casefold(), dPick["author"].strip().casefold()) not in dBookKey:
            raise ValueError("a pick names a book that books.tsv lacks: %s by %s" % (dPick["title"], dPick["author"]))
    dPicksOf = {}
    for dPick in lPicks: dPicksOf.setdefault((dPick["title"].strip().casefold(), dPick["author"].strip().casefold()), []).append(dPick)

    dFacts, dWriters = gatherFacts(oKb, lBooks, bOffline)
    # ONE INTERVIEW, ONE BOOK (20 December 2026, ChatGPT's audit): In a Common Hour and When I Am Sixty-Four shared one
    # podcast link, whose episode was about neither. A link the catalog matched to two or more books is dropped from all.
    dUses = {}
    for dMore in dFacts.values():
        for d in dMore.get("interviews", []): dUses[d["url"]] = dUses.get(d["url"], 0) + 1
    for dMore in dFacts.values():
        lKept = [d for d in dMore.get("interviews", []) if dUses[d["url"]] == 1]
        if len(lKept) < len(dMore.get("interviews", [])): oKb.log("INTERVIEWS dropped a link shared by several books: %s" % "; ".join(d["url"] for d in dMore["interviews"] if d not in lKept))
        if "interviews" in dMore: dMore["interviews"] = lKept
    writeWorksheet(oKb, lBooks, dFacts, dWritten)

    oDb = oKb.newDatabase()
    for sTable, (lsFields, lsLook, lsPrime) in dSpecs.items():
        oKb.table(oDb, sTable, dIds[sTable], lsFields, lsLook, lsPrime, dTypes, [s for s in ("category", "genre", "status", "publication") if s in lsFields])

    dListPrime = {}
    for dList in lLists:
        sKey = (dList["publication"], dList["name"], dList["year"])
        iCount = sum(1 for d in lPicks if (d["publication"], d["list"], d["year"]) == sKey)
        lsBooks = sorted(("%s, by %s" % (d["title"], d["author"]), d["rank"]) for d in lPicks if (d["publication"], d["list"], d["year"]) == sKey)
        bRanked = any(r for t, r in lsBooks)
        if bRanked: lsBooks.sort(key=lambda t: int(t[1] or 999))
        sNotes = "%s's %s list of the best books of %s has %s recorded here%s." % (dList["publication"], dList["name"], dList["year"],
                                                                     kbCore.plural(iCount, "book"), ", numbered from best" if bRanked else ", in no ranked order")
        if int(dList.get("excluded") or 0): sNotes += " The published list also contains %s excluded for eligibility: %s" % (kbCore.plural(int(dList["excluded"]), "book"), dList["exclusion_reason"])
        sNotes += "\n\n" + "\n".join(("%s. %s" % (r, t)) if r else ("- " + t) for t, r in lsBooks)
        dListPrime[sKey] = insert(oDb, "lists", {"publication": dList["publication"], "name": dList["name"], "year": int(dList["year"]),
                                                 "selections": iCount, "tier": int(dList.get("tier") or 2), "notes": sNotes, "tags": dList["publication"], "url": dList["url"]})

    for dBook in lBooks:
        lsMine = dPicksOf.get((dBook["title"].strip().casefold(), dBook["author"].strip().casefold()), [])
        if not lsMine:
            oKb.log("BOOK %s by %s is on no list; left out" % (dBook["title"], dBook["author"]))
            continue
        lsGenres = [d["list"] for d in lsMine if d["publication"] == "Publishers Weekly" and d["list"] not in ("Top 10",)]
        sGenre = lsGenres[0] if lsGenres else dBook["category"]
        sYear = max(d["year"] for d in lsMine)
        lsOn = []
        for d in lsMine:
            lsOn.append("- %s, %s%s" % (d["publication"], d["list"], (", number %s" % d["rank"]) if d["rank"] else ""))
        sNotes = "%s%s, by %s, is %s book%s.%s%s%s\n\n## Chosen by\n\n%s" % (
            dBook["title"], (": " + dBook["subtitle"]) if dBook["subtitle"] else "", dBook["author"],
            "a " + dBook["category"].lower() if dBook["category"] else "a", (", published by " + dBook["publisher"]) if dBook["publisher"] else "",
            (" " + dBook["topic"].rstrip(".") + ".") if dBook["topic"] else "", (" Translated " + dBook["translation"] + ".") if dBook["translation"] else "",
            (" It is on %s." % kbCore.plural(len(lsMine), "list")) if len(lsMine) > 1 else "", "\n".join(lsOn))
        if dBook.get("contributors"): sNotes += "\n\n## Contributors\n\n" + dBook["contributors"]
        if dBook.get("listed_formats"):
            sNotes += "\n\n## Listed formats\n\n%s; [format evidence](%s), checked %s. A listing is not a test of accessibility." % (
                dBook["listed_formats"], dBook["formats_url"], dBook["formats_checked"])
        dMore = dFacts.get((dBook["title"], dBook["author"]), {})
        dScore = dScores[(dBook["title"].strip().casefold(), dBook["author"].strip().casefold())]
        sNotes += "\n\n## Points\n\n%.1f points from %s:\n\n%s" % (dScore["points"], kbCore.plural(dScore["sources"], "source"), "\n".join(
            "- %s: %.1f, at place %s of %d" % (t[0], t[1], placeText(t[2]), t[3]) for t in dScore["detail"]))
        sAccess = dEbookAccess.get(dMore.get("ebook_access", ""), "")
        lsWhere = []
        if dMore.get("archive_url") and dMore.get("ebook_access") in ("public", "borrowable", "printdisabled"):
            lsWhere.append("The Internet Archive has it, " + sAccess + ".")
        if dMore.get("google_ebook") == "yes": lsWhere.append("Google sells it as an e-book.")
        if lsWhere: sNotes += "\n\n## Digital editions\n\n" + " ".join(lsWhere)
        sWritten = dWritten.get((dBook["title"].strip().casefold(), dBook["author"].strip().casefold()), "")
        lsTags = [dBook["category"], sGenre] + sorted(set(d["publication"] for d in lsMine)) + dMore.get("subjects", [])[:5]
        dValues = {
            "title": dBook["title"], "subtitle": dBook["subtitle"], "author": dBook["author"], "category": dBook["category"], "genre": sGenre,
            "topic": dBook["topic"], "summary": sWritten or twoSentences(dMore.get("wiki_summary", "")) or dBook["topic"],
            "summary_url": "" if sWritten else dMore.get("wiki_url", ""),
            "interviews": interviewLinks(dCuratedInterviews.get((dBook["title"].strip().casefold(), dBook["author"].strip().casefold()), []), dMore.get("interviews", [])), "publisher": dBook["publisher"], "translation": dBook["translation"], "contributors": dBook.get("contributors", ""), "year": int(sYear),
            "first_published": dBook.get("first_published", ""), "points": dScore["points"], "sources": dScore["sources"],
            "listed_formats": dBook.get("listed_formats", ""), "formats_url": dBook.get("formats_url", ""), "formats_checked": dBook.get("formats_checked", ""),
            "published": dMore.get("published", ""), "pages": dMore.get("pages") or None, "isbn": dMore.get("isbn", ""),
            "ebook_access": sAccess, "google_ebook": dMore.get("google_ebook", ""), "archive_url": dMore.get("archive_url", ""),
            "audio_search": searchUrl("https://www.audible.com/search?keywords=", dBook["title"], dBook["author"]),
            "open_library": dMore.get("open_library", ""), "google_books": dMore.get("google_books", ""),
            "notes": sNotes, "tags": "\n".join(dict.fromkeys(s for s in lsTags if s)),
            "url": searchUrl("https://www.amazon.com/s?i=digital-text&k=", dBook["title"], dBook["author"])}
        dValues.update(bookFacts.searchLinks(dBook["title"], dBook["author"]))
        sPrime = insert(oDb, "books", dValues)
        for sWriter in dMore.get("writers", []) or splitAuthors(dBook["author"]):
            sWriterPrime = writerPrime(oDb, sWriter, dWriters)
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES ('books', ?, 'written_by', 'writers', ?)", (sPrime, sWriterPrime))
        for d in lsMine:
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES ('books', ?, 'on_list', 'lists', ?, ?)",
                        (sPrime, dListPrime[(d["publication"], d["list"], d["year"])], ("number " + d["rank"]) if d["rank"] else None))

    # STANDING: each book's place among all of the year's books, by points, then sources, then title.
    lOrder = sorted(oDb.execute("SELECT prime, points, sources, title, author FROM books").fetchall(), key=lambda r: (-r[1], -r[2], titleKey(r[3]), r[3].casefold(), r[4].casefold(), r[0]))
    for iPlace, r in enumerate(lOrder, 1): oDb.execute("UPDATE books SET standing = ? WHERE prime = ?", (iPlace, r[0]))
    for iPlace, r in enumerate(lOrder[:20], 1): oKb.log("TOP %d %s, %.1f points" % (iPlace, r[3], r[1]))
    oKb.describe(oDb, dDescriptions)
    for sField, lsValues in (("category", sorted(set(d["category"] for d in lBooks if d["category"]))), ("status", lsStatuses),
                             ("ebook_access", ["borrowable", "for print-disabled readers", "free to read", "none"]),
                             ("genre", sorted(set(r[0] for r in oDb.execute("SELECT genre FROM books WHERE genre IS NOT NULL")), key=str.lower))):
        for iOrdinal, sValue in enumerate(lsValues, 1):
            oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal) VALUES ('makeBestBooks2026', 'books', ?, ?, ?)", (sField, sValue, iOrdinal))
    # The status field's pattern, checked when OK is pressed in a record form, on the field's own defs row.
    oDb.execute("UPDATE defs SET pattern = ? WHERE tbl = 'books' AND fld = 'status' AND val IS NULL",
                ("^$|^(" + "|".join(lsStatuses) + ")$",))
    for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeBestBooks2026', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
    oKb.facts(oDb, {
        "license": "CC BY-SA 4.0: original guide text and arrangement; source selections are factual data. Attributed Wikipedia text follows its source license.",
        "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
        "notice": ("BestBooks2026 records works chosen by qualifying year-end sources, ranked under the method in its report. "
                   "A summary is two sentences written for this guide, or else the opening of the book's English Wikipedia article, linked and shared under CC BY-SA 4.0, or else an original topic; edition links are searches or catalog records, not guarantees of accessibility."),
        "metadataStatus": ("Offline build: only cached catalog responses, if present; missing facts are unknown, not evidence of unavailability."
                           if bOffline else "Catalog enrichment attempted; missing facts are unknown, not evidence of unavailability."),
        "source": "; ".join(d["publication"] for d in lSources),
        "sourceUrl": "https://JamalMazrui.github.io/BestBooks2026/",
    })
    oKb.index(oDb, "books", "book_id", ["title", "subtitle", "author", "topic", "genre", "publisher", "summary", "contributors"], "bm25(10.0, 4.0, 6.0, 3.0, 2.0, 1.0, 1.0, 3.0)",
              ["memoir", "translated", "\"science fiction\""], ["title", "author"])
    oDb.commit()
    setEmptySearches = set()
    for sName, sText in sorted(dCompanions.items()):
        if not sName.endswith(".sql"): continue
        iFound = len(oDb.execute("\n".join(s for s in sText.splitlines() if not s.startswith("--"))).fetchall())
        oKb.log("SAVED SEARCH %s: %s" % (sName, kbCore.plural(iFound, "row")))
        # The searches on the lists must find rows; those on gathered facts may not, when the sources did not answer.
        if iFound == 0 and sName in ("Accessible-Editions.sql", "Writers-With-Awards.sql", "Listed-Digital-Editions.sql"): setEmptySearches.add(sName)
        elif iFound == 0: raise ValueError("the saved search %s finds nothing in the new database" % sName)
    # THE ROUND-UP'S METHOD AND SOURCES: the same words as the public page, from sCriteria and lists.tsv.
    sSources = sourceMarkdown(lSources, lLists, lPicks)
    sReport = "Report-Best-Books-of-%d.md" % iYear
    dOutputs = dict(dCompanions)
    if sReport in dOutputs:
        dOutputs[sReport] = dOutputs[sReport].replace("<<CRITERIA>>", sCriteria % {"year": iYear}).replace("<<SOURCES>>", sSources).replace("<<COVERAGE>>", coverageText(oDb))
    for sName, sText in sorted(dOutputs.items()):
        # A SAVED SEARCH ON GATHERED FACTS IS SHIPPED ONLY WHEN IT FINDS SOMETHING (12 December 2026): the template check
        # fails a saved search with no rows, as it should, and on the first real build no book of 2026 had an
        # accessible edition yet. Such a search is written once the facts give it rows, and removed while they do not.
        if sName in setEmptySearches:
            sOld = os.path.join(oKb.sTemplate, sName)
            if os.path.isfile(sOld): os.remove(sOld)
            oKb.log("SAVED SEARCH %s left out: it finds nothing yet" % sName)
            continue
        io.open(os.path.join(oKb.sTemplate, sName), "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    iBooks = oDb.execute("SELECT count(*) FROM books").fetchone()[0]
    iLists = oDb.execute("SELECT count(*) FROM lists").fetchone()[0]
    iMaps = oDb.execute("SELECT count(*) FROM maps WHERE kind = 'on_list'").fetchone()[0]
    oKb.log("COUNTS books %d; lists %d; picks %d" % (iBooks, iLists, iMaps))
    # THE PUBLIC PAGE: into MyPages' pages folder when MyPages sits beside DbDo (C:\MyPages beside C:\DbDo), else
    # beside the database, where the template check passes over a .md that is not a report.
    sPages = os.path.join(os.path.dirname(kbCore.sProject), "MyPages", "pages")
    sPage = os.path.join(sPages, sDbName, sDbName + ".md") if os.path.isdir(sPages) else os.path.join(kbCore.sProject, "notes", sDbName, sDbName + ".md")
    # Stage the page; do not replace the public source if the database build fails.
    sStagedPage = sPage + ".building"
    try:
        writePage(oKb, oDb, sStagedPage, sSources)
        iResult = oKb.finish(oDb, "%s on %s, %s" % (kbCore.plural(iBooks, "book"), kbCore.plural(iLists, "list"), kbCore.plural(iMaps, "pick")))
        if iResult != 0: return iResult
        # finish() may log (rather than raise) a repair or packing failure. Check the elements the guide needs.
        import sqlite3
        with sqlite3.connect(oKb.sTarget) as oChecked:
            if oChecked.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("the finished database failed its integrity check")
            if oChecked.execute("SELECT count(*) FROM view_books_most_recommended").fetchone()[0] != iBooks:
                raise ValueError("the report view does not cover every book")
            oChecked.execute("SELECT contributors, listed_formats, formats_url, formats_checked FROM view_books_most_recommended LIMIT 1")
            # PACKING MAY COME LATER (Claude2): kbCore packs the template's files only when the kit's column types are
            # on this computer; otherwise DbDo's build packs them with describeFields, so no files table yet is not a
            # failure. A files table without the report is.
            if oChecked.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'files'").fetchone():
                if not oChecked.execute("SELECT 1 FROM files WHERE lower(name) = lower(?)", (sReport,)).fetchone():
                    raise ValueError("the database does not carry its report")
            else:
                oKb.log("CHECK no files table yet; DbDo's build packs the report and companions with describeFields")
        os.replace(sStagedPage, sPage)
        oKb.say("Wrote the page %s" % sPage)
        return 0
    finally:
        if os.path.isfile(sStagedPage): os.remove(sStagedPage)


def writeWorksheet(oKb, lBooks, dFacts, dWritten):
    """THE SUMMARIES WORKSHEET (19 December 2026). Each book with no written summary yet is listed in logs, beside the
    build's log, with what the build learned about it: its kind and topic, the publisher's description as Google Books
    or Open Library gives it, and the Wikipedia opening. Jamal uploads the logs folder as usual, and the next
    summaries.tsv is written from it in the guide's own words. The file stays on this computer: the publishers' words are
    theirs, so they are read here, never published."""
    lsOut = ["# BestBooks2026 summaries worksheet", "", "Books with no written summary yet: %d." % 0, ""]
    iCount = 0
    for dBook in sorted(lBooks, key=lambda d: titleKey(d["title"])):
        if (dBook["title"].strip().casefold(), dBook["author"].strip().casefold()) in dWritten: continue
        iCount += 1
        dMore = dFacts.get((dBook["title"], dBook["author"]), {})
        lsOut += ["## %s%s, by %s" % (dBook["title"], (": " + dBook["subtitle"]) if dBook["subtitle"] else "", dBook["author"]), "",
                  "- Kind: %s" % dBook["category"], "- Topic: %s" % (dBook["topic"] or "(none)"), "",
                  "Publisher's description:", "", (dMore.get("summary") or "(none found)").strip(), "",
                  "Wikipedia opening:", "", (dMore.get("wiki_summary") or "(none found)").strip(), ""]
    lsOut[2] = "Books with no written summary yet: %d." % iCount
    sPath = os.path.join(os.path.dirname(oKb.sLogPath) if oKb.sLogPath else os.path.join(kbCore.sProject, "logs"),
                         "DbDo-BestBooks2026-summaries-%s.md" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    try:
        io.open(sPath, "w", encoding="utf-8-sig", newline="\r\n").write("\n".join(lsOut) + "\n")
        oKb.log("WORKSHEET %d books without a written summary: %s" % (iCount, sPath))
        if iCount: oKb.say("Summaries worksheet: %s still need a written summary; the list is %s." % (kbCore.plural(iCount, "book"), sPath))
    except OSError as oError:
        oKb.log("WORKSHEET could not be written: %s" % oError)


def splitAuthors(sAuthor):
    """The writers a list's author line names: "Kai Bird with Susan Goldmark" is two."""
    return [s.strip(" ,") for s in re.split(r"\s*,?\s+(?:with|and)\s+|\s*&\s*", sAuthor or "") if s.strip(" ,")]


def gatherFacts(oKb, lBooks, bOffline):
    """Open Library, Google Books, Wikidata and Wikipedia for every book and writer, through bookFacts' cache:
    ({(title, author): facts}, {writer name: facts}). Nothing here can stop the build."""
    oFetch = bookFacts.Fetcher(sCache, oKb.log, bOffline)
    dFacts, dWriters, dLabels = {}, {}, {}
    oKb.say("Gathering facts about %s and their writers ..." % kbCore.plural(len(lBooks), "book"))
    for iBook, dBook in enumerate(lBooks, 1):
        oKb.heartbeat("Book facts: %d of %d" % (iBook, len(lBooks)))
        dMore = {}
        try:
            dMore = bookFacts.openLibraryBook(oFetch, dBook["title"], dBook["author"])
            dGoogle = bookFacts.googleBooks(oFetch, dBook["title"], dBook["author"])
            for sField, oValue in dGoogle.items():
                if oValue and (not dMore.get(sField) or sField in ("published", "google_books", "google_ebook")): dMore[sField] = oValue
            lsWriters = []
            for sKey, sName in zip(dMore.get("author_keys", []), dMore.get("author_names", [])):
                if bookFacts.plain(sName) not in bookFacts.plain(dBook["author"]): continue   # a translator or editor
                if sName not in dWriters: dWriters[sName] = bookFacts.openLibraryWriter(oFetch, sKey, dLabels)
                lsWriters.append(sName)
            # A WRITER OPEN LIBRARY DOES NOT LINK IS SOUGHT ON WIKIDATA BY NAME (12 December 2026): half the books were
            # not in Open Library yet, so their writers had no facts at all.
            for sName in dict.fromkeys(lsWriters + splitAuthors(dBook["author"])):
                if sName not in dWriters: dWriters[sName] = {}
                if not dWriters[sName].get("wikidata"):
                    dWiki = bookFacts.wikidataWriter(oFetch, sName, dLabels)
                    for sField, oValue in dWiki.items():
                        if oValue and not dWriters[sName].get(sField): dWriters[sName][sField] = oValue
            # THE SOURCE'S CREDIT NAMES THE WRITERS (Claude2, 16 December 2026): the index lists each person once, spelled
            # as the list spelled them; a catalog spelling of the same person ("Chang-Rae Lee") lends its facts instead
            # of adding a second entry.
            lsCredited = splitAuthors(dBook["author"])
            for sName in lsWriters:
                for sCredit in lsCredited:
                    if sCredit != sName and bookFacts.plain(sCredit) == bookFacts.plain(sName):
                        for sField, oValue in dWriters.get(sName, {}).items():
                            if oValue and not dWriters.setdefault(sCredit, {}).get(sField): dWriters[sCredit][sField] = oValue
            dMore["writers"] = lsCredited
            try:
                dMore["interviews"] = bookFacts.authorInterviews(oFetch, dBook["title"], dBook["author"], iYear)
            except Exception as oError:
                oKb.log("INTERVIEWS %s by %s failed: %s" % (dBook["title"], dBook["author"], oError))
            oKb.log("INTERVIEWS %s by %s: %s" % (dBook["title"], dBook["author"], "; ".join("%s %s %s" % (d["kind"], d["outlet"], d["url"]) for d in dMore.get("interviews", [])) or "none found"))
            dWiki = bookFacts.wikipediaBook(oFetch, dBook["title"], dBook["author"])
            if dWiki: dMore["wiki_summary"], dMore["wiki_url"] = dWiki["summary"], dWiki["url"]
        except Exception as oError:
            oKb.log("FACTS %s by %s failed: %s" % (dBook["title"], dBook["author"], oError))
        oKb.log("FACTS %s by %s: %s" % (dBook["title"], dBook["author"], ", ".join(sorted(k for k, v in dMore.items() if v)) or "none found"))
        dFacts[(dBook["title"], dBook["author"])] = dMore
    oKb.log("FACTS asked %d, from the cache %d, failed %d; %d of %d books have a recorded Open Library or Google Books match; %d writer names"
            % (oFetch.iAsked, oFetch.iCached, oFetch.iFailed, sum(1 for d in dFacts.values() if d.get("open_library") or d.get("google_books")), len(lBooks), len(dWriters)))
    bookFacts.bardProbe(oFetch, oKb.log)
    return dFacts, dWriters


def writerPrime(oDb, sName, dWriters):
    """The writer's record, made the first time the writer is met, with what the sources say."""
    oRow = oDb.execute("SELECT prime FROM writers WHERE name = ?", (sName,)).fetchone()
    if oRow: return oRow[0]
    d = dWriters.get(sName) or {}
    lsAbout = [s for s in (d.get("description", ""), ("born " + d["born"]) if d.get("born") else "", ("died " + d["died"]) if d.get("died") else "",
                           d.get("country", "")) if s]
    sNotes = sName + (" -- " + "; ".join(lsAbout) if lsAbout else "") + "."
    if d.get("biography"):
        sNotes += "\n\n" + d["biography"] + "\n\nFrom Wikipedia, under CC BY-SA 4.0: " + d.get("wikipedia", "")
    if d.get("awards"):
        sNotes += "\n\n## Awards\n\n" + "\n".join("- " + s for s in d["awards"].split("\n"))
    return insert(oDb, "writers", {"name": sName, "description": d.get("description", ""), "born": d.get("born", ""), "died": d.get("died", ""),
                                   "country": d.get("country", ""), "occupation": d.get("occupation", ""), "awards": d.get("awards", ""),
                                   "wikipedia": d.get("wikipedia", ""), "wikidata": d.get("wikidata", ""), "notes": sNotes,
                                   "tags": "\n".join(s.strip() for s in (d.get("country", "") or "").split(",") if s.strip()),
                                   "url": d.get("url", "")})


def due(oKb):
    """Due when the script, kbCore or a data file changed, or the cached facts are older than 30 days."""
    if oKb.isDue([os.path.join(sHere, "bookFacts.py")]): return True
    if not os.path.isdir(sCache): return True
    lsFiles = [os.path.join(sCache, s) for s in os.listdir(sCache)]
    return not lsFiles or min(os.path.getmtime(s) for s in lsFiles) < time.time() - bookFacts.iRefreshDays * 86400


def cleanFolder(oKb):
    """With no database built, the folder keeps nothing of this builder's, so the template check passes over it."""
    if os.path.isfile(oKb.sTarget): return False
    for sName in dCompanions:
        sPath = os.path.join(oKb.sTemplate, sName)
        try:
            if os.path.isfile(sPath): os.remove(sPath); oKb.log("REMOVED %s, since there is no database beside it" % sPath)
        except OSError as oError: oKb.log("LEFT %s: %s" % (sPath, oError))
    try:
        if os.path.isdir(oKb.sTemplate) and not os.listdir(oKb.sTemplate): os.rmdir(oKb.sTemplate)
    except OSError: pass
    return True


def main(lsArgs):
    lsArgs = [s.lower() for s in lsArgs]
    lsUnknown = [s for s in lsArgs if s not in ("--due", "--offline")]
    if lsUnknown:
        print("makeBestBooks2026 does not know %s. It takes --due and --offline." % ", ".join(lsUnknown))
        return 1
    oKb = kbCore.Builder(sDbName, sDbName, __file__)
    oKb.lsSources = [os.path.join(sData, s) for s in ("books.tsv", "lists.tsv", "picks.tsv", "sources.tsv", "summaries.tsv", "considered.tsv", "interviews.tsv")]
    if "--due" in lsArgs and not due(oKb):
        print("BestBooks2026.db is current.")
        return 0
    oKb.startLog()
    try:
        return build(oKb, "--offline" in lsArgs)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("BestBooks2026.db was not built: %s" % oError)
        cleanFolder(oKb)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
