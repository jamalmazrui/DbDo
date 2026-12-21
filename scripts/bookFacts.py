r"""bookFacts.py -- public facts about a book and its writers, from Open Library and Wikidata, for DbDo's book databases.

WHY (12 December 2026, Jamal: "For each book recommended, did you gather as much public metadata as possible about its
sources of digital editions (accessible electronic text or audio) and about the author/writer?"). makeBestBooks had only
what ChatGPT gave: a title, an author, a topic and searches. This asks two free public sources, with no key and no
sign-in, for what they know, and keeps every answer in a cache so a rebuild asks again only after 30 days:

    Open Library (the Internet Archive's open catalog)
        a book: its Open Library page, ISBN, page count, first year, language, subjects, and its e-book access --
        public (free to read), borrowable (lend from the Internet Archive), printdisabled (for people with print
        disabilities, the access that matters to a blind reader), or no_ebook -- with the Internet Archive item
        a writer: name, birth and death dates, and the Wikidata item when Open Library links one
    Wikidata (public domain)
        a writer: a one-line description, birth and death, countries of citizenship, occupations and English Wikipedia
        article

    Wikipedia (CC BY-SA 4.0)
        a writer: the opening of the English article, as a short biography, credited in the writer's notes
    Google Books (no key needed for this light use)
        a book: whether Google sells it as an e-book, its publication date and page count, and its Google Books page

FROM BIBLIO (12 December 2026). Jamal's own biblio.py, a bibliophile research tool, asked the same free sources --
Wikipedia, Wikidata, Open Library and Google Books -- and its way of reading Wikidata's awards (P166, with the year in
P585, best-seller lists left out), Wikipedia's page summary and Google Books' volumes is reused here. Its acquisition
links are kept as searches: WorldCat for a library near you, OverDrive (Libby) for a library e-book or audiobook,
Libro.fm and Audible for audiobooks.

THE PUBLISHER'S DESCRIPTION IS KEPT (15 December 2026, Jamal: the year's round-up "did not include a publisher's summary
for each book, which should appear between the title ... and the alpha sorted fieldname:value metadata"). It was left
out at first because it is the publisher's text. It is now kept in its own field, as the publisher wrote it, so the
report and the record form can say what each book is about; the database's notice says that these descriptions are the
publishers' words and not under the database's own license. Google Books' description comes first; when Google has
none, Open Library's description of the work. describe() turns either into plain paragraphs.

THE NLS BARD API. The Library of Congress says BARD has an API that needs no password (loc.gov/apis/additional-apis/
nlsbard-api); its documentation is at api.nlsbard.loc.gov, which could not be read from here. bardProbe asks it once a
build and logs what it answers, so the next cycle can use it to say which books BARD has, rather than guessing a link.

Everything is optional: with no network, or a source that does not answer, the book keeps what it had, the log says
why, and the build goes on.
"""

# CACHE READ WITH utf-8-sig (12 December 2026): tidy gives text files a byte-order mark, the cached answers included,
# and json.loads then refused every one ("Unexpected UTF-8 BOM"), so a rebuild found no facts at all for the 106 books.
# Reading with utf-8-sig takes a file with or without the mark.
import hashlib, io, json, os, re, time, unicodedata, urllib.parse, urllib.request

sAgent = "DbDo-bookFacts/1.0 (+https://github.com/JamalMazrui/DbDo)"
iRefreshDays, iTimeout, nPause = 30, 30, 1.0
sBardRoot = "https://api.nlsbard.loc.gov/"


class Fetcher:
    """JSON from the web, cached on disk, a second between requests, every request logged."""

    def __init__(self, sCache, fnLog, bOffline=False):
        self.sCache, self.fnLog, self.bOffline = sCache, fnLog, bOffline
        self.nLast, self.iAsked, self.iCached, self.iFailed, self.iInARow = 0.0, 0, 0, 0, 0
        # A HOST THAT REFUSES IS LEFT ALONE (12 December 2026, the first real build): Google Books answered 429, Too Many
        # Requests, to every one of 106 books, twice each, about four minutes of waiting for nothing. Three refusals in a
        # row from one host, and it is not asked again in this build; its cached answers are still used.
        self.dRefused, self.setOff = {}, set()
        os.makedirs(sCache, exist_ok=True)

    def path(self, sUrl):
        return os.path.join(self.sCache, hashlib.sha1(sUrl.encode("utf-8")).hexdigest() + ".json")

    def text(self, sUrl, bJson=True):
        sPath = self.path(sUrl)
        if os.path.isfile(sPath) and (self.bOffline or time.time() - os.path.getmtime(sPath) < iRefreshDays * 86400):
            self.iCached += 1
            sText = io.open(sPath, encoding="utf-8-sig").read()
            return json.loads(sText) if bJson else sText
        if self.bOffline: return None
        sHost = urllib.parse.urlsplit(sUrl).netloc
        if sHost in self.setOff:
            return json.loads(io.open(sPath, encoding="utf-8-sig").read()) if bJson and os.path.isfile(sPath) else None
        # FIVE FAILURES IN A ROW AND IT STOPS ASKING: with no network, a hundred books would otherwise wait minutes for
        # nothing. What the cache holds is still used.
        if self.iInARow >= 5:
            if self.iInARow == 5: self.fnLog("GET stopped after 5 failures in a row; the cache alone is used from here")
            self.iInARow += 1
            return json.loads(io.open(sPath, encoding="utf-8-sig").read()) if bJson and os.path.isfile(sPath) else None
        for iTry in range(1, 3):
            try:
                nWait = nPause - (time.time() - self.nLast)
                if nWait > 0: time.sleep(nWait)
                self.nLast = time.time()
                oRequest = urllib.request.Request(sUrl, headers={"User-Agent": sAgent, "Accept": "application/json"})
                with urllib.request.urlopen(oRequest, timeout=iTimeout) as oAnswer: sText = oAnswer.read().decode("utf-8", "replace")
                self.iAsked += 1
                oValue = json.loads(sText) if bJson else sText
                io.open(sPath, "w", encoding="utf-8").write(sText)
                self.fnLog("GET %s -- %d characters" % (sUrl, len(sText)))
                self.dRefused[sHost] = 0
                self.iInARow = 0
                return oValue
            except Exception as oError:
                self.fnLog("GET %s -- try %d: %s" % (sUrl, iTry, oError))
                if "429" in str(oError) or "403" in str(oError):
                    self.dRefused[sHost] = self.dRefused.get(sHost, 0) + 1
                    if self.dRefused[sHost] >= 3:
                        self.setOff.add(sHost)
                        self.fnLog("GET %s refused 3 times in a row; not asked again in this build" % sHost)
                    break
                if "404" in str(oError) or "400" in str(oError): break
                time.sleep(2 * iTry)
        self.iFailed += 1
        self.iInARow += 1
        if os.path.isfile(sPath):
            sText = io.open(sPath, encoding="utf-8-sig").read()
            return json.loads(sText) if bJson else sText
        return None


def plain(s):
    """A title or name as letters and digits only, lowercased and without accents, for matching."""
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode("ascii").lower()
    s = re.sub(r"^(the|a|an)\s+", "", s)
    return re.sub(r"[^a-z0-9]+", "", s)


def openLibraryBook(oFetch, sTitle, sAuthor):
    """Open Library's work for a title and author, as a dict, or {} when none matches the title.
    A SECOND, LOOSER ASK (12 December 2026): the first real build matched 54 of 106 books by title and author fields;
    a book Open Library files under a longer title or another spelling of the name is then sought by the words of the
    title and the author's surname together, and kept only when its title and one of its authors match."""
    # cover_i (20 December 2026): the work's cover picture on Open Library, shown by its cover id, which the Covers API
    # serves without the per-visitor limit that cover-by-ISBN addresses have.
    sFields = "key,title,author_name,author_key,first_publish_year,isbn,number_of_pages_median,ebook_access,ia,language,subject,cover_i"
    sAuthorFirst = re.split(r"\s+(?:with|and)\s+|,", sAuthor)[0].strip()
    lDocs = (oFetch.text("https://openlibrary.org/search.json?" + urllib.parse.urlencode(
        {"title": sTitle, "author": sAuthorFirst, "fields": sFields, "limit": 5})) or {}).get("docs", [])
    if not any(titleFits(d.get("title"), sTitle) for d in lDocs):
        sSurname = sAuthorFirst.split()[-1] if sAuthorFirst.split() else ""
        lDocs = [d for d in (oFetch.text("https://openlibrary.org/search.json?" + urllib.parse.urlencode(
            {"q": sTitle + " " + sSurname, "fields": sFields, "limit": 10})) or {}).get("docs", [])
                 if any(plain(sSurname) in plain(s) for s in d.get("author_name", []))]
    for d in lDocs:
        if titleFits(d.get("title"), sTitle):
            lsIsbn = [s for s in d.get("isbn", []) if len(s) == 13] or d.get("isbn", [])
            lsIa = d.get("ia", [])
            return {"open_library": "https://openlibrary.org" + d["key"] if d.get("key") else "",
                    "isbn": lsIsbn[0] if lsIsbn else "",
                    "pages": d.get("number_of_pages_median") or "",
                    "first_year": d.get("first_publish_year") or "",
                    "language": ", ".join(d.get("language", [])[:3]),
                    "ebook_access": d.get("ebook_access") or "",
                    "archive_url": ("https://archive.org/details/" + lsIa[0]) if lsIa else "",
                    "subjects": [s for s in d.get("subject", [])[:8] if len(s) < 40],
                    "author_keys": d.get("author_key", []), "author_names": d.get("author_name", []),
                    "cover_id": d.get("cover_i") or ""}
    return {}


def titleFits(sFound, sWanted):
    """True when a catalog's title is the one wanted, or the wanted one followed by a subtitle."""
    return bool(plain(sWanted)) and (plain(sFound) == plain(sWanted) or plain(sFound).startswith(plain(sWanted)))


rxWriterWords = re.compile(r"writer|novelist|author|poet|journalist|historian|essayist|critic|scholar|professor|biographer|"
                           r"memoirist|translator|playwright|screenwriter|chef|rabbi|activist|editor|lawyer|physician|scientist", re.I)


def wikidataWriter(oFetch, sName, dLabels):
    """A writer found on Wikidata by name, for one Open Library does not link: kept only when the item's label is the
    name and its description says the person writes, so a namesake is not taken for the writer."""
    oAnswer = oFetch.text("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "wbsearchentities", "search": sName, "language": "en", "type": "item", "limit": 7, "format": "json"})) or {}
    for d in oAnswer.get("search", []) or []:
        if plain(d.get("label")) == plain(sName) and rxWriterWords.search(d.get("description") or ""):
            dWiki = wikidataFacts(oFetch, d.get("id", ""), dLabels)
            if dWiki and dWiki.get("article"): dWiki["biography"] = wikipediaSummary(oFetch, dWiki["article"])
            return dWiki
    return {}


def wikidataFacts(oFetch, sQid, dLabels):
    """A writer's facts from Wikidata's item: description, born, died, countries, occupations, Wikipedia article."""
    oItem = oFetch.text("https://www.wikidata.org/wiki/Special:EntityData/%s.json" % sQid) or {}
    dEntity = (oItem.get("entities") or {}).get(sQid) or next(iter((oItem.get("entities") or {}).values()), {})
    if not dEntity: return {}
    dClaims = dEntity.get("claims", {})

    def values(sProp):
        lsOut = []
        for d in dClaims.get(sProp, []):
            oValue = ((d.get("mainsnak") or {}).get("datavalue") or {}).get("value")
            if isinstance(oValue, dict) and "id" in oValue: lsOut.append(oValue["id"])
            elif isinstance(oValue, dict) and "time" in oValue: lsOut.append(oValue["time"].lstrip("+")[:10].replace("-00", ""))
        return lsOut

    lsIds = values("P27") + values("P106")
    lsMissing = [s for s in dict.fromkeys(lsIds) if s not in dLabels]
    for i in range(0, len(lsMissing), 40):
        oLabels = oFetch.text("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
            {"action": "wbgetentities", "ids": "|".join(lsMissing[i:i + 40]), "props": "labels", "languages": "en", "format": "json"})) or {}
        for sId, d in (oLabels.get("entities") or {}).items():
            dLabels[sId] = ((d.get("labels") or {}).get("en") or {}).get("value", "")
    # AWARDS, as biblio reads them: P166, the year from the P585 qualifier; best-seller lists are not awards.
    lAwards = []
    for d in dClaims.get("P166", [])[:20]:
        sAward = (((d.get("mainsnak") or {}).get("datavalue") or {}).get("value") or {}).get("id", "")
        if not sAward: continue
        sYear = ""
        for dQual in (d.get("qualifiers") or {}).get("P585", []):
            oTime = (dQual.get("datavalue") or {}).get("value") or {}
            if isinstance(oTime, dict) and oTime.get("time"): sYear = oTime["time"].lstrip("+")[:4]; break
        lAwards.append((sAward, sYear))
    lsMissing = [s for s in dict.fromkeys(a for a, y in lAwards) if s not in dLabels]
    for i in range(0, len(lsMissing), 40):
        oLabels = oFetch.text("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
            {"action": "wbgetentities", "ids": "|".join(lsMissing[i:i + 40]), "props": "labels", "languages": "en", "format": "json"})) or {}
        for sId, d in (oLabels.get("entities") or {}).items():
            dLabels[sId] = ((d.get("labels") or {}).get("en") or {}).get("value", "")
    lsAwards = sorted(("%s (%s)" % (dLabels.get(a, ""), y) if y else dLabels.get(a, "")) for a, y in lAwards
                      if dLabels.get(a, "") and not re.search(r"best.?sell", dLabels.get(a, ""), re.I))
    sArticle = ((dEntity.get("sitelinks") or {}).get("enwiki") or {}).get("title", "")
    return {"description": ((dEntity.get("descriptions") or {}).get("en") or {}).get("value", ""),
            "born": (values("P569") or [""])[0], "died": (values("P570") or [""])[0],
            "country": ", ".join(s for s in (dLabels.get(x, "") for x in values("P27")) if s),
            "occupation": ", ".join(s for s in (dLabels.get(x, "") for x in values("P106")[:5]) if s),
            "wikipedia": ("https://en.wikipedia.org/wiki/" + urllib.parse.quote(sArticle.replace(" ", "_"))) if sArticle else "",
            "wikidata": sQid, "awards": "\n".join(lsAwards), "article": sArticle}


def openLibraryWriter(oFetch, sKey, dLabels):
    """A writer by Open Library's author key, with Wikidata's facts when Open Library links the item."""
    oAuthor = oFetch.text("https://openlibrary.org/authors/%s.json" % sKey) or {}
    if not oAuthor: return {}
    dOut = {"name": oAuthor.get("name") or oAuthor.get("personal_name") or "", "born": oAuthor.get("birth_date", ""),
            "died": oAuthor.get("death_date", ""), "url": "https://openlibrary.org/authors/" + sKey, "description": "",
            "country": "", "occupation": "", "wikipedia": "", "wikidata": "", "awards": "", "biography": ""}
    sQid = ((oAuthor.get("remote_ids") or {}).get("wikidata") or "").strip()
    if re.match(r"^Q\d+$", sQid):
        dWiki = wikidataFacts(oFetch, sQid, dLabels)
        for sField, sValue in dWiki.items():
            if sValue: dOut[sField] = sValue
    if dOut.get("article"):
        dOut["biography"] = wikipediaSummary(oFetch, dOut["article"])
    return dOut


def wikipediaSummary(oFetch, sArticle):
    """The opening of an English Wikipedia article, from its page summary, as biblio reads it."""
    oSummary = oFetch.text("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(sArticle.replace(" ", "_"))) or {}
    return (oSummary.get("extract") or "").strip()


# A BOOK'S OWN WIKIPEDIA ARTICLE (19 December 2026, Jamal: "Please try to get more substantive book summaries that can
# be legitimately shared ... otherwise the reader has little idea about the book content"). Publishers' descriptions
# stay out of the public page, since they are the publishers' words. An English Wikipedia article is shared under
# CC BY-SA 4.0, the page's own license, so its opening may be reprinted with a link and the license named. One search,
# then the article's summary: no guessed article names, so no run of 404s trips the fetcher's stop after five failures.
# The article counts only when it is about a book (its short description names a kind of book) by this author (the
# description or the opening names the author's surname). The opening is kept to its first sentences, about 90 words.
rxBookWords = re.compile(r"(?i)\b(novel|novella|book|memoir|biography|autobiography|collection|essays?|poetry|poems|"
                         r"non-?fiction|history|graphic|comic|manga|short stor|story|stories|study|account|cookbook|play)\b")


def wikipediaBook(oFetch, sTitle, sAuthor):
    """{"summary": opening sentences, "url": article address, "article": its name}, or {} when no article fits."""
    lsSurnames = [plain(s.split()[-1]) for s in re.split(r",| and | with |&", sAuthor or "") if s.strip()]
    sQuery = 'intitle:"%s" %s' % (sTitle.replace('"', ""), " ".join(s.split()[-1] for s in re.split(r",| and | with |&", sAuthor or "") if s.strip()))
    oFound = oFetch.text("https://en.wikipedia.org/w/api.php?action=query&list=search&format=json&srlimit=5&srsearch="
                         + urllib.parse.quote(sQuery)) or {}
    for dHit in ((oFound.get("query") or {}).get("search") or []):
        sArticle = dHit.get("title", "")
        sBare = re.sub(r"\s*\([^)]*\)$", "", sArticle)
        if plain(sBare) != plain(sTitle) and plain(sBare) != plain(sTitle.split(":")[0]): continue
        oSummary = oFetch.text("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(sArticle.replace(" ", "_"))) or {}
        if oSummary.get("type") != "standard": continue
        sDescription, sExtract = oSummary.get("description") or "", (oSummary.get("extract") or "").strip()
        if not rxBookWords.search(sDescription + " " + sExtract[:200]): continue
        if lsSurnames and not any(s and s in plain(sDescription + " " + sExtract) for s in lsSurnames): continue
        lsSentences = re.split(r"(?<=[.!?])\s+(?=[A-Z\"'])", sExtract)
        sKeep = ""
        for sSentence in lsSentences:
            if sKeep and len((sKeep + " " + sSentence).split()) > 90: break
            sKeep = (sKeep + " " + sSentence).strip()
        if len(sKeep.split()) < 12: continue
        sUrl = ((oSummary.get("content_urls") or {}).get("desktop") or {}).get("page") or \
            "https://en.wikipedia.org/wiki/" + urllib.parse.quote(sArticle.replace(" ", "_"))
        return {"summary": sKeep, "url": sUrl, "article": sArticle}
    return {}


def googleBooks(oFetch, sTitle, sAuthor):
    """Google Books' volume for a title and author: whether it is sold as an e-book, its date, pages and page."""
    sAuthorFirst = re.split(r"\s+(?:with|and)\s+|,", sAuthor)[0].strip()
    sQuery = "intitle:%s inauthor:%s" % (sTitle, sAuthorFirst)
    oAnswer = oFetch.text("https://www.googleapis.com/books/v1/volumes?" + urllib.parse.urlencode({"q": sQuery, "maxResults": 5, "printType": "books"})) or {}
    for dItem in oAnswer.get("items", []) or []:
        dInfo = dItem.get("volumeInfo") or {}
        if plain(dInfo.get("title")) != plain(sTitle) and not plain(dInfo.get("title")).startswith(plain(sTitle)): continue
        lsIsbn = [d.get("identifier", "") for d in dInfo.get("industryIdentifiers") or [] if d.get("type") == "ISBN_13"]
        return {"google_books": dInfo.get("infoLink", ""), "published": dInfo.get("publishedDate", ""),
                "pages": dInfo.get("pageCount") or "", "isbn": lsIsbn[0] if lsIsbn else "",
                "google_ebook": "yes" if (dItem.get("saleInfo") or {}).get("isEbook") else "no",
                "summary": describe(dInfo.get("description", ""))}
    return {}


def openLibraryDescription(oFetch, sWorkUrl):
    """Open Library's description of a work, as plain paragraphs, or "" when it has none."""
    if not sWorkUrl.startswith("https://openlibrary.org/works/"): return ""
    oWork = oFetch.text(sWorkUrl + ".json") or {}
    oDescription = oWork.get("description", "")
    if isinstance(oDescription, dict): oDescription = oDescription.get("value", "")
    return describe(oDescription if isinstance(oDescription, str) else "")


def appleBooksDescription(oFetch, sTitle, sAuthor):
    """The publisher's description from Apple Books' store, through Apple's public search, which needs no key, or "".

    WHY (16 December 2026). The first build with summaries filled 17 of 106 books: Google Books answers 429, Too Many
    Requests, to a computer that asks without a key, and Open Library has a description for only some works. Apple's
    search gives an e-book's description as the publisher wrote it for the store. The title must match, and the
    author's surname must be among the store's author names, so a study guide or a summary of the book is not taken."""
    sAuthorFirst = re.split(r"\s+(?:with|and)\s+|,", sAuthor)[0].strip()
    sQuery = urllib.parse.urlencode({"term": sTitle + " " + sAuthorFirst, "media": "ebook", "entity": "ebook", "limit": 5, "country": "US"})
    oAnswer = oFetch.text("https://itunes.apple.com/search?" + sQuery) or {}
    sSurname = plain(sAuthorFirst.split()[-1]) if sAuthorFirst.split() else ""
    for dItem in oAnswer.get("results", []) or []:
        sName = plain(dItem.get("trackName", ""))
        if sName != plain(sTitle) and not sName.startswith(plain(sTitle)): continue
        if sSurname and sSurname not in plain(dItem.get("artistName", "")): continue
        sText = describe(dItem.get("description", "") or dItem.get("longDescription", ""))
        if sText: return sText
    return ""


def describe(sText):
    """A description as plain paragraphs: HTML tags and Markdown links dropped, entities read, one blank line between
    paragraphs, and Open Library's trailing source notes ("([source][1])", "----------" and what follows) cut."""
    import html
    sText = sText or ""
    sText = re.sub(r"(?i)</p>|</li>|</div>", "\n\n", re.sub(r"(?i)<br\s*/?>", "\n", sText))
    sText = html.unescape(re.sub(r"<[^>]+>", "", sText))
    sText = re.split(r"\n\s*-{5,}", sText)[0]
    sText = re.sub(r"\(\[source\]\[\d+\]\)", "", sText)
    sText = re.sub(r"\[([^\]]+)\]\[\d+\]", r"\1", sText)
    lsParas = [re.sub(r"\s+", " ", s).strip() for s in re.split(r"\n\s*\n", sText.replace("\r", ""))]
    return "\n\n".join(s for s in lsParas if s)


def searchLinks(sTitle, sAuthor):
    """Searches for a book where people get it: as a library loan, an e-book or an audiobook."""
    sBoth = urllib.parse.quote_plus(sTitle + " " + sAuthor)
    sTitleOnly = urllib.parse.quote_plus(sTitle)
    return {"library_search": "https://www.worldcat.org/search?q=" + sBoth,
            "overdrive_search": "https://www.overdrive.com/search?q=" + sTitleOnly,
            "librofm_search": "https://libro.fm/audiobooks?search=" + sTitleOnly}


def bardProbe(oFetch, fnLog):
    """Asks the NLS BARD API's root once and logs the start of its answer, to learn its endpoints for the next cycle."""
    try:
        sText = oFetch.text(sBardRoot, bJson=False)
        fnLog("BARD PROBE %s answered %s" % (sBardRoot, ("%d characters: %s" % (len(sText), re.sub(r"\s+", " ", sText)[:1500])) if sText else "nothing"))
    except Exception as oError:
        fnLog("BARD PROBE %s failed: %s" % (sBardRoot, oError))


def authorInterviews(oFetch, sTitle, sAuthor, iYear):
    """AUTHOR INTERVIEWS (19 December 2026, Jamal: "For every book, I also want you to see if there is an author interview
    available, either AV, text, or both"). Two open catalogs are asked, and only an answer that names both the book's title
    and its first writer's surname, dated from the middle of the year before the lists' year, counts:
    - audio: Apple's podcast directory (the iTunes Search API, no key), where author conversations from NPR, the LA Review
      of Books, Kirkus and many others are listed as podcast episodes; the link is the episode's Apple Podcasts page;
    - text: The Guardian's interviews (its Open Platform search, tag tone/interviews). The key is the GUARDIAN_API_KEY
      environment variable, else "test", the Guardian's own key for light use; a refusal is logged and the cache kept.
    A list of {"kind", "outlet", "url", "name"}, at most one of each kind; empty when nothing fits."""
    lsSurnames = [s.split()[-1] for s in re.split(r",| and | with |&", sAuthor or "") if s.strip()]
    if not lsSurnames: return []
    sTitlePlain, sSurname = plain(sTitle), plain(lsSurnames[0])
    sSince = "%d-06-01" % (iYear - 1)
    def names(sText):
        sText = plain(sText)
        return sTitlePlain in sText and sSurname in sText
    lOut = []
    # AN INTERVIEW, IN ENGLISH, NOT A SUMMARY (19 December 2026 evening, learnt from the first run: 243 matches, many
    # of them machine-read summaries in other languages -- "9Natree Bulgarian", "Résumés & Analyses de livres" -- and
    # readers' reviews). An episode now counts only when its words say a conversation took place ("interview", "in
    # conversation", "talks with", "joins", "discusses" ...), none of its title says it is a review, summary or
    # analysis, and its description reads as English.
    oConversation = re.compile(r"\b(interview\w*|in conversation|conversation with|talk(s|ed)? (with|about)|speak(s)? (with|about)|"
                               r"spoke (with|about)|joins?\b|sits? down|chat(s|ted)? with|discuss(es|ed|ing)?|author of|"
                               r"(her|his|their) (new|latest) (book|novel|memoir))", re.I)
    # NOT AN AUDIOBOOK OFFER (20 December 2026, ChatGPT's audit): links for Hooked, Listen to the Girls and Paper Cut
    # were audiobook samples and free-trial offers, not conversations with the author.
    oNotInterview = re.compile(r"\b(review|reviews|summary|summaries|recap|analysis|analyses|résumé|résumés|book report|"
                               r"readers?'? pick|explained|audiobooks?|free trial|full audiobook|download|sample)\b", re.I)
    setEnglish = {"the", "and", "of", "to", "in", "her", "his", "with", "about", "is", "a", "book", "new"}
    def english(sText):
        lsWords = re.findall(r"[a-z']+", sText.lower())
        return len([s for s in lsWords if s in setEnglish]) >= 4 and len(re.findall(r"[^\x00-\x7f\u2018-\u201d\u2013\u2014\u00e0-\u00ff]", sText)) < 5
    oAnswer = oFetch.text("https://itunes.apple.com/search?" + urllib.parse.urlencode(
        {"term": "%s %s" % (sTitle, lsSurnames[0]), "media": "podcast", "entity": "podcastEpisode", "limit": 25, "country": "US"})) or {}
    for dItem in sorted(oAnswer.get("results") or [], key=lambda d: d.get("releaseDate") or "", reverse=True):
        sText = " ".join(str(dItem.get(k) or "") for k in ("trackName", "description", "shortDescription"))
        if (dItem.get("releaseDate") or "")[:10] < sSince or not dItem.get("trackViewUrl"): continue
        if not names(sText): continue
        # THE AUTHOR IS THE GUEST (20 December 2026, ChatGPT's audit): an episode whose description merely mentioned the
        # book matched it -- The Ten Year Affair was linked to an interview with another writer about his own memoir. The
        # author's surname must now be in the episode's own title.
        if sSurname not in plain(str(dItem.get("trackName") or "")): continue
        if oNotInterview.search(str(dItem.get("trackName") or "") + " " + str(dItem.get("collectionName") or "")): continue
        if not oConversation.search(sText) or not english(sText): continue
        # THE EPISODE, NOT THE SHOW (20 December 2026, ChatGPT's audit): the link was cut at "?", which dropped Apple's
        # "i=" episode number, so all 184 Apple links opened the show's page, and different books shared one show link.
        # Only "i=" is kept; tracking parameters are still dropped.
        sUrl = dItem["trackViewUrl"]
        oEpisode = re.search(r"[?&]i=(\d+)", sUrl)
        sUrl = sUrl.split("?")[0] + ("?i=" + oEpisode.group(1) if oEpisode else "")
        if not oEpisode and dItem.get("trackId"): sUrl = sUrl.split("?")[0] + "?i=%s" % dItem["trackId"]
        lOut.append({"kind": "audio", "outlet": dItem.get("collectionName") or "Podcast", "url": sUrl, "name": dItem.get("trackName") or ""})
        break
    # The Guardian refused its shared "test" key with 401 Unauthorized on the first run, so it is asked only when a
    # key of one's own is set in GUARDIAN_API_KEY (free from the Guardian's Open Platform); no key, no requests.
    sKey = os.environ.get("GUARDIAN_API_KEY") or ""
    if not sKey:
        return [d for d in lOut if d["url"]]
    oAnswer = oFetch.text("https://content.guardianapis.com/search?" + urllib.parse.urlencode(
        {"q": '"%s"' % sTitle.replace('"', ""), "tag": "tone/interviews", "from-date": sSince, "show-fields": "trailText", "page-size": 10, "api-key": sKey})) or {}
    for dItem in ((oAnswer.get("response") or {}).get("results") or []):
        sText = (dItem.get("webTitle") or "") + " " + ((dItem.get("fields") or {}).get("trailText") or "")
        if not names(sText) and not (sSurname in plain(sText) and len(sTitlePlain) >= 8): continue
        lOut.append({"kind": "text", "outlet": "The Guardian", "url": dItem.get("webUrl") or "", "name": dItem.get("webTitle") or ""})
        break
    return [d for d in lOut if d["url"]]
