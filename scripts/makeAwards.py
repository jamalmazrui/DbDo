r"""makeAwards.py -- builds DbDo's five award databases, alike in their tables, fields, saved searches and report:

    ArtAwards     artists who won a prize in the visual and tactile arts: painting, sculpture, craft, photography,
                  illustration, cartooning and architecture -- every art but music, which MusicAwards holds
    BookAwards    English-language books that won a book prize
    FilmAwards    English-language films that won a film prize
    MusicAwards   English-language recordings, songs and albums, that won a music prize
    SportsAwards  athletes who won a sports prize

WHY (4 December 2026). Jamal: "Extend, enhance, optimize, and add these as free optional dbs in DbDoLibrary", first for
ChatGPT's FilmAwards and BookAwards, then for its MusicAward, AthleticAward and ArtAward, with "Naturally, try to make
these award dbs as parallel in naming and functionality as possible", and "I want all non-music art awards to be
considered, e.g., sculpture, where blind persons might compete." His rules, restated as this was written: only a win
counts -- not a nomination, a shortlist, a runner-up, an honor book or a best-seller list -- and, for a work, only one
whose original language is English. An athlete or an artist has no language, so that rule applies to works alone.

THE NAMES. Each database is named for its field and Awards, plural like every DbDo collection: ArtAwards, BookAwards,
FilmAwards, MusicAwards, SportsAwards, five different first letters in the library's list. "Sports" rather than
"Athletic" or "Athlete", since the field is sports, as the field of BookAwards is books; "Art" rather than "Artistic",
since the field is art. Each database has the same three tables:
    the winners   films, books, recordings, athletes or artists: one record a winner
    prizes        one record a prize, with who presents it and how English is decided
    wins          one record a win: the winner, the prize and the year
"prizes", not "awards": in ArtAwards and SportsAwards the winners table (artists, athletes) begins with A too, and a
table's first letter must be its own, so the listbox lands on it; every database uses the same word.
    A work's record has title; a person's has name. wins repeats the winner's title or name, the prize and the year,
    so a list of wins reads by itself. ArtAwards' wins also say the winning piece (work) and, for a news photograph or
    cartoon, where it ran (outlet), since an art prize often names the piece and goes to its artist.

WHAT CHANGED FROM CHATGPT'S EDITIONS.
  Names, as above, in place of its categories and victories tables and its MusicAward, AthleticAward and ArtAward.
    Its code columns, hashes that made each prime unique, are gone: a prime is what tells one record from another to a
    person (a film's title, year and director), as DbDo's rule on primes requires.
  Fields. "A / B / C" lists from Wikipedia's infoboxes read "A; B; C"; an infobox label left in a value is joined to
    what it labels; empty parentheses go; a win's credits drop what only repeats the winner, its sport or its artist.
    A field that never varies (language, always English; result, always Winner) is dropped, since a field earns its line.
  ArtAwards. ChatGPT kept one record a piece, naming a photographer's prize "Oded Balilty (Associated Press) --
    Breaking News Photography, 2007". Here an artist is one record, and each win names the piece and the outlet.
  Language. ChatGPT left out a film whose infobox lists any language besides English, 84 candidates in all, and a book
    with no stated language even where the prize takes only English-language books, which cost 78 of the Pulitzer
    Prize for Biography's winners. Here a work is English when English is the first language Wikidata lists for it,
    the order Wikipedia's infobox follows; and when Wikidata lists no language, when the prize's english_rule says so:
        yes        the prize's own rules take only works written in English (the Booker, the Pulitzer, the Newbery)
        presumed   its winners are sung or spoken in English as a matter of course (the Grammy for Best Country Song)
        no         it takes works in any language, so the work's own records must say English
        none       its winners are people, who have no language
  Prizes. More of each field, each a winner's prize, never a nomination or an honor list: see prizes.tsv.
  Wins from Wikidata. For every prize, Wikidata's "award received" statements -- on the winner, or on its maker with
    "for work" naming it -- give the winners, with the year. A statement whose qualifier gives it a role (runner-up,
    honorable mention, finalist) is left out, and nominations ("nominated for") are never asked. A win already in
    ChatGPT's records is not repeated. A Wikipedia article that two prizes share (the American and National League
    MVPs) cannot tell them apart, so neither is asked.
  Details. Wikidata fills a field ChatGPT left empty -- genre, director, cast, author, ISBN, sport, born -- for every
    winner, and gives a new winner all it has.

THE SOURCES, data\Awards\<database> (tab-separated, UTF-8 with a byte order mark):
    prizes.tsv      one prize a line: key, Wikipedia article, name, presenter, ceremony, category, english_rule, scope,
                    official url, reference url. A prize is one line, to add or take away.
    <winners>.tsv   ChatGPT's winners, by its key, with the Wikidata id where it had one
    wins.tsv        ChatGPT's wins: winner key, prize key, year, the list's own label for the year, ceremony year, work,
                    outlet, credits, ceremony url, url

TEST AND LEARN (Jamal's rule of 25 November 2026). This sandbox cannot reach Wikidata, so the Wikidata half is learned
from the logs of Jamal's builds: every prize whose article is not found, every win left out and why, and every work
whose language decided it are logged. Wikidata's answers are kept in data\Awards\cache (on this disk only) and asked
again after 30 days; with no answers, or --offline, a database is built from ChatGPT's records alone.

    scripts\makeAwards [--due] [--offline] [ArtAwards] [BookAwards] [FilmAwards] [MusicAwards] [SportsAwards]

The log goes to logs\DbDo-make<database>-<stamp>.log. Exit code 0, or 1 when a database could not be built.
"""

import csv, datetime, io, json, os, re, sys, traceback, urllib.parse

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore
import homerFetch
import homerWiki

iRefreshDays, iBatch = 30, 40
sAwards = os.path.join(kbCore.sProject, "data", "Awards")
sCache = os.path.join(sAwards, "cache")
sEnglish, sHuman = "Q1860", "Q5"
# A qualifier role that makes a statement something other than a win.
reNotWin = re.compile(r"(?i)runner|honou?r|finalist|short ?list|long ?list|nominat|mention|commend|second|third|silver|bronze|special")

# Each database: its winners table and their kind, the Wikidata classes a winner must belong to, whether language
# matters, its fields in data-entry order, look and prime, and the Wikidata properties that fill its fields.
dKinds = {
    "ArtAwards": {"table": "artists", "id": "artist_id", "one": "artist", "name": "name", "classes": [sHuman, "Q838948"],
                  "language": False, "fields": ["name", "medium", "country", "born", "wikidata"], "look": ["name"], "prime": ["name", "born"],
                  "props": [("country", "P27", 2), ("born", "P569", 1), ("medium", "P106", 2)], "sample": "portrait",
                  "field": "the visual and tactile arts", "winsExtra": ["work", "outlet"]},
    "BookAwards": {"table": "books", "id": "book_id", "one": "book", "name": "title", "classes": ["Q7725634", "Q571", "Q47461344"],
                   "language": True, "fields": ["title", "year", "author", "illustrator", "genre", "series", "publisher", "published", "pages",
                                                "isbn", "oclc", "dewey", "country", "language_basis", "wikidata", "lookup_url"],
                   "look": ["title", "author"], "prime": ["title", "author", "year"],
                   "props": [("author", "P50", 4), ("illustrator", "P110", 3), ("genre", "P136", 4), ("series", "P179", 1), ("publisher", "P123", 2),
                             ("pages", "P1104", 1), ("isbn", "P212", 1), ("isbn10", "P957", 1), ("oclc", "P243", 1), ("dewey", "P1036", 1), ("country", "P495", 2)],
                   "sample": "war", "field": "books", "winsExtra": []},
    "FilmAwards": {"table": "films", "id": "film_id", "one": "film", "name": "title", "classes": ["Q11424"],
                   "language": True, "fields": ["title", "year", "director", "writer", "starring", "genre", "country", "runtime", "us_rating", "producer",
                                                "studio", "distributor", "composer", "cinematography", "editor", "adapted_from", "release_dates", "budget",
                                                "box_office", "language_basis", "wikidata", "lookup_url"],
                   "look": ["title", "year"], "prime": ["title", "year", "director"],
                   "props": [("director", "P57", 4), ("writer", "P58", 6), ("starring", "P161", 12), ("genre", "P136", 4), ("country", "P495", 4),
                             ("producer", "P162", 6), ("composer", "P86", 3), ("cinematography", "P344", 3), ("editor", "P1040", 3),
                             ("distributor", "P750", 3), ("studio", "P272", 4), ("runtime", "P2047", 1), ("us_rating", "P1657", 1)],
                   "sample": "war", "field": "film", "winsExtra": []},
    "MusicAwards": {"table": "recordings", "id": "recording_id", "one": "recording", "name": "title",
                    "classes": ["Q482994", "Q7366", "Q134556", "Q105543609", "Q2188189"],
                    "language": True, "fields": ["title", "artist", "kind", "genre", "year", "released", "label", "duration", "producer", "writers",
                                                 "language_basis", "wikidata", "lookup_url"],
                    "look": ["title", "artist"], "prime": ["title", "artist", "kind"],
                    "props": [("artist", "P175", 3), ("genre", "P136", 3), ("label", "P264", 2), ("producer", "P162", 4), ("writers", "P86", 6),
                              ("writers", "P676", 6)], "sample": "love", "field": "music", "winsExtra": []},
    "SportsAwards": {"table": "athletes", "id": "athlete_id", "one": "athlete", "name": "name", "classes": [sHuman],
                     "language": False, "fields": ["name", "sport", "country", "born", "position", "wikidata"], "look": ["name", "sport"],
                     "prime": ["name", "sport", "born"], "props": [("sport", "P641", 2), ("country", "P1532", 1), ("country", "P27", 1), ("born", "P569", 1),
                                                                  ("position", "P413", 2)], "sample": "basketball", "field": "sports", "winsExtra": []},
}
lsDatabases = sorted(dKinds)

dTypes = {"name": "TEXTLINE", "title": "TEXTLINE", "year": "INTEGER", "director": "TEXTLINE", "writer": "TEXTLINE", "starring": "TEXTMEMO",
          "genre": "TEXTLINE", "country": "TEXTLINE", "runtime": "TEXTLINE", "us_rating": "TEXTLINE", "producer": "TEXTLINE", "studio": "TEXTLINE",
          "distributor": "TEXTLINE", "composer": "TEXTLINE", "cinematography": "TEXTLINE", "editor": "TEXTLINE", "adapted_from": "TEXTMEMO",
          "release_dates": "TEXTMEMO", "budget": "TEXTLINE", "box_office": "TEXTLINE", "language_basis": "TEXTMEMO", "wikidata": "TEXTURL",
          "lookup_url": "TEXTURL", "author": "TEXTLINE", "illustrator": "TEXTLINE", "series": "TEXTLINE", "publisher": "TEXTLINE",
          "published": "TEXTLINE", "pages": "TEXTLINE", "isbn": "TEXTLINE", "oclc": "TEXTLINE", "dewey": "TEXTLINE", "artist": "TEXTLINE",
          "kind": "TEXTLINE", "released": "TEXTLINE", "label": "TEXTLINE", "duration": "TEXTLINE", "writers": "TEXTLINE", "sport": "TEXTLINE",
          "born": "INTEGER", "position": "TEXTLINE", "medium": "TEXTLINE", "ceremony": "TEXTLINE", "category": "TEXTLINE", "presenter": "TEXTLINE",
          "english_rule": "TEXTMEMO", "scope": "TEXTMEMO", "reference_url": "TEXTURL", "prize": "TEXTLINE", "year_label": "TEXTLINE",
          "ceremony_year": "INTEGER", "work": "TEXTLINE", "outlet": "TEXTLINE", "credits": "TEXTMEMO", "source": "TEXTLINE", "ceremony_url": "TEXTURL"}

dRules = {
    "yes": "Its rules take only works written in English, so a winner whose records give no language counts as English.",
    "presumed": "Its winners are sung or spoken in English as a matter of course, so a winner whose records give no language counts as English.",
    "no": "It takes works in any language, so a winner is here only when its own records show it is in English.",
    "none": "Its winners are people, who have no language of their own; the facts about them are in English.",
}


def readTsv(sPath):
    with io.open(sPath, encoding="utf-8-sig", newline="") as oFile:
        return list(csv.DictReader(oFile, delimiter="\t"))


def tidy(sValue):
    """An infobox value made readable: "A / B" lists as "A; B", a label joined to what it labels, empty brackets gone."""
    sValue = re.sub(r"\s*\(\s*\)", "", str(sValue or "")).strip()
    if " / " not in sValue: return sValue
    lsOut = []
    for sPart in [re.sub(r"^and\s+", "", s.strip()) for s in sValue.split(" / ") if s.strip()]:
        if lsOut and (lsOut[-1].endswith(":") or re.match(r"^\((uncredited|credited|voice|narrator)[^)]*\)$", sPart, re.I)):
            lsOut[-1] = lsOut[-1] + " " + sPart
        else:
            lsOut.append(sPart)
    return "; ".join(lsOut)


def credits(sValue, lsKnown):
    """A win's credits, tidied, without the parts that only repeat the winner, its sport or its artist: ChatGPT's
    "Ryne Sandberg / Baseball / Chicago Cubs / 2B" says only "Chicago Cubs; 2B" beside Ryne Sandberg."""
    setKnown = {keyOf(s) for s in lsKnown if s}
    return "; ".join(s for s in tidy(sValue).split("; ") if s and keyOf(s) not in setKnown)


def yearOf(sValue):
    oMatch = re.search(r"(\d{4})", str(sValue or ""))
    return int(oMatch.group(1)) if oMatch else None


def qidOf(sValue):
    oMatch = re.search(r"(Q\d+)$", str(sValue or "").strip())
    return oMatch.group(1) if oMatch else ""


def keyOf(sText):
    """A name or title reduced for matching: lowercase letters and digits only, a leading article dropped."""
    sText = re.sub(r"^(the|a|an)\s+", "", str(sText or "").strip().lower())
    return re.sub(r"[^a-z0-9]+", "", sText)


def articleKey(sUrl):
    """A winner's own Wikipedia article, reduced for matching; "" for a list or a prize's article."""
    sTitle = homerWiki.titleFromUrl(sUrl)
    return keyOf(sTitle) if sTitle and not re.match(r"(?i)^(list of|.* (award|prize|medal|trophy)\b)", sTitle) else ""


def batches(lsItems, iSize=iBatch):
    for iAt in range(0, len(lsItems), iSize): yield lsItems[iAt:iAt + iSize]


class Wikidata:
    """Wikidata's answers through the kit's cache, kept 30 days."""

    def __init__(self, oKb, bOffline):
        self.oKb = oKb
        self.oCache = homerFetch.Cache(sCache, fLog=oKb.log, nDelay=1.0, iTimeout=90, iRetries=3,
                                       sUserAgent=homerWiki.userAgent("DbDo"), bOffline=bOffline)
        self.iAsked = 0

    def rows(self, sQuery):
        self.iAsked += 1
        self.oKb.heartbeat("Wikidata: %s asked so far." % kbCore.plural(self.iAsked, "question"))
        return homerWiki.sparqlKept(self.oCache, sQuery, iRefreshDays)

    def json(self, sUrl):
        self.iAsked += 1
        binBody = homerWiki.fetchKept(self.oCache, sUrl, iRefreshDays)
        try: return json.loads(binBody.decode("utf-8")) if binBody else {}
        except ValueError: return {}

    def prizeIds(self, lsArticles):
        """{article: Q-id} for each prize's English Wikipedia article, following redirects."""
        dIds = {}
        for lsPart in batches(lsArticles, 40):
            dDoc = self.json("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
                "action": "query", "prop": "pageprops", "ppprop": "wikibase_item", "redirects": "1", "titles": "|".join(lsPart),
                "format": "json", "formatversion": "2"}))
            dQuery = dDoc.get("query", {})
            dTo = {}
            for dStep in dQuery.get("normalized", []) + dQuery.get("redirects", []): dTo[dStep["from"]] = dStep["to"]
            dPages = {d.get("title"): d.get("pageprops", {}).get("wikibase_item", "") for d in dQuery.get("pages", [])}
            for sArticle in lsPart:
                sTitle = sArticle
                for _ in range(3): sTitle = dTo.get(sTitle, sTitle)
                if dPages.get(sTitle): dIds[sArticle] = dPages[sTitle]
        return dIds

    def winners(self, sPrize):
        """[(winner Q-id, year, roles)] from every "award received" statement for the prize, on the winner or on its maker."""
        sQuery = ("SELECT ?work ?time (GROUP_CONCAT(DISTINCT ?roleLabel; separator='; ') AS ?roles) WHERE { "
                  "{ ?work p:P166 ?st . ?st ps:P166 wd:%s . } UNION { ?maker p:P166 ?st . ?st ps:P166 wd:%s ; pq:P1686 ?work . } "
                  "?st wikibase:rank ?rank . FILTER(?rank != wikibase:DeprecatedRank) "
                  "OPTIONAL { ?st pq:P585 ?time } "
                  "OPTIONAL { ?st pq:P3831|pq:P1552|pq:P2868 ?role . ?role rdfs:label ?roleLabel . FILTER(lang(?roleLabel) = 'en') } "
                  "} GROUP BY ?work ?time" % (sPrize, sPrize))
        return [(qidOf(d.get("work")), yearOf(d.get("time")), d.get("roles", "")) for d in self.rows(sQuery) if qidOf(d.get("work"))]

    def basics(self, lsIds, lsClasses):
        """{Q-id: {label, article, year, isKind, isHuman, isAlbum, creator, creatorLabel, languages}}."""
        dOut = {}
        sClasses = " ".join("wd:" + s for s in lsClasses)
        for lsPart in batches(lsIds):
            sValues = " ".join("wd:" + s for s in lsPart)
            sQuery = ("SELECT ?item ?itemLabel ?article (MIN(?date) AS ?first) (GROUP_CONCAT(DISTINCT ?lang; separator=' ') AS ?langs) "
                      "(SAMPLE(?kind) AS ?isKind) (SAMPLE(?human) AS ?isHuman) (SAMPLE(?album) AS ?isAlbum) (SAMPLE(?creator) AS ?maker) "
                      "(SAMPLE(?creatorLabel) AS ?makerLabel) WHERE { VALUES ?item { %s } "
                      "OPTIONAL { ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . } "
                      "OPTIONAL { ?item wdt:P577 ?date } OPTIONAL { ?item wdt:P364|wdt:P407 ?lang } "
                      "OPTIONAL { VALUES ?cls { %s } ?item wdt:P31/wdt:P279* ?cls . BIND(1 AS ?kind) } "
                      "OPTIONAL { ?item wdt:P31 wd:Q5 . BIND(1 AS ?human) } "
                      "OPTIONAL { ?item wdt:P31/wdt:P279* wd:Q482994 . BIND(1 AS ?album) } "
                      "OPTIONAL { ?item wdt:P170 ?creator . ?creator wdt:P31 wd:Q5 ; rdfs:label ?creatorLabel . FILTER(lang(?creatorLabel) = 'en') } "
                      "SERVICE wikibase:label { bd:serviceParam wikibase:language 'en' . } } "
                      "GROUP BY ?item ?itemLabel ?article" % (sValues, sClasses))
            for d in self.rows(sQuery):
                sId = qidOf(d.get("item"))
                if not sId: continue
                dOut[sId] = {"label": d.get("itemLabel", ""), "article": d.get("article", ""), "year": yearOf(d.get("first")),
                             "isKind": bool(d.get("isKind")), "isHuman": bool(d.get("isHuman")), "isAlbum": bool(d.get("isAlbum")),
                             "creator": qidOf(d.get("maker")), "creatorLabel": d.get("makerLabel", ""),
                             "languages": [qidOf(s) for s in d.get("langs", "").split() if qidOf(s)]}
        return dOut

    def firstLanguage(self, sId):
        """The language listed first on the work's own page (original language of film, else language of work)."""
        dDoc = self.json("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({"action": "wbgetclaims", "entity": sId, "format": "json"}))
        dClaims = dDoc.get("claims", {})
        for sProp in ("P364", "P407"):
            for dClaim in dClaims.get(sProp, []):
                if dClaim.get("rank") == "deprecated": continue
                vValue = dClaim.get("mainsnak", {}).get("datavalue", {}).get("value", {})
                if isinstance(vValue, dict) and vValue.get("id"): return vValue["id"]
        return ""

    def details(self, lsIds, lProps):
        """{Q-id: {field: value}} from the properties named; where two fill one field, the first named wins."""
        dOut = {}
        dByProp = {p: (f, n) for f, p, n in lProps}
        lsOrder = [p for _, p, _ in lProps]
        for lsPart in batches(lsIds):
            sValues = " ".join("wd:" + s for s in lsPart)
            sQuery = ("SELECT ?item ?p ?valueLabel WHERE { VALUES ?item { %s } VALUES ?p { %s } ?item ?p ?value . "
                      "SERVICE wikibase:label { bd:serviceParam wikibase:language 'en' . } }" % (sValues, " ".join("wdt:" + p for p in lsOrder)))
            lRows = sorted(self.rows(sQuery), key=lambda d: lsOrder.index(d.get("p", "").rsplit("/", 1)[-1]) if d.get("p", "").rsplit("/", 1)[-1] in lsOrder else 99)
            for d in lRows:
                sId, sProp = qidOf(d.get("item")), d.get("p", "").rsplit("/", 1)[-1]
                if sProp not in dByProp or not sId: continue
                sField, iMax = dByProp[sProp]
                sValue = d.get("valueLabel", "").strip()
                if not sValue or re.match(r"^Q\d+$", sValue) or re.match(r"^_:", sValue) or sValue.startswith("http"): continue
                if sProp == "P569": sValue = str(yearOf(sValue) or "")
                if sProp == "P2047": sValue = "%s minutes" % re.sub(r"\.0+$", "", sValue)
                if not sValue: continue
                dFields = dOut.setdefault(sId, {})
                if dFields.get("_from_" + sField, sProp) != sProp: continue
                dFields["_from_" + sField] = sProp
                lsHave = dFields.setdefault(sField, [])
                if sValue not in lsHave and len(lsHave) < iMax: lsHave.append(sValue)
        dFinal = {}
        for sId, dFields in dOut.items():
            d = {f: "; ".join(v) for f, v in dFields.items() if not f.startswith("_")}
            if "isbn10" in d:
                if not d.get("isbn"): d["isbn"] = d["isbn10"]
                del d["isbn10"]
            dFinal[sId] = d
        return dFinal


def extend(sDb, dKind, lPrizes, dWinners, lWins, bOffline, oKb):
    """Adds Wikidata's winners and wins and fills empty fields. dWinners is {key: row}; lWins is [row]. Returns a summary."""
    oWd = Wikidata(oKb, bOffline)
    dShared = {}
    for d in lPrizes: dShared[d["article"]] = dShared.get(d["article"], 0) + 1
    lAsk = [d for d in lPrizes if dShared[d["article"]] == 1]
    for d in lPrizes:
        if dShared[d["article"]] > 1: oKb.log("PRIZE NOT ASKED %s: its article, %s, is shared with another prize" % (d["key"], d["article"]))
    dPrizeIds = oWd.prizeIds(sorted({d["article"] for d in lAsk}))
    lsMissing = [d["article"] for d in lAsk if d["article"] not in dPrizeIds]
    for sArticle in lsMissing: oKb.log("PRIZE NOT FOUND on Wikipedia or Wikidata: %s" % sArticle)
    if not dPrizeIds:
        oKb.say("Wikidata gave nothing for %s, so it is built from the source lists alone." % sDb)
        return {}
    # THE SAME WINNER, KNOWN THREE WAYS: by Wikidata id, by its own Wikipedia article, and by its name or title, so a
    # winner ChatGPT recorded without an id is not added a second time.
    dById = {d["wikidata_id"]: k for k, d in dWinners.items() if d.get("wikidata_id")}
    dByArticle = {articleKey(d.get("url")): k for k, d in dWinners.items() if articleKey(d.get("url"))}
    dByName = {}
    for k, d in dWinners.items(): dByName.setdefault(keyOf(d["title"]), k)
    dCandidates, iRoles = {}, 0
    for dPrize in lAsk:
        sPrize = dPrizeIds.get(dPrize["article"])
        if not sPrize: continue
        lFound = oWd.winners(sPrize)
        for sId, iYear, sRoles in lFound:
            if sRoles and reNotWin.search(sRoles):
                iRoles += 1
                oKb.log("NOT A WIN %s for %s: its statement's role is %s" % (sId, dPrize["key"], sRoles))
                continue
            dCandidates.setdefault(sId, []).append((dPrize, iYear))
        oKb.log("PRIZE %s (%s): %s on Wikidata" % (dPrize["key"], sPrize, kbCore.plural(len(lFound), "winner")))
    dBasics = oWd.basics(sorted(dCandidates), dKind["classes"])
    dAdded, dWhy, iWinsAdded = {}, {}, 0

    def leaveOut(sWhy, sText):
        dWhy[sWhy] = dWhy.get(sWhy, 0) + 1
        oKb.log("LEFT OUT " + sText)

    for sCandidate in sorted(dCandidates):
        dBase = dBasics.get(sCandidate) or {}
        sId, sLabel, sWork = sCandidate, dBase.get("label", "?"), ""
        # AN ART PRIZE GIVEN TO A PIECE: the winner here is its artist, and the piece is the win's work.
        if dKind["table"] == "artists" and not dBase.get("isHuman") and dBase.get("creator"):
            sId, sLabel, sWork = dBase["creator"], dBase["creatorLabel"], dBase.get("label", "")
            dBase = dict(dBase, isKind=True, isHuman=True, article="")
        sKey = dById.get(sId) or dByArticle.get(articleKey(dBase.get("article"))) or dByName.get(keyOf(sLabel))
        if not sKey:
            if not dBase.get("isKind"):
                leaveOut("not a " + dKind["one"], "%s (%s): Wikidata does not call it a %s" % (sId, sLabel, dKind["one"]))
                continue
            sBasis = ""
            if dKind["language"]:
                lsLangs = dBase.get("languages", [])
                lsRules = [p.get("english_rule", "") for p, _ in dCandidates[sCandidate]]
                if not lsLangs:
                    if not any(s in ("yes", "presumed") for s in lsRules):
                        leaveOut("no language", "%s (%s): no language on Wikidata, and its prize takes works in any language" % (sId, sLabel))
                        continue
                    sBasis = ("Its prize takes only works written in English; Wikidata lists no language for it." if "yes" in lsRules else
                              "Its prize's winners are in English as a matter of course; Wikidata lists no language for it.")
                elif lsLangs == [sEnglish]:
                    sBasis = "Wikidata lists English as its language."
                elif sEnglish in lsLangs:
                    sFirst = oWd.firstLanguage(sId)
                    if sFirst != sEnglish:
                        leaveOut("English not first", "%s (%s): English is listed, but %s first" % (sId, sLabel, sFirst or "another language"))
                        continue
                    sBasis = "Wikidata lists English first among its languages."
                else:
                    leaveOut("not English", "%s (%s): its languages are %s" % (sId, sLabel, ", ".join(lsLangs)))
                    continue
            sKey = "wd-" + sId
            dWinners[sKey] = {"key": sKey, "wikidata_id": sId, "title": sLabel, "work_year": dBase.get("year") or "", "language_basis": sBasis,
                              "url": dBase.get("article") or "https://www.wikidata.org/wiki/" + sId,
                              "kind": "Album" if dBase.get("isAlbum") else "Song or recording"}
            dById[sId] = sKey
            dByName.setdefault(keyOf(sLabel), sKey)
            dAdded[sKey] = True
        elif not dWinners[sKey].get("wikidata_id"):
            dWinners[sKey]["wikidata_id"] = sId
            dById[sId] = sKey
        for dPrize, iYear in dCandidates[sCandidate]:
            # Already recorded, perhaps under the eligibility year rather than the ceremony's, or with no year.
            if any(w["work_key"] == sKey and w["prize_key"] == dPrize["key"] and (not iYear or not str(w["year"]).isdigit() or abs(int(w["year"]) - iYear) <= 1)
                   for w in lWins):
                continue
            lWins.append({"work_key": sKey, "prize_key": dPrize["key"], "year": iYear or "", "year_label": "", "ceremony_year": "", "work": sWork,
                          "outlet": "", "credits": "", "ceremony_url": "", "url": dPrize["reference_url"], "source": "Wikidata"})
            iWinsAdded += 1
    # DETAILS: an empty field filled from Wikidata, for the winners already in the lists and the new ones alike.
    dDetails = oWd.details(sorted(dById), dKind["props"])
    iFilled = 0
    for sId, sKey in dById.items():
        dRow = dWinners.get(sKey)
        if not dRow: continue
        for sField, sValue in dDetails.get(sId, {}).items():
            if sValue and not str(dRow.get(sField) or "").strip():
                dRow[sField] = sValue
                iFilled += 1
    dSummary = {"prizes found": len(dPrizeIds), "prizes not found": len(lsMissing), "new winners": len(dAdded), "new wins": iWinsAdded,
                "statements with a role left out": iRoles, "fields filled": iFilled, "questions asked": oWd.iAsked}
    dSummary.update({"left out: " + k: v for k, v in dWhy.items()})
    oKb.log("WIKIDATA " + "; ".join("%s %s" % (k, v) for k, v in sorted(dSummary.items())))
    oWd.oCache.save()
    return dSummary


def companions(sDb, dKind):
    """The settings, saved searches and report, the same in all five databases but for the winners' table and words."""
    sTable, sOne, sName = dKind["table"], dKind["one"], dKind["name"]
    lsShown = dKind["look"] + [f for f in ("year", "sport", "medium", "kind") if f in dKind["fields"] and f not in dKind["look"]][:1]
    sTitle = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", sDb)
    sWhat = "English-language %s" % sTable if dKind["language"] else sTable.capitalize()
    return {
        sDb + ".inix": """; %s.inix -- how this database opens, and how each table is heard.
;
; %s. %s that won a prize in %s: a win only, never a nomination, a shortlist, a runner-up or a best-seller list.
; The window opens on %s, by %s. The question mark reads a %s's wins; Control+Shift+H shows the same as a web page.
; Alt+Right goes to its wins, and from a win to its prize; Alt+Left comes back. Control+Shift+U opens the %s's
; Wikipedia article, or a prize's official list. The five award databases -- ArtAwards, BookAwards, FilmAwards,
; MusicAwards and SportsAwards -- have the same tables, saved searches and report.
;
; scripts\\makeAwards in DbDo's development folder builds this database and writes this file.

[Database]
; A REFERENCE DATABASE: rebuilt from its lists, so the copy DbDo opens follows each newer build.
FollowTemplate = yes

InitialTable = %s

[Table:%s]

SelectFields = %s
OrderFields = %s

[Table:wins]

SelectFields = %s, prize, year
OrderFields = year DESC, prize

[Table:prizes]

SelectFields = name, ceremony
OrderFields = name
""" % (sDb, sTitle, sWhat, dKind["field"], sTable, sName, sOne, sOne, sTable, sTable, ", ".join(lsShown), sName, sName),
        "report.inix": """; Report definitions for %s. Run them with Run Report (Alt+Shift+R).

FileTask = report

; Every win, newest first.
[wins_by_year]
@table = wins
@sort = year DESC, prize, %s
header = \"\"\"
# %s, newest first
\"\"\"
detail = \"\"\"
## $%s

$prize, $year

$credits
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "win" : "wins" }}.**
\"\"\"
""" % (sDb, sName, sTitle, sName),
        "Wins-by-Year.sql": """-- Wins-by-Year.sql -- every win, newest first.

SELECT year, prize, %s, credits
FROM wins
ORDER BY year DESC, prize, %s;
""" % (sName, sName),
        "Multiple-Wins.sql": """-- Multiple-Wins.sql -- the %s that won more than once here, most wins first.

SELECT t.%s, count(*) AS wins, group_concat(n.prize || ' ' || coalesce(n.year, ''), '; ') AS prizes
FROM %s t
JOIN maps m ON m.tbl1 = '%s' AND m.prime1 = t.prime AND m.kind = 'won' AND m.tbl2 = 'wins'
JOIN wins n ON n.prime = m.prime2
GROUP BY t.%s
HAVING count(*) > 1
ORDER BY wins DESC, t.%s;
""" % (sTable, sName, sTable, sTable, dKind["id"], sName),
        "Prize-Counts.sql": """-- Prize-Counts.sql -- each prize, with how many of its wins are here and the years they span.

SELECT prize, count(*) AS wins, min(year) AS first, max(year) AS last
FROM wins
GROUP BY prize
ORDER BY prize;
""",
        "Find-%s.sql" % sOne.capitalize(): """-- Find-%s.sql -- %s whose words mention %s, best match first.
-- Change the word after MATCH to search for another.

SELECT t.%s
FROM %s_fts JOIN %s t ON t.%s = %s_fts.rowid
WHERE %s_fts MATCH '%s'
ORDER BY rank;
""" % (sOne.capitalize(), sTable, dKind["sample"], ", t.".join(dKind["look"]), sTable, sTable, dKind["id"], sTable, sTable, dKind["sample"]),
        "Recent-Wins.dbdo": """; Recent-Wins.dbdo -- the wins of 2020 and later.

table = wins
where = year >= 2020
order = year DESC, prize, %s
""" % sName,
    }


def build(sDb, oKb, bOffline):
    dKind = dKinds[sDb]
    sTable, sId, sOne, sName = dKind["table"], dKind["id"], dKind["one"], dKind["name"]
    sSource = os.path.join(sAwards, sDb)
    lPrizes = readTsv(os.path.join(sSource, "prizes.tsv"))
    dWinners = {d["key"]: d for d in readTsv(os.path.join(sSource, sTable + ".tsv"))}
    lWins = readTsv(os.path.join(sSource, "wins.tsv"))
    for d in lWins: d["source"] = d.get("source") or "Wikipedia"
    oKb.log("SOURCES %s, %s, %s" % (kbCore.plural(len(lPrizes), "prize"), kbCore.plural(len(dWinners), sOne), kbCore.plural(len(lWins), "win")))
    dSummary = extend(sDb, dKind, lPrizes, dWinners, lWins, bOffline, oKb) if not bOffline else {}
    dPrizes = {d["key"]: d for d in lPrizes}
    lWins = [d for d in lWins if d["work_key"] in dWinners and d["prize_key"] in dPrizes]
    setWinning = {d["work_key"] for d in lWins}
    lsNoWin = [dWinners[k]["title"] for k in dWinners if k not in setWinning]
    if lsNoWin: oKb.log("NO WIN, left out: " + "; ".join(lsNoWin))
    oDb = oKb.newDatabase()
    lsWinFields = [sName, "prize", "year", "year_label", "ceremony_year"] + dKind["winsExtra"] + ["credits", "source", "ceremony_url"]
    oKb.table(oDb, sTable, sId, dKind["fields"], dKind["look"], dKind["prime"], dTypes, ["year"] if "year" in dKind["fields"] else [])
    oKb.table(oDb, "wins", "win_id", lsWinFields, [sName, "prize", "year"], [sName, "prize", "year"], dTypes, ["year"])
    oKb.table(oDb, "prizes", "prize_id", ["name", "ceremony", "category", "presenter", "english_rule", "scope", "reference_url"], ["name"], ["name"], dTypes)

    def insert(sInto, dValues):
        dValues = {k: v for k, v in dValues.items() if v not in ("", None)}
        return oDb.execute('INSERT INTO "%s" (%s) VALUES (%s) RETURNING prime' % (
            sInto, ", ".join('"%s"' % k for k in dValues), ", ".join("?" for _ in dValues)), list(dValues.values())).fetchone()[0]

    dWinsOf, dCount = {}, {}
    for d in lWins:
        dWinsOf.setdefault(d["work_key"], []).append(d)
        dCount[d["prize_key"]] = dCount.get(d["prize_key"], 0) + 1
    dPrizePrime = {}
    for d in sorted(lPrizes, key=lambda d: d["name"].lower()):
        if not dCount.get(d["key"]): continue
        lYears = sorted(int(w["year"]) for w in lWins if w["prize_key"] == d["key"] and str(w["year"]).isdigit())
        sNotes = "%s, presented by %s. %s here%s." % (d["name"], d["presenter"], kbCore.plural(dCount[d["key"]], "win"),
                 (", %d to %d" % (lYears[0], lYears[-1])) if lYears else "")
        if d["scope"]: sNotes += "\n\n" + d["scope"]
        dPrizePrime[d["key"]] = insert("prizes", {"name": d["name"], "ceremony": d["ceremony"], "category": d["category"], "presenter": d["presenter"],
                                                   "english_rule": dRules.get(d["english_rule"], dRules["no"]), "scope": d["scope"],
                                                   "reference_url": d["reference_url"], "url": d["url"] or d["reference_url"], "notes": sNotes,
                                                   "tags": "\n".join(dict.fromkeys((d["ceremony"], d["presenter"])))})
    for sKey, d in sorted(dWinners.items(), key=lambda kv: kv[1]["title"].lower()):
        lMine = sorted(dWinsOf.get(sKey, []), key=lambda w: (str(w["year"]), dPrizes[w["prize_key"]]["name"]))
        if not lMine: continue
        dValues = {f: tidy(d.get(f)) for f in dKind["fields"] if f not in ("year", "born", "wikidata", "name")}
        dValues[sName] = tidy(d["title"])
        if "year" in dKind["fields"]: dValues["year"] = yearOf(d.get("work_year")) or yearOf(d.get("published")) or yearOf(d.get("released"))
        if "born" in dKind["fields"]: dValues["born"] = yearOf(d.get("born"))
        dValues["wikidata"] = ("https://www.wikidata.org/wiki/" + d["wikidata_id"]) if d.get("wikidata_id") else ""
        for w in lMine: w["credits"] = credits(w.get("credits"), [dValues.get(f) for f in (sName, "sport", "artist")])
        lsNotes = ["## Wins", ""]
        for w in lMine:
            dPrize = dPrizes[w["prize_key"]]
            sExtra = "; ".join(s for s in (w.get("work"), w.get("outlet"), w.get("credits")) if s)
            lsNotes.append("- %s: [%s](%s)%s" % (w["year"] or "Undated", dPrize["name"], dPrize["reference_url"], (", " + sExtra) if sExtra else ""))
        if dKind["language"]:
            lsNotes += ["", "## Language", "", d.get("language_basis") or "Its prize's winners are in English as a matter of course."]
            if d.get("language_url") and d.get("language_url") != d.get("url"): lsNotes.append("[Evidence](%s)" % d["language_url"])
        lsTags = [dPrizes[w["prize_key"]]["name"] for w in lMine]
        if dValues.get("year"): lsTags.append("%d0s" % (dValues["year"] // 10))
        for sField in ("genre", "sport", "medium", "kind"):
            lsTags += [s.strip() for s in (dValues.get(sField) or "").split(";") if s.strip()][:3]
        dValues.update({"url": d.get("url") or "", "notes": "\n".join(lsNotes), "tags": "\n".join(dict.fromkeys(lsTags))})
        try:
            sPrime = insert(sTable, dValues)
        except Exception as oError:
            oKb.log("TWIN %s %s: %s" % (sOne, d["title"], oError))
            continue
        for w in lMine:
            dPrize = dPrizes[w["prize_key"]]
            iYear = int(w["year"]) if str(w["year"]).isdigit() else None
            sLabel = w.get("year_label") or ""
            dWin = {sName: dValues[sName], "prize": dPrize["name"], "year": iYear, "year_label": sLabel if sLabel != str(iYear) else "",
                    "ceremony_year": int(w["ceremony_year"]) if str(w.get("ceremony_year") or "").isdigit() else None,
                    "credits": w.get("credits") or "", "source": w.get("source") or "Wikipedia", "ceremony_url": w.get("ceremony_url") or "",
                    "url": w.get("url") or dPrize["reference_url"],
                    "notes": "%s won the %s%s%s.%s" % (dValues[sName], dPrize["name"], (" for %s" % w["work"]) if w.get("work") else "",
                             (" in %d" % iYear) if iYear else "", (" The winners' list gives the year as %s." % sLabel) if sLabel and sLabel != str(iYear) else ""),
                    "tags": "\n".join(dict.fromkeys((dPrize["ceremony"], dPrize["category"], w.get("source") or "Wikipedia")))}
            for sField in dKind["winsExtra"]: dWin[sField] = w.get(sField) or ""
            try:
                sWin = insert("wins", dWin)
            except Exception as oError:
                oKb.log("WIN TWIN %s, %s, %s: %s" % (dValues[sName], dPrize["name"], iYear, oError))
                continue
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES (?, ?, 'won', 'wins', ?)", (sTable, sPrime, sWin))
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES ('wins', ?, 'prize', 'prizes', ?)", (sWin, dPrizePrime[w["prize_key"]]))
    # GATES: every winner has a win, and every win a winner and a prize.
    lsBare = [r[0] for r in oDb.execute('SELECT "%s" FROM "%s" t WHERE NOT EXISTS (SELECT 1 FROM maps m WHERE m.tbl1 = ? AND m.prime1 = t.prime AND m.kind = \'won\')' % (sName, sTable), (sTable,))]
    if lsBare: raise ValueError("a %s has no win: %s" % (sOne, "; ".join(lsBare[:10])))
    iLoose = oDb.execute("SELECT count(*) FROM wins w WHERE NOT EXISTS (SELECT 1 FROM maps m WHERE m.tbl1 = 'wins' AND m.prime1 = w.prime AND m.kind = 'prize')").fetchone()[0]
    if iLoose: raise ValueError("%s no prize" % kbCore.plural(iLoose, "win has", "wins have"))
    sWhat = "English-language %s" % sTable if dKind["language"] else sTable.capitalize()
    dDescriptions = {
        ("*", ""): "%s that won a prize in %s: a win only, never a nomination, a shortlist, a runner-up or a best-seller list. Start in %s." % (sWhat, dKind["field"], sTable),
        (sTable, ""): "One %s a record, by %s. The question mark reads its wins; Alt+Right goes to them; Control+Shift+U opens its Wikipedia article." % (sOne, sName),
        ("wins", ""): "One win a record: the %s, the prize and the year. Alt+Right goes to the prize." % sOne,
        ("prizes", ""): "The prizes, each with who presents it, what it covers and how English is decided. Control+Shift+U opens its official list.",
        (sTable, sName): "The %s's %s." % (sOne, sName),
        (sTable, "wikidata"): "Its Wikidata page, where its facts are kept.",
        ("wins", sName): "The winning %s's %s." % (sOne, sName),
        ("wins", "prize"): "The prize it won. F4 lists them.",
        ("wins", "year"): "The year of the prize, as its winners' list gives it; for a film, often the year it was released.",
        ("wins", "year_label"): "The winners' list's own label for that year, when it says more, such as a season or a ceremony number.",
        ("wins", "ceremony_year"): "The year the ceremony was held, where it differs.",
        ("wins", "credits"): "Who or what the winners' list credits besides the winner: producers, a team, a position.",
        ("wins", "source"): "Where the win was read: Wikipedia's winners list, or Wikidata. F4 lists them.",
        ("wins", "ceremony_url"): "The ceremony's own page.",
        ("prizes", "name"): "The prize's full name.",
        ("prizes", "ceremony"): "The awards it belongs to. F4 lists them.",
        ("prizes", "category"): "Its category within those awards.",
        ("prizes", "presenter"): "Who presents it. F4 lists them.",
        ("prizes", "english_rule"): "How a winner is known to be in English: by the prize's rules, by its field's custom, or by the work's own records.",
        ("prizes", "scope"): "What the prize covers.",
        ("prizes", "reference_url"): "Wikipedia's list of its winners.",
    }
    dMore = {"year": "The year it was first released or published.", "language_basis": "How its original language is known to be English.",
             "lookup_url": "Another catalog's page for it, such as IMDb, Open Library or MusicBrainz.", "director": "Who directed it.",
             "starring": "Its leading cast, as its credits list them.", "us_rating": "Its rating in the United States.", "author": "Who wrote it.",
             "published": "When and where it was first published, as its records give it.", "artist": "Who recorded it.",
             "kind": "Album, or song or recording. F4 lists them.", "writers": "Who wrote the song.", "sport": "The sport. F4 lists them.",
             "born": "The year of birth.", "position": "The position played.",
             "medium": "What the artist works in: painting, sculpture, craft, photography, illustration or architecture.",
             "country": "The country, as the records give it.", "genre": "The genre."}
    for sField, sText in dMore.items():
        if sField in dKind["fields"]: dDescriptions[(sTable, sField)] = sText
    if "work" in dKind["winsExtra"]:
        dDescriptions.update({("wins", "work"): "The winning piece, where the prize names one.", ("wins", "outlet"): "Where a winning photograph or cartoon ran."})
    oKb.describe(oDb, dDescriptions)
    lPicks = [("wins", ["prize", "source"]), ("prizes", ["ceremony", "presenter"]), (sTable, [f for f in ("kind", "sport") if f in dKind["fields"]])]
    for sInto, lsFields in lPicks:
        for sField in lsFields:
            lsValues = sorted({r[0] for r in oDb.execute('SELECT "%s" FROM "%s" WHERE coalesce("%s", \'\') <> \'\'' % (sField, sInto, sField))}, key=str.lower)
            for iOrdinal, sValue in enumerate(lsValues, 1):
                oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal) VALUES ('makeAwards', ?, ?, ?, ?)", (sInto, sField, sValue, iOrdinal))
    for iOrdinal, (sMapKind, sText) in enumerate(sorted({"prize": "The prize a win is of.", "won": "A win of this %s." % sOne}.items()), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeAwards', 'maps', 'kind', ?, ?, ?)", (sMapKind, iOrdinal, sText))
    oKb.facts(oDb, {
        "license": "CC BY-SA 4.0",
        "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
        "notice": ("%s, made for Jamal Mazrui: facts about prize winners from Wikipedia, shared under CC BY-SA 4.0, and from Wikidata, "
                   "which is public domain. Each record links the page its facts come from. It holds no works, pictures, recordings, "
                   "synopses or reviews." % sDb),
        "source": "Wikipedia's lists of prize winners and Wikidata, first gathered by ChatGPT for Jamal Mazrui",
        "sourceUrl": "https://www.wikidata.org/",
    })
    lsIndex = [f for f in [sName, "director", "author", "artist", "starring", "writer", "sport", "medium"] if f in dKind["fields"]] + ["notes", "tags"]
    sRank = "bm25(%s)" % ", ".join(["10.0"] + ["4.0"] * (len(lsIndex) - 3) + ["1.0", "2.0"])
    oKb.index(oDb, sTable, sId, lsIndex, sRank, [dKind["sample"], "\"%s\"" % lPrizes[0]["category"].lower().replace('"', "")], dKind["look"])
    oDb.commit()
    dCompanions = companions(sDb, dKind)
    # A RETIRED COMPANION GOES (4 December 2026): Award-Counts.sql became Prize-Counts.sql when the awards table became
    # prizes, and the old file would fail the template check and be packed into the database. This script owns these
    # folders, so a saved search, script or settings file it no longer writes is deleted.
    for sFile in sorted(os.listdir(oKb.sTemplate)):
        if sFile.lower().endswith((".sql", ".dbdo", ".inix")) and sFile not in dCompanions:
            os.remove(os.path.join(oKb.sTemplate, sFile))
            oKb.log("RETIRED %s" % sFile)
    for sFile, sText in sorted(dCompanions.items()):
        if sFile.endswith(".sql") and not oDb.execute("\n".join(s for s in sText.splitlines() if not s.startswith("--"))).fetchall():
            raise ValueError("the saved search %s finds nothing in the new database" % sFile)
        io.open(os.path.join(oKb.sTemplate, sFile), "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    iWinners = oDb.execute('SELECT count(*) FROM "%s"' % sTable).fetchone()[0]
    iWins = oDb.execute("SELECT count(*) FROM wins").fetchone()[0]
    iPrizes = oDb.execute("SELECT count(*) FROM prizes").fetchone()[0]
    if dSummary:
        oKb.say("%s: Wikidata added %s and %s, and filled %s." % (sDb, kbCore.plural(dSummary.get("new winners", 0), sOne),
                kbCore.plural(dSummary.get("new wins", 0), "win"), kbCore.plural(dSummary.get("fields filled", 0), "empty field")))
    return oKb.finish(oDb, "%s, %s of %s" % (kbCore.plural(iWinners, sOne), kbCore.plural(iWins, "win"), kbCore.plural(iPrizes, "prize")))


def due(oKb, sDb, lsFlags):
    """Due when the lists or this script changed, or Wikidata's answers are older than the refresh."""
    if oKb.isDue([os.path.join(sHere, "homerWiki.py")]): return True
    if "--offline" in lsFlags: return False
    try: sLast = io.open(os.path.join(sCache, sDb + "-checked.txt"), encoding="utf-8").read().strip()
    except OSError: return True
    return sLast < (datetime.date.today() - datetime.timedelta(days=iRefreshDays)).isoformat()


def main(lsArgs):
    lsFlags = [s.lower() for s in lsArgs if s.startswith("-")]
    dByLower = {s.lower(): s for s in lsDatabases}
    lsNames = [dByLower.get(s.lower(), s) for s in lsArgs if not s.startswith("-")]
    lsUnknown = [s for s in lsFlags if s not in ("--due", "--offline")] + [s for s in lsNames if s not in lsDatabases]
    if lsUnknown:
        print("makeAwards does not know %s. It takes --due, --offline, and %s." % (", ".join(lsUnknown), ", ".join(lsDatabases)))
        return 1
    iCode = 0
    for sDb in lsNames or lsDatabases:
        oKb = kbCore.Builder(sDb, "Awards", __file__)
        sSource = os.path.join(sAwards, sDb)
        oKb.lsSources = [os.path.join(sSource, s) for s in sorted(os.listdir(sSource))] if os.path.isdir(sSource) else []
        if "--due" in lsFlags and not due(oKb, sDb, lsFlags):
            print("%s.db is current." % sDb)
            continue
        oKb.startLog()
        try:
            iCode = max(iCode, build(sDb, oKb, "--offline" in lsFlags))
            if "--offline" not in lsFlags:
                os.makedirs(sCache, exist_ok=True)
                io.open(os.path.join(sCache, sDb + "-checked.txt"), "w", encoding="utf-8").write(datetime.date.today().isoformat())
        except Exception as oError:
            oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
            oKb.say("%s.db was not built: %s" % (sDb, oError))
            iCode = 1
    return iCode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
