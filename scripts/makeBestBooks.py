r"""makeBestBooks.py -- builds templates\BestBooks\BestBooks.db: the books that Publishers Weekly and TIME named the best
of the year, each linked to the lists that chose it, with a status field to keep your own reading list.

WHY (12 December 2026, Jamal: "enhance this from ChatGPT as an optional public db", with 2026BookRecommendations.db,
which ChatGPT made from Publishers Weekly's ten Best Books of 2026 lists and TIME's two top-ten lists). Its 106 books,
10 lists and 110 picks are the data here, in data\BestBooks as three tab-separated files that travel with the repository:

    lists.tsv   publication, name, year, selections, url -- one line per published list
    books.tsv   title, subtitle, author, category, topic, publisher, translation -- one line per book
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
Wikidata and Wikipedia, with no key or sign-in, and keeps the answers in data\BestBooks\cache for 30 days:
    - a book's published date, pages, ISBN, Open Library and Google Books pages, and its e-book access: free to read,
      borrowable, or for print-disabled readers through the Internet Archive, with the Archive's copy; whether Google
      sells it as an e-book; searches at WorldCat, OverDrive (Libby), Libro.fm and Audible, and a Kindle search as its url;
    - a writers table: each writer's description, birth, death, countries, occupations, awards with years, Wikipedia and
      Wikidata, and the opening of the Wikipedia article in the notes, credited; Enter on a book lists its writers.
A source that does not answer leaves the book as the lists give it. The NLS BARD API is probed once a build and logged,
to learn its endpoints for the next cycle. --offline uses the cache alone.

    scripts\makeBestBooks [--due]

The log goes to logs\DbDo-makeBestBooks-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import io, os, re, sys, time, traceback, urllib.parse

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import bookFacts
import kbCore

sData = os.path.join(kbCore.sProject, "data", "BestBooks")
lsStatuses = ["want to read", "reading", "read"]

dSpecs = {
    "books": (["title", "subtitle", "author", "category", "genre", "topic", "summary", "publisher", "translation", "year", "status",
               "published", "pages", "isbn", "ebook_access", "google_ebook", "archive_url", "audio_search", "librofm_search",
               "overdrive_search", "library_search", "open_library", "google_books"],
              ["title", "author"], ["title", "author"]),
    "lists": (["publication", "name", "year", "selections"], ["publication", "name", "year"], ["publication", "name", "year"]),
    "writers": (["name", "description", "born", "died", "country", "occupation", "awards", "wikipedia", "wikidata"], ["name"], ["name"]),
}
dIds = {"books": "book_id", "lists": "list_id", "writers": "writer_id"}
sCache = os.path.join(sData, "cache")
dTypes = {"audio_search": "TEXTURL", "author": "TEXTLINE", "category": "TEXTLINE", "genre": "TEXTLINE", "name": "TEXTLINE",
          "publication": "TEXTLINE", "publisher": "TEXTLINE", "selections": "INTEGER", "status": "TEXTLINE", "subtitle": "TEXTLINE",
          "title": "TEXTLINE", "topic": "TEXTLINE", "summary": "TEXTMEMO", "translation": "TEXTLINE", "year": "INTEGER",
          "archive_url": "TEXTURL", "awards": "TEXTMEMO", "born": "TEXTLINE", "country": "TEXTLINE", "description": "TEXTLINE",
          "died": "TEXTLINE", "ebook_access": "TEXTLINE", "google_books": "TEXTURL", "google_ebook": "TEXTLINE", "isbn": "TEXTLINE",
          "library_search": "TEXTURL", "librofm_search": "TEXTURL", "occupation": "TEXTLINE", "open_library": "TEXTURL",
          "overdrive_search": "TEXTURL", "pages": "INTEGER", "published": "TEXTLINE", "wikidata": "TEXTLINE", "wikipedia": "TEXTURL"}
dKinds = {"on_list": "A list that named this book among the year's best; the link's notes give its rank when the list numbers its books.",
          "written_by": "A writer of this book, as Open Library names them."}
dEbookAccess = {"public": "free to read", "borrowable": "borrowable", "printdisabled": "for print-disabled readers", "no_ebook": "none"}

dDescriptions = {
    ("*", ""): ("The books Publishers Weekly and TIME named the best of the year, each linked to the lists that chose it. Mark "
                "the ones you want, or set their status, to keep your own reading list; Enter on a book lists its lists."),
    ("books", ""): "Every book on the lists. Enter lists the lists that chose it; Control+P is not needed, but Control+Shift+U opens a Kindle search for it.",
    ("lists", ""): "Every published list of the year's best books. Enter lists its books; Control+Shift+U opens the list itself.",
    ("books", "title"): "The book's title.",
    ("books", "subtitle"): "Its subtitle, when it has one.",
    ("books", "author"): "Its author, or authors, as the list names them.",
    ("books", "category"): "Fiction or Nonfiction. Control+F2 lists them.",
    ("books", "genre"): "The Publishers Weekly list it is on, such as Mystery or Romance, else its category. Control+F2 lists them.",
    ("books", "topic"): "What the book is about, in a few words.",
    ("books", "summary"): "The publisher's description of the book, in the publisher's own words, from Google Books, Open Library or Apple Books.",
    ("books", "publisher"): "Its publisher.",
    ("books", "translation"): "Who translated it, and from what language, for a book first written in another.",
    ("books", "year"): "The year of the lists that chose it.",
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
    "BestBooks.inix": """; BestBooks.inix -- how this database opens, and how each table is heard.
;
; BESTBOOKS. The books Publishers Weekly and TIME named the best of the year. The window opens on books, by title. The
; question mark reads a book's topic and the lists that chose it; Enter lists those lists, and Backspace comes back.
; Control+Shift+U opens a Kindle search for the book. Set status, or mark the books you want, to keep a reading list.
;
; scripts\\makeBestBooks in DbDo's development folder builds this database and writes this file.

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

Prepared {{today}} from BestBooks.

{{#each groups}}
## {{key}}

{{#each records}}
### {{title}}, by {{author}}

{{topic}}.{{#if translation}} Translated {{translation}}.{{/if}}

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
""",
    "On-Both-Publications.sql": """-- On-Both-Publications.sql -- the books that both Publishers Weekly and TIME chose, the year's surest picks.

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
    "Ranked-Lists.sql": """-- Ranked-Lists.sql -- TIME's numbered lists, best first: each list, its rank and its book.

SELECT l.name AS list, CAST(substr(m.notes, 8) AS INTEGER) AS rank, b.title, b.author
FROM maps m
JOIN lists l ON l.prime = m.prime2
JOIN books b ON b.prime = m.prime1
WHERE m.kind = 'on_list' AND m.notes LIKE 'number %'
ORDER BY l.name, rank;
""",
    "Accessible-Editions.sql": """-- Accessible-Editions.sql -- the books with a digital edition a blind reader can get: the Internet Archive's copy
-- (free, borrowable, or for print-disabled readers), or an e-book Google sells. Each row says which.

SELECT title, author, ebook_access, google_ebook, archive_url
FROM books
WHERE ebook_access IN ('free to read', 'borrowable', 'for print-disabled readers') OR google_ebook = 'yes'
ORDER BY title COLLATE NOCASE;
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


def readTsv(sName):
    """The rows of a data file, each a dict by its header."""
    sText = io.open(os.path.join(sData, sName), "rb").read().decode("utf-8-sig")
    lsLines = [s for s in sText.replace("\r\n", "\n").split("\n") if s.strip()]
    lsHeader = lsLines[0].split("\t")
    return [dict(zip(lsHeader, (s.split("\t") + [""] * len(lsHeader))[:len(lsHeader)])) for s in lsLines[1:]]


def searchUrl(sBase, sTitle, sAuthor):
    return sBase + urllib.parse.quote_plus(sTitle + " " + sAuthor)


def insert(oDb, sTable, dValues):
    return oDb.execute('INSERT INTO "%s" (%s) VALUES (%s) RETURNING prime' % (sTable, ", ".join('"%s"' % k for k in dValues), ", ".join("?" for k in dValues)),
                       [v if v != "" else None for v in dValues.values()]).fetchone()[0]


def build(oKb, bOffline=False):
    lLists, lBooks, lPicks = readTsv("lists.tsv"), readTsv("books.tsv"), readTsv("picks.tsv")
    oKb.log("DATA %d lists, %d books, %d picks from %s" % (len(lLists), len(lBooks), len(lPicks), sData))
    dListKey = dict(((d["publication"], d["name"], d["year"]), d) for d in lLists)
    dBookKey = dict(((d["title"].lower(), d["author"].lower()), d) for d in lBooks)
    for dPick in lPicks:
        if (dPick["publication"], dPick["list"], dPick["year"]) not in dListKey:
            raise ValueError("a pick names a list that lists.tsv lacks: %s %s %s" % (dPick["publication"], dPick["list"], dPick["year"]))
        if (dPick["title"].lower(), dPick["author"].lower()) not in dBookKey:
            raise ValueError("a pick names a book that books.tsv lacks: %s by %s" % (dPick["title"], dPick["author"]))
    dPicksOf = {}
    for dPick in lPicks: dPicksOf.setdefault((dPick["title"].lower(), dPick["author"].lower()), []).append(dPick)

    dFacts, dWriters = gatherFacts(oKb, lBooks, bOffline)

    oDb = oKb.newDatabase()
    for sTable, (lsFields, lsLook, lsPrime) in dSpecs.items():
        oKb.table(oDb, sTable, dIds[sTable], lsFields, lsLook, lsPrime, dTypes, [s for s in ("category", "genre", "status", "publication") if s in lsFields])

    dListPrime = {}
    for dList in lLists:
        sKey = (dList["publication"], dList["name"], dList["year"])
        iCount = sum(1 for d in lPicks if (d["publication"], d["list"], d["year"]) == sKey)
        if dList.get("selections") and dList["selections"].isdigit() and int(dList["selections"]) != iCount:
            oKb.log("LIST %s %s %s: the file says %s selections, the picks count %d; the count is kept" % (sKey + (dList["selections"], iCount)))
        lsBooks = sorted(("%s, by %s" % (d["title"], d["author"]), d["rank"]) for d in lPicks if (d["publication"], d["list"], d["year"]) == sKey)
        bRanked = any(r for t, r in lsBooks)
        if bRanked: lsBooks.sort(key=lambda t: int(t[1] or 999))
        sNotes = "%s's %s list of the best books of %s chose %s%s." % (dList["publication"], dList["name"], dList["year"],
                                                                     kbCore.plural(iCount, "book"), ", numbered from best" if bRanked else ", in no ranked order")
        sNotes += "\n\n" + "\n".join(("%s. %s" % (r, t)) if r else ("- " + t) for t, r in lsBooks)
        dListPrime[sKey] = insert(oDb, "lists", {"publication": dList["publication"], "name": dList["name"], "year": int(dList["year"]),
                                                 "selections": iCount, "notes": sNotes, "tags": dList["publication"], "url": dList["url"]})

    for dBook in lBooks:
        lsMine = dPicksOf.get((dBook["title"].lower(), dBook["author"].lower()), [])
        if not lsMine:
            oKb.log("BOOK %s by %s is on no list; left out" % (dBook["title"], dBook["author"]))
            continue
        lsGenres = [d["list"] for d in lsMine if d["publication"] == "Publishers Weekly" and d["list"] not in ("Top 10",)]
        sGenre = lsGenres[0] if lsGenres else dBook["category"]
        sYear = max(d["year"] for d in lsMine)
        lsOn = []
        for d in lsMine:
            lsOn.append("- %s, %s%s" % (d["publication"], d["list"], (", number %s" % d["rank"]) if d["rank"] else ""))
        sNotes = "%s%s, by %s, is %s book%s. %s.%s%s\n\n## Chosen by\n\n%s" % (
            dBook["title"], (": " + dBook["subtitle"]) if dBook["subtitle"] else "", dBook["author"],
            "a " + dBook["category"].lower() if dBook["category"] else "a", (", published by " + dBook["publisher"]) if dBook["publisher"] else "",
            dBook["topic"], (" Translated " + dBook["translation"] + ".") if dBook["translation"] else "",
            (" It is on %s." % kbCore.plural(len(lsMine), "list")) if len(lsMine) > 1 else "", "\n".join(lsOn))
        dMore = dFacts.get((dBook["title"], dBook["author"]), {})
        sAccess = dEbookAccess.get(dMore.get("ebook_access", ""), "")
        lsWhere = []
        if dMore.get("archive_url") and dMore.get("ebook_access") in ("public", "borrowable", "printdisabled"):
            lsWhere.append("The Internet Archive has it, " + sAccess + ".")
        if dMore.get("google_ebook") == "yes": lsWhere.append("Google sells it as an e-book.")
        if lsWhere: sNotes += "\n\n## Digital editions\n\n" + " ".join(lsWhere)
        lsTags = [dBook["category"], sGenre] + sorted(set(d["publication"] for d in lsMine)) + dMore.get("subjects", [])[:5]
        dValues = {
            "title": dBook["title"], "subtitle": dBook["subtitle"], "author": dBook["author"], "category": dBook["category"], "genre": sGenre,
            "topic": dBook["topic"], "summary": dMore.get("summary", ""), "publisher": dBook["publisher"], "translation": dBook["translation"], "year": int(sYear),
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

    oKb.describe(oDb, dDescriptions)
    for sField, lsValues in (("category", sorted(set(d["category"] for d in lBooks if d["category"]))), ("status", lsStatuses),
                             ("ebook_access", ["borrowable", "for print-disabled readers", "free to read", "none"]),
                             ("genre", sorted(set(r[0] for r in oDb.execute("SELECT genre FROM books WHERE genre IS NOT NULL")), key=str.lower))):
        for iOrdinal, sValue in enumerate(lsValues, 1):
            oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal) VALUES ('makeBestBooks', 'books', ?, ?, ?)", (sField, sValue, iOrdinal))
    # The status field's pattern, checked when OK is pressed in a record form, on the field's own defs row.
    oDb.execute("UPDATE defs SET pattern = ? WHERE tbl = 'books' AND fld = 'status' AND val IS NULL",
                ("^$|^(" + "|".join(lsStatuses) + ")$",))
    for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeBestBooks', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
    oKb.facts(oDb, {
        "license": "CC BY-SA 4.0: the choices are facts about published lists; the topics and notes were written for this database; each summary is its publisher's description, in the publisher's words, and stays the publisher's",
        "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
        "notice": ("BestBooks records which books Publishers Weekly and TIME named the best of the year, with links to their lists, "
                   "and holds none of their text. Each book's summary is its publisher's description, as Google Books, Open Library "
                   "or Apple Books gives it, and remains the publisher's. Made for Jamal Mazrui by ChatGPT, then by Claude for DbDo."),
        "source": "Publishers Weekly's Best Books lists and TIME's lists of the best books of the year",
        "sourceUrl": "https://best-books.publishersweekly.com/pw/best-books/2026/top-10",
    })
    oKb.index(oDb, "books", "book_id", ["title", "subtitle", "author", "topic", "genre", "publisher", "summary"], "bm25(10.0, 4.0, 6.0, 3.0, 2.0, 1.0, 1.0)",
              ["memoir", "translated", "\"science fiction\""], ["title", "author"])
    oDb.commit()
    setEmptySearches = set()
    for sName, sText in sorted(dCompanions.items()):
        if not sName.endswith(".sql"): continue
        iFound = len(oDb.execute("\n".join(s for s in sText.splitlines() if not s.startswith("--"))).fetchall())
        oKb.log("SAVED SEARCH %s: %s" % (sName, kbCore.plural(iFound, "row")))
        # The searches on the lists must find rows; those on gathered facts may not, when the sources did not answer.
        if iFound == 0 and sName in ("Accessible-Editions.sql", "Writers-With-Awards.sql"): setEmptySearches.add(sName)
        elif iFound == 0: raise ValueError("the saved search %s finds nothing in the new database" % sName)
    for sName, sText in sorted(dCompanions.items()):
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
    return oKb.finish(oDb, "%s on %s, %s" % (kbCore.plural(iBooks, "book"), kbCore.plural(iLists, "list"), kbCore.plural(iMaps, "pick")))


def splitAuthors(sAuthor):
    """The writers a list's author line names: "Kai Bird with Susan Goldmark" is two."""
    return [s.strip() for s in re.split(r"\s+(?:with|and)\s+|\s*&\s*", sAuthor or "") if s.strip()]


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
            # THE PUBLISHER'S DESCRIPTION (15 December 2026): Google Books', else Open Library's for the work.
            if not dMore.get("summary"): dMore["summary"] = bookFacts.openLibraryDescription(oFetch, dMore.get("open_library", ""))
            # APPLE BOOKS LAST (16 December 2026): the first build filled 17 of 106, since Google refuses keyless asking.
            if not dMore.get("summary"): dMore["summary"] = bookFacts.appleBooksDescription(oFetch, dBook["title"], dBook["author"])
            lsWriters = []
            for sKey, sName in zip(dMore.get("author_keys", []), dMore.get("author_names", [])):
                if bookFacts.plain(sName) not in bookFacts.plain(dBook["author"]): continue   # a translator or editor
                if sName not in dWriters: dWriters[sName] = bookFacts.openLibraryWriter(oFetch, sKey, dLabels)
                lsWriters.append(sName)
            # A WRITER OPEN LIBRARY DOES NOT LINK IS SOUGHT ON WIKIDATA BY NAME (12 December 2026): half the books were
            # not in Open Library yet, so their writers had no facts at all.
            for sName in (lsWriters or splitAuthors(dBook["author"])):
                if sName not in dWriters: dWriters[sName] = {}
                if not dWriters[sName].get("wikidata"):
                    dWiki = bookFacts.wikidataWriter(oFetch, sName, dLabels)
                    for sField, oValue in dWiki.items():
                        if oValue and not dWriters[sName].get(sField): dWriters[sName][sField] = oValue
            if lsWriters: dMore["writers"] = lsWriters
        except Exception as oError:
            oKb.log("FACTS %s by %s failed: %s" % (dBook["title"], dBook["author"], oError))
        oKb.log("FACTS %s by %s: %s" % (dBook["title"], dBook["author"], ", ".join(sorted(k for k, v in dMore.items() if v)) or "none found"))
        dFacts[(dBook["title"], dBook["author"])] = dMore
    oKb.log("SUMMARIES %d of %d books have the publisher's description" % (sum(1 for d in dFacts.values() if d.get("summary")), len(lBooks)))
    oKb.log("FACTS asked %d, from the cache %d, failed %d; %d of %d books matched; %d writers"
            % (oFetch.iAsked, oFetch.iCached, oFetch.iFailed, sum(1 for d in dFacts.values() if d), len(lBooks), len(dWriters)))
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
        print("makeBestBooks does not know %s. It takes --due and --offline." % ", ".join(lsUnknown))
        return 1
    oKb = kbCore.Builder("BestBooks", "BestBooks", __file__)
    oKb.lsSources = [os.path.join(sData, s) for s in ("books.tsv", "lists.tsv", "picks.tsv")]
    if "--due" in lsArgs and not due(oKb):
        print("BestBooks.db is current.")
        return 0
    oKb.startLog()
    try:
        return build(oKb, "--offline" in lsArgs)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("BestBooks.db was not built: %s" % oError)
        cleanFolder(oKb)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
