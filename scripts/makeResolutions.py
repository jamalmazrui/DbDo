r"""makeResolutions.py -- builds two public knowledge bases of convention resolutions, one schema for both:
templates\ACBResolutions\ACBResolutions.db, the American Council of the Blind's, and
templates\NFBResolutions\NFBResolutions.db, the National Federation of the Blind's, each searched by full text.

    scripts\makeResolutions                builds both
    scripts\makeResolutions --org acb      builds one (acb or nfb)
    scripts\makeResolutions --due          builds each only when it is due (the build runs this)
    scripts\makeResolutions --offline      builds from the pages already kept, asking the sites for nothing
    scripts\makeResolutions --refresh      asks the sites again about every year's page, however old

WHY (8 December 2026, Jamal: "add two, optional public databases: ACBResolutions.db and NFBResolutions.db. Since
resolutions are intended as public documents, I approve them now being in a public database. Decide on the best schema
and use a consistent one for both organizations. Search BrailleForum.db and BrailleMonitor.db for the text of
resolutions, as well as the respective acb.org and nfb.org websites. This should be an FTS db.").

ONE SCHEMA FOR BOTH (decided 8 December 2026). A resolution is the unit both organizations publish: a number such as
2025-07, a title, the WHEREAS clauses and the RESOLVED clauses, adopted (or not) at one convention. So both databases
have the same four tables and the same kinds of link:
    resolutions   one row a resolution: number, year, sequence, title, status, action, adopted_on, place, summary,
                  topics, body (the full text, Markdown), words, source; url goes to the page it came from
    conventions   one row a year: its place, its first date, how many resolutions it considered and adopted
    topics        a fixed list of subjects, such as Braille, Employment and Transportation, each with a sentence
    articles      the magazine articles that print or discuss a year's resolutions: title, writer, date, magazine,
                  words and link -- never their text, since commentary is not a resolution
and the maps:
    resolutions about topics          the subjects a resolution's title and resolved clauses name
    resolutions cites resolutions     a resolution that names an earlier one by number
    resolutions printed_in articles   the magazine article a resolution's text was also found in
    articles discusses resolutions    an article that names a resolution by number
    conventions considered resolutions  the convention that voted on it
Why not separate tables for WHEREAS and RESOLVED clauses: the clauses read best together, the full-text index finds a
phrase in either, and the summary and action fields already give the resolved part its own handle.

WHERE THE TEXT COMES FROM, BEST FIRST:
    1. The organization's own pages. acb.org/resolutions links each year's page (2024 on) and its archive lists the
       older ones, page after page; nfb.org/resolutions links each year's page back to about 1993. Each page holds the
       year's resolutions under headings "Resolution 2025-07" (ACB, with the title in the next heading) or
       "RESOLUTION 2025-07 Regarding ..." (NFB), with a table of contents first, and ACB's "Summary of ... Resolutions",
       whose sentences ("Resolution 2015-19 commends ...") become the summary field.
    2. The magazines, when BrailleForum.db or BrailleMonitor.db is on this computer (templates\BrailleForum and
       templates\BrailleMonitor, built by makeBrailleForum and makeBrailleMonitor). An article whose text holds a
       resolved clause of the organization, under numbered headings, supplies any resolution the site lacks -- the
       Monitor's August/September issues print every year's resolutions, back before the site's pages begin. An
       article whose title names resolutions is listed in articles, whatever it supplied, with its link.
Nothing is inferred: a resolution is a numbered heading followed by a resolved clause, and one without a resolved
clause is never made a row. The status is adopted unless the page or magazine says the resolution failed, was
withdrawn, referred or tabled.

TEST AND LEARN. The log names every year page found (YEARPAGE), every resolution read and from where (RESOLUTION),
every link that mentions resolutions but was not used (LINKKIND), every magazine article read (ARTICLE), the dates and
places that could not be parsed (UNPARSED), and the years in which a number is missing from the sequence (GAPS), so the
next cycle can learn what this one missed. The console gets a line for each year page and a heartbeat.

RESPECTFUL FETCHING. The kit's homerFetch asks a site at most once a second, keeps every page in data\<Name>, and asks
"has it changed?" only of the last two years' pages unless --refresh; older years' pages do not change.

THE LOG is logs\DbDo-makeACBResolutions-<stamp>.log and logs\DbDo-makeNFBResolutions-<stamp>.log. Exit code 0 when
every database asked for was built or was current, 1 when one could not be built.
"""

import collections, datetime, html, io, os, re, sqlite3, sys, traceback, urllib.parse

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore
import homerFetch
import makeBrailleForum as magazine

sVersion = "1 (8 December 2026)"
iTrustYears = 2           # a year page older than this many years is read from the cache without asking, unless --refresh
iMaxArchivePages = 12     # acb.org's archive of resolutions, page after page
nDelay = 1.0
sUserAgent = "DbDo makeResolutions/1 (+https://github.com/JamalMazrui/DbDo; a searchable database of convention resolutions)"

dOrgs = {
    "acb": {
        "name": "ACBResolutions", "org": "American Council of the Blind", "short": "ACB", "site": "acb.org",
        "magazine": "BrailleForum", "magazineTitle": "Braille Forum",
        "entries": ["https://www.acb.org/resolutions"],
        "archive": "https://www.acb.org/archive?field_archive_category_target_id=38",
        # The year pages found by searching on 8 December 2026, in case a listing page changes.
        "seeds": {2026: "https://www.acb.org/2026-resolutions", 2025: "https://www.acb.org/2025-resolutions",
                  2024: "https://www.acb.org/2024-resolutions", 2023: "https://www.acb.org/2023-resolutions",
                  2022: "https://www.acb.org/2022-resolutions", 2021: "https://www.acb.org/2021-resolutions",
                  2020: "https://www.acb.org/2020-resolutions", 2019: "https://www.acb.org/resolutions2019",
                  2018: "https://www.acb.org/resolutions2018", 2017: "https://www.acb.org/resolutions2017",
                  2016: "https://www.acb.org/resolutions2016", 2015: "https://www.acb.org/2015-resolutions",
                  2014: "https://www.acb.org/2014-resolutions", 2008: "https://www.acb.org/node/5604",
                  2006: "https://www.acb.org/node/6459", 2005: "https://www.acb.org/node/4705",
                  2004: "https://www.acb.org/node/5694", 2000: "https://www.acb.org/node/4487"},
        "resolved": r"resolved,?\s+(?:by|that)\s+(?:the\s+)?american council of the blind",
        "url": "https://www.acb.org/resolutions",
    },
    "nfb": {
        "name": "NFBResolutions", "org": "National Federation of the Blind", "short": "NFB", "site": "nfb.org",
        "magazine": "BrailleMonitor", "magazineTitle": "Braille Monitor",
        "entries": ["https://nfb.org/resolutions", "https://nfb.org/resources/resolutions"],
        "archive": "",
        "seeds": {2026: "https://nfb.org/node/16560", 2025: "https://nfb.org/node/16246", 2024: "https://nfb.org/node/15858",
                  2023: "https://nfb.org/node/15471", 2021: "https://nfb.org/node/14773", 2020: "https://nfb.org/node/14378",
                  2019: "https://nfb.org/node/11452", 2018: "https://nfb.org/node/3879", 2016: "https://nfb.org/node/3877",
                  2015: "https://nfb.org/node/3876", 2010: "https://nfb.org/node/6402"},
        "resolved": r"resolved\s+by\s+the\s+national federation of the blind",
        "url": "https://nfb.org/resolutions",
    },
}

lsResolutionFields = ["number", "year", "sequence", "title", "status", "action", "adopted_on", "place", "summary", "topics", "body", "words", "source"]
lsConventionFields = ["year", "place", "convention_date", "resolutions", "adopted", "not_adopted", "words"]
lsTopicFields = ["name", "description", "resolutions"]
lsArticleFields = ["title", "writer", "published", "magazine", "year", "resolutions", "words"]
dTypes = {"action": "TEXTLINE", "adopted": "INTEGER", "adopted_on": "TEXTDATE", "body": "TEXTMARKDOWN", "convention_date": "TEXTDATE",
          "description": "TEXTMEMO", "magazine": "TEXTLINE", "name": "TEXTLINE", "not_adopted": "INTEGER", "number": "TEXTLINE",
          "place": "TEXTLINE", "published": "TEXTLINE", "resolutions": "INTEGER", "sequence": "INTEGER", "source": "TEXTLINE",
          "status": "TEXTLINE", "summary": "TEXTMEMO", "title": "TEXTLINE", "topics": "TEXTLINE", "words": "INTEGER",
          "writer": "TEXTLINE", "year": "INTEGER"}

# THE TOPICS: a fixed list, each matched by words in a resolution's title and resolved clauses, in alphabetical order.
lTopics = [
    ("Audio description", "Narration of visual detail in films, television, theater and video.", r"audio[- ]descri|described (?:video|movie|film)"),
    ("Braille", "Braille literacy, production, signage and devices.", r"\bbraille"),
    ("Civil rights and the law", "The ADA, Section 504 and 508, courts, enforcement and discrimination.",
     r"americans with disabilities act|\bada\b|civil rights?|discriminat|section 50[48]|department of justice|\bcourt\b|lawsuit|litigation"),
    ("Commendations and thanks", "Resolutions that commend, thank, honor or remember people and groups.",
     r"\bcommend|\bthank|appreciation|congratulat|\bhonor|in memory|memorial|\bgratitude"),
    ("DeafBlind people", "Services and access for people who are DeafBlind.", r"deaf-?blind"),
    ("Education", "Schools, students, teachers, colleges and testing.", r"educat|\bschools?\b|\bstudents?\b|teacher|universit|college|\bidea\b|\btest(?:s|ing)\b"),
    ("Employment", "Jobs, wages, AbilityOne, vocational training and the workplace.", r"employ|\bjobs?\b|\bwages?\b|abilityone|randolph-sheppard|vending|workforce|workplace|\bcareer"),
    ("Guide dogs and canes", "Guide dogs, service animals, white canes and travel skills.", r"guide dog|dog guide|service animal|white cane|\bcanes?\b|orientation and mobility"),
    ("Health care", "Medicare, Medicaid, medical devices, prescriptions and health services.",
     r"health|medic(?:al|are|aid|ation)|insulin|glucose|pharmac|prescription|hospital|telehealth|diabet"),
    ("Legislation and government", "Bills in Congress, federal agencies and their budgets.",
     r"congress|\bsenat|\brepresentatives?\b|legislat|\bh\.\s?r\.\s?\d|\bbills?\b|federal (?:agenc|government|budget)|appropriation"),
    ("Libraries and reading", "The National Library Service, talking books, reading and copyright.",
     r"librar|\bnls\b|talking book|national library service|marrakesh|copyright|\breading\b|print disabilit|\bbooks?\b"),
    ("Older people", "Seniors and people who lose sight later in life.", r"\bseniors?\b|older (?:adults?|americans?|people|individuals|blind)|\baging\b|elderly"),
    ("Organization", "The organization's own affairs: affiliates, conventions, governance and members.",
     r"\baffiliates?\b|constitution|bylaws?|board of directors|membership|convention host|host committee"),
    ("Parents and children", "Blind parents, blind children and their families.", r"\bparent|\bchild|\bkids?\b|\byouth|infant|famil(?:y|ies)"),
    ("Print and information access", "Labels, signs, currency, forms, documents and other print.",
     r"\blabel|signage|\bsigns?\b|currency|paper money|\bforms?\b|\bprint\b|documents?\b|large print|\bpdf"),
    ("Rehabilitation", "Vocational rehabilitation, training centers and blindness services.", r"rehabilit|training cent|blindness services|independent living|\brsa\b"),
    ("Social Security and benefits", "Social Security, SSI, SSDI and other public benefits.", r"social security|\bssi\b|\bssdi\b|\bbenefits?\b|\bsnap\b"),
    ("Technology", "Websites, apps, software, devices and their accessibility.",
     r"technolog|software|\bapps?\b|application|website|\bweb\b|internet|digital|computer|smartphone|\bdevices?\b|kiosk|touch ?screen|artificial intelligence|\bai\b|screen reader"),
    ("Transportation", "Transit, ride sharing, air travel, pedestrian safety and vehicles.",
     r"transport|transit|\buber\b|\blyft\b|airline|air carrier|\bair travel|paratransit|pedestrian|vehicle|traffic|\bdriv(?:er|ing)\b|\bbus(?:es)?\b|\btrains?\b"),
    ("Voting", "Voting, ballots and elections.", r"\bvot(?:e|es|ing|er|ers)\b|ballot|election"),
]
sOtherTopic = "Other"

# THE ACTION: the first verb of the first resolved clause, after "that this organization" or the like.
dActions = {"call": "call upon", "calls": "call upon", "urge": "urge", "urges": "urge", "demand": "demand", "demands": "demand",
            "commend": "commend", "commends": "commend", "condemn": "condemn", "condemns": "condemn", "deplore": "deplore",
            "support": "support", "supports": "support", "oppose": "oppose", "opposes": "oppose", "thank": "thank",
            "thanks": "thank", "direct": "direct", "directs": "direct", "request": "request", "requests": "request",
            "express": "express", "expresses": "express", "reaffirm": "reaffirm", "reaffirms": "reaffirm", "work": "work with",
            "encourage": "encourage", "encourages": "encourage", "recognize": "recognize", "recognizes": "recognize",
            "endorse": "endorse", "endorses": "endorse", "instruct": "instruct", "instructs": "instruct", "insist": "insist",
            "join": "join", "honor": "honor", "congratulate": "congratulate", "strongly": "", "hereby": "", "continue": "continue",
            "seek": "seek", "advocate": "advocate", "pursue": "pursue", "establish": "establish", "require": "require",
            "affirm": "reaffirm", "applaud": "commend", "applauds": "commend", "make": "make"}

dStatuses = {"adopted": "Adopted by the convention.", "failed": "Considered by the convention and not adopted.",
             "referred": "Referred to the board or a committee for further consideration.",
             "tabled": "Set aside by the convention.", "withdrawn": "Withdrawn by its sponsor."}
dSources = {"website": "The organization's own page for the year's resolutions.",
            "magazine": "The organization's magazine, when its site has no page for that resolution."}
dKinds = {"about": "A subject the resolution's title or resolved clauses name.",
          "cites": "An earlier resolution this one names by its number.",
          "considered": "The resolution, considered at that year's convention.",
          "discusses": "A resolution the article names by its number.",
          "printed_in": "The magazine article the resolution's text was also found in."}

dOrdinals = {}
for iAt, sWord in enumerate(["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh",
                             "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth", "eighteenth", "nineteenth",
                             "twentieth"], 1):
    dOrdinals[sWord] = iAt
for iAt, sWord in enumerate(["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth"], 1):
    dOrdinals["twenty-" + sWord] = 20 + iAt
    dOrdinals["twenty " + sWord] = 20 + iAt
dOrdinals.update({"thirtieth": 30, "thirty-first": 31, "thirty first": 31})
dMonths = {s: i for i, s in enumerate(["january", "february", "march", "april", "may", "june", "july", "august", "september",
                                        "october", "november", "december"], 1)}
dMonthNames = {i: s.capitalize() for s, i in dMonths.items()}

oHeading = re.compile(r"^\s*resolution\s+((?:19|20)?\d{2})\s*[-‐‑‒–—]\s*(\d{1,3})\b\s*[:.\-–—]*\s*(.*)$", re.I | re.S)
oMention = re.compile(r"\bresolutions?\s+((?:19|20)?\d{2})\s*[-‐‑‒–—]\s*(\d{1,3})\b", re.I)
oStatusNote = re.compile(r"^was\b.*?\b(failed|withdrawn|referred|tabled|defeated)\b", re.I | re.S)
oJunk = re.compile(r"^(?:return to (?:the )?table of contents|back to top|top of page|\(?back\)?|\(?contents\)?|\(?next\)?|"
                   r"table of contents|quick links|choose a link below.*|signature|skip to main content)\.?$", re.I)


def fullYear(sYear):
    """A four-digit year from a resolution number's year, which older ones give in two digits (93-01)."""
    iYear = int(sYear)
    if iYear >= 100: return iYear
    return 1900 + iYear if iYear >= 40 else 2000 + iYear


def numberOf(sYear, sSequence):
    """The resolution's number as both organizations write it now: 2025-07."""
    return "%d-%02d" % (fullYear(sYear), int(sSequence))


def wordCount(sText):
    return len(re.findall(r"\w+", sText or ""))


def clean(sText):
    return re.sub(r"\s+", " ", (sText or "").replace(" ", " ")).strip()


def mainHtml(sHtml):
    """The page's main content when it marks one, else the whole page."""
    oMain = re.search(r"<main\b.*?</main>", sHtml, re.I | re.S)
    if oMain: return oMain.group(0)
    oAt = re.search(r'id="main-content"', sHtml, re.I)
    return sHtml[oAt.start():] if oAt else sHtml


def paragraphsOf(sText):
    """The paragraphs of plain text, each on one line, the empty and the page's furniture left out."""
    lsParagraphs = []
    for sBlock in re.split(r"\n\s*\n", sText.replace("\r\n", "\n")):
        for sLine in [sBlock] if not re.search(r"\n\s*resolution\s+\d", sBlock, re.I) else sBlock.split("\n"):
            sLine = clean(sLine)
            if sLine and not oJunk.match(sLine): lsParagraphs.append(sLine)
    return lsParagraphs


def segments(lsParagraphs, iYearLow, iYearHigh):
    """The paragraphs divided at numbered headings: [{number, year, sequence, rest, lsParagraphs}], in order."""
    lSegments, dCurrent = [], None
    for sParagraph in lsParagraphs:
        oMatch = oHeading.match(sParagraph)
        if oMatch:
            iYear = fullYear(oMatch.group(1))
            if iYearLow <= iYear <= iYearHigh and 0 < int(oMatch.group(2)) < 200:
                dCurrent = {"number": numberOf(oMatch.group(1), oMatch.group(2)), "year": iYear, "sequence": int(oMatch.group(2)),
                            "rest": clean(oMatch.group(3)), "lsParagraphs": []}
                lSegments.append(dCurrent)
                continue
        if dCurrent is not None: dCurrent["lsParagraphs"].append(sParagraph)
    return lSegments


def isResolvedText(lsParagraphs):
    return any(re.search(r"\bresolved\b", s, re.I) for s in lsParagraphs)


def trimmed(lsParagraphs):
    """A resolution's paragraphs ending at its last resolved clause; what follows (Adopted., the secretary's name, the
    page's footer) is dropped, and said back as a status when it names one."""
    iLast = max([i for i, s in enumerate(lsParagraphs) if re.search(r"\bresolved\b", s, re.I)] or [-1])
    lsTail = lsParagraphs[iLast + 1:iLast + 4]
    sStatus = ""
    for sLine in lsTail:
        oNote = re.match(r"^(adopted|failed|withdrawn|referred|tabled|defeated)\b", sLine, re.I)
        if oNote: sStatus = oNote.group(1).lower()
    return lsParagraphs[:iLast + 1], sStatus


def titleOf(dSegment):
    """The title: what follows the number on the heading, else the next paragraph when it is a title, not a clause."""
    sRest = dSegment["rest"]
    if sRest and not re.match(r"^(whereas|now,? therefore|be it|was\b)", sRest, re.I): return sRest.rstrip(".")
    if dSegment["lsParagraphs"]:
        sFirst = dSegment["lsParagraphs"][0]
        if not re.match(r"^(whereas|now,? therefore|be it)", sFirst, re.I) and wordCount(sFirst) <= 30: return sFirst.rstrip(".")
    return ""


def isSummary(dSegment):
    """A summary sentence ("Resolution 2015-19 commends ..."): a verb in lower case after the number, no resolved clause."""
    return bool(dSegment["rest"]) and dSegment["rest"][0].islower() and not isResolvedText(dSegment["lsParagraphs"]) and not oStatusNote.match(dSegment["rest"])


def adoptedDate(sText, iYear):
    """The day the resolution was adopted, from its resolved clause, as yyyy-mm-dd, or ""."""
    oMatch = re.search(r"(?:this|on the|on this)\s+([a-z]+(?:[- ][a-z]+)?|\d{1,2}(?:st|nd|rd|th)?)\s+day of\s+([a-z]+),?\s*(\d{4})?", sText, re.I)
    if oMatch:
        sDay, sMonth = oMatch.group(1).lower(), oMatch.group(2).lower()
        iDay = int(re.match(r"\d+", sDay).group(0)) if sDay[0].isdigit() else dOrdinals.get(sDay, 0)
        iFound = int(oMatch.group(3)) if oMatch.group(3) else iYear
        if iDay and sMonth in dMonths: return "%04d-%02d-%02d" % (iFound, dMonths[sMonth], iDay)
    oMatch = re.search(r"\b(%s)\s+(\d{1,2}),?\s+(\d{4})" % "|".join(dMonths), sText, re.I)
    if oMatch: return "%04d-%02d-%02d" % (int(oMatch.group(3)), dMonths[oMatch.group(1).lower()], int(oMatch.group(2)))
    return ""


def placeOf(sText):
    """Where the convention met, from the resolved clause: "Austin, Texas", or "virtual"."""
    oAt = re.search(r"in convention assembled(.{0,220})", sText, re.I | re.S)
    if not oAt: return ""
    sAfter = oAt.group(1)
    if re.match(r"\s*virtually", sAfter, re.I) or re.search(r"\bvirtual(?:ly)?\b", sAfter[:60], re.I): return "virtual"
    for sPattern in (r"\bin the (?i:city|town) of ([A-Z][A-Za-z.' ]+?,\s*[A-Z][A-Za-z.]+(?: [A-Z][a-z]+)?)",
                     r"\bin ([A-Z][A-Za-z.' ]+?,\s*[A-Z][A-Za-z.]+(?: [A-Z][a-z]+)?)[,;]",
                     r",\s*([A-Z][A-Za-z.' ]+?,\s*[A-Z][A-Za-z.]+(?: [A-Z][a-z]+)?),\s*that\b",
                     r"\bin ([A-Z][A-Za-z.' ]+? [A-Z][A-Za-z]+),\s*that\b"):
        oMatch = re.search(sPattern, sAfter)
        if oMatch: return clean(oMatch.group(1)).rstrip(",.")
    return ""


def firstResolved(sText):
    """The first resolved clause, from "that" on: the resolution's own short statement."""
    oMatch = re.search(r"\bresolved\b(.*?)(?=\bbe it further resolved\b|\Z)", sText, re.I | re.S)
    if not oMatch: return ""
    sClause = oMatch.group(1)
    oThat = re.search(r"\bthat\b\s+(.*)", sClause, re.I | re.S)
    sClause = clean(oThat.group(1) if oThat else sClause).rstrip(";,: ")
    sClause = re.sub(r";?\s*and\s*$", "", sClause)
    if len(sClause) > 600: sClause = sClause[:600].rsplit(" ", 1)[0] + " ..."
    # "Resolved that this organization urge ...": the clause as the resolution says it, so its grammar reads right.
    return "Resolved that " + sClause + ("" if sClause.endswith((".", "...")) else ".")


def actionOf(sText):
    """The first resolved clause's verb, such as urge, commend or call upon."""
    oMatch = re.search(r"\bresolved\b.*?\bthat\s+(?:this organization|this convention|the (?:american council|national federation) of the blind|acb|the nfb|nfb|we|it)\s+((?:\w+\s+){1,3})",
                       sText, re.I | re.S)
    if not oMatch: return ""
    for sWord in oMatch.group(1).lower().split():
        if sWord in dActions and dActions[sWord]: return dActions[sWord]
        if sWord not in dActions: return ""
    return ""


def topicsOf(sTitle, sText):
    """The topics whose words the title or the resolved clauses hold."""
    sResolved = " ".join(re.findall(r"\bresolved\b[^.;]*", sText, re.I))
    sSearch = (sTitle + " " + sResolved).lower()
    lsFound = [sName for sName, sDescription, sPattern in lTopics if re.search(sPattern, sSearch)]
    return lsFound or [sOtherTopic]


def statusOf(sText, sNote):
    if sNote in ("failed", "defeated"): return "failed"
    if sNote in dStatuses: return sNote
    return "adopted"


def resolutionsOf(lsParagraphs, dOrg, iYearLow, iYearHigh, dWhere, fnLog):
    """{number: resolution} from one page's or article's paragraphs, with ACB's summaries and any status notes."""
    dFound, dSummaries, dNotes, dTitles = {}, {}, {}, {}
    for dSegment in segments(lsParagraphs, iYearLow, iYearHigh):
        sNumber = dSegment["number"]
        oNote = oStatusNote.match(dSegment["rest"])
        if oNote:
            dNotes[sNumber] = oNote.group(1).lower()
            continue
        if isSummary(dSegment):
            dSummaries.setdefault(sNumber, clean("Resolution %s %s %s" % (sNumber, dSegment["rest"], " ".join(dSegment["lsParagraphs"][:1]))))
            continue
        if not isResolvedText(dSegment["lsParagraphs"]):
            sTitle = titleOf(dSegment)
            if sTitle and len(sTitle) > len(dTitles.get(sNumber, "")): dTitles[sNumber] = sTitle
            continue
        lsBody, sTail = trimmed(dSegment["lsParagraphs"])
        sTitle = titleOf(dSegment)
        if sTitle and dSegment["lsParagraphs"] and sTitle == dSegment["lsParagraphs"][0].rstrip(".") and not dSegment["rest"]: lsBody = lsBody[1:]
        sText = "\n\n".join(lsBody)
        dOld = dFound.get(sNumber)
        if dOld and wordCount(dOld["body"]) >= wordCount(sText): continue
        dFound[sNumber] = {"number": sNumber, "year": dSegment["year"], "sequence": dSegment["sequence"], "title": sTitle, "body": sText,
                           "tail": sTail}
    for sNumber, dRes in dFound.items():
        if not dRes["title"]: dRes["title"] = dTitles.get(sNumber, "")
        if not dRes["title"]:
            dRes["title"] = "Resolution " + sNumber
            fnLog("UNTITLED %s at %s" % (sNumber, dWhere.get("url", dWhere.get("title", ""))))
        dRes["summary"] = dSummaries.get(sNumber, "")
        dRes["status"] = statusOf(dRes["body"], dNotes.get(sNumber) or dRes["tail"])
        dRes.update(dWhere)
    for sNumber in sorted(set(dNotes) - set(dFound)):
        fnLog("STATUS ONLY %s: %s, with no text on this page" % (sNumber, dNotes[sNumber]))
    return dFound, dNotes


class Harvest:
    """One organization's resolutions, gathered from its site and its magazine."""

    def __init__(self, sKey, oKb, bOffline, bRefresh):
        self.sKey, self.dOrg, self.oKb = sKey, dOrgs[sKey], oKb
        self.bOffline, self.bRefresh = bOffline, bRefresh
        self.iThisYear = datetime.date.today().year
        self.dResolutions = {}
        self.dNotes = {}
        self.lArticles = []
        self.dYearPages = {}
        self.oCache = None

    def log(self, sText):
        return self.oKb.log(sText)

    def fetchText(self, sUrl, bTrust):
        self.oCache.bTrustKept = bTrust and not self.bRefresh
        dResult = self.oCache.fetch(sUrl)
        self.oCache.bTrustKept = False
        if dResult["body"] is None: return ""
        return magazine.decoded(dResult["body"])

    def discover(self):
        """{year: url} of the year pages, from the listing pages, the archive pages and the seeds."""
        dPages = {}
        lsListings = list(self.dOrg["entries"])
        if self.dOrg["archive"]: lsListings += [self.dOrg["archive"] + ("&page=%d" % i if i else "") for i in range(iMaxArchivePages)]
        for sListing in lsListings:
            sHtml = self.fetchText(sListing, False)
            if not sHtml:
                self.log("LISTING %s: nothing read" % sListing)
                if "&page=" in sListing: break
                continue
            lLinks, sH1 = magazine.readLinks(sHtml, sListing)
            iBefore = len(dPages)
            for sHref, sText, sHeading in lLinks:
                oYear = re.match(r"^\s*(?:(\d{4})\s+(?:convention\s+)?resolutions?|resolutions?\s+(?:of\s+|for\s+|adopted\s+in\s+)?(?:the\s+)?(\d{4}))\b", sText, re.I)
                sHost = urllib.parse.urlparse(sHref).netloc.lower()
                if oYear and self.dOrg["site"] in sHost and "#" not in sHref:
                    iYear = int(oYear.group(1) or oYear.group(2))
                    if 1940 <= iYear <= self.iThisYear + 1 and iYear not in dPages: dPages[iYear] = sHref
                elif re.search(r"resolution", sText, re.I) and "#" not in sHref:
                    self.log("LINKKIND unused %s | %s" % (sText[:80], sHref))
            self.log("LISTING %s: %d year pages added" % (sListing, len(dPages) - iBefore))
            if "&page=" in sListing and not re.search(r"page=%d" % (int(sListing.rsplit("=", 1)[1]) + 1), sHtml): break
        for iYear, sUrl in self.dOrg["seeds"].items():
            if iYear not in dPages:
                dPages[iYear] = sUrl
                self.log("YEARPAGE %d from the seeds: %s" % (iYear, sUrl))
        return dPages

    def readSite(self):
        self.oCache = homerFetch.Cache(os.path.join(kbCore.sProject, "data", self.dOrg["name"]), fLog=self.log, nDelay=nDelay,
                                       sUserAgent=sUserAgent, bOffline=self.bOffline)
        self.oKb.say("%s: finding the year pages at %s%s." % (self.dOrg["name"], self.dOrg["site"], " in the saved pages only" if self.bOffline else ""))
        self.dYearPages = self.discover()
        lYears = sorted(self.dYearPages, reverse=True)
        for iAt, iYear in enumerate(lYears, 1):
            sUrl = self.dYearPages[iYear]
            self.oKb.heartbeat("%s: year page %d of %d, %d." % (self.dOrg["name"], iAt, len(lYears), iYear))
            sHtml = self.fetchText(sUrl, iYear < self.iThisYear - iTrustYears)
            if not sHtml:
                self.log("YEARPAGE %d %s: nothing read" % (iYear, sUrl))
                continue
            lsParagraphs = paragraphsOf(magazine.htmlToPlain(mainHtml(sHtml)))
            dFound, dNotes = resolutionsOf(lsParagraphs, self.dOrg, iYear - 1, iYear + 1,
                                           {"source": "website", "url": sUrl}, self.log)
            self.dNotes.update(dNotes)
            for sNumber, dRes in dFound.items():
                if sNumber not in self.dResolutions or wordCount(dRes["body"]) > wordCount(self.dResolutions[sNumber]["body"]):
                    self.dResolutions[sNumber] = dRes
            self.log("YEARPAGE %d %s: %d paragraphs, %s" % (iYear, sUrl, len(lsParagraphs), kbCore.plural(len(dFound), "resolution")))
            self.oKb.say("%s %d: %s." % (self.dOrg["short"], iYear, kbCore.plural(len(dFound), "resolution")))
        self.oCache.save()
        return len(self.dResolutions)

    def readMagazine(self):
        """The magazine's articles that print the organization's resolutions, and those that discuss them."""
        sPath = os.path.join(kbCore.sProject, "templates", self.dOrg["magazine"], self.dOrg["magazine"] + ".db")
        if not os.path.isfile(sPath):
            self.log("MAGAZINE %s: not on this computer, so only the site is read" % sPath)
            return 0
        self.oKb.lsSources.append(sPath)
        self.oKb.say("%s: reading the %s for resolutions." % (self.dOrg["name"], self.dOrg["magazineTitle"]))
        oDb = sqlite3.connect("file:%s?mode=ro" % sPath.replace("\\", "/"), uri=True)
        try:
            lsColumns = [r[1] for r in oDb.execute("PRAGMA table_info(articles)")]
            sText = "coalesce(%s)" % ", ".join(s for s in ("search_text", "text", "body") if s in lsColumns)
            sWriter = "writer" if "writer" in lsColumns else "NULL"
            lRows = oDb.execute("SELECT title, %s, published, %s, url FROM articles WHERE title LIKE '%%resolution%%' OR %s LIKE '%%be it resolved%%' "
                                "OR %s LIKE '%%now, therefore%%resolved%%'" % (sWriter, sText, sText, sText)).fetchall()
        finally:
            oDb.close()
        iAdded = 0
        oResolved = re.compile(self.dOrg["resolved"], re.I)
        for sTitle, sWriter, sPublished, sBody, sUrl in lRows:
            sBody = sBody or ""
            oYear = re.match(r"(\d{4})", sPublished or "")
            iYear = int(oYear.group(1)) if oYear else 0
            if not iYear: continue
            dFound = {}
            if oResolved.search(sBody):
                dFound, dNotes = resolutionsOf(paragraphsOf(sBody), self.dOrg, iYear - 1, iYear,
                                               {"source": "magazine", "url": sUrl or "", "printed_in": (sPublished, sTitle)}, self.log)
                for sNumber, sNote in dNotes.items(): self.dNotes.setdefault(sNumber, sNote)
            lsMentioned = sorted({numberOf(m.group(1), m.group(2)) for m in oMention.finditer(sBody)})
            bTitled = bool(re.search(r"resolution", sTitle or "", re.I))
            if not (dFound or bTitled): continue
            for sNumber, dRes in dFound.items():
                dOld = self.dResolutions.get(sNumber)
                if dOld is None:
                    self.dResolutions[sNumber] = dRes
                    iAdded += 1
                elif dOld["source"] == "magazine" and wordCount(dRes["body"]) > wordCount(dOld["body"]):
                    self.dResolutions[sNumber] = dRes
                else:
                    dOld.setdefault("lPrinted", []).append((sPublished, sTitle))
            self.lArticles.append({"title": clean(sTitle) or "(untitled)", "writer": clean(sWriter) or None, "published": sPublished,
                                   "magazine": self.dOrg["magazineTitle"], "year": iYear, "words": wordCount(sBody), "url": sUrl or None,
                                   "printed": sorted(dFound), "mentioned": lsMentioned})
            self.log("ARTICLE %s %s: %s printed, %s named" % (sPublished, clean(sTitle)[:80], kbCore.plural(len(dFound), "resolution"),
                                                             kbCore.plural(len(lsMentioned), "resolution")))
        self.oKb.say("%s: the %s gave %s the site lacks, and %s." % (self.dOrg["name"], self.dOrg["magazineTitle"], kbCore.plural(iAdded, "resolution"),
                                                                   kbCore.plural(len(self.lArticles), "article")))
        return iAdded


def insert(oDb, sTable, dValues):
    dValues = {k: v for k, v in dValues.items() if v not in (None, "")}
    return oDb.execute('INSERT INTO "%s" (%s) VALUES (%s) RETURNING prime' % (sTable, ", ".join('"%s"' % k for k in dValues), ", ".join("?" for k in dValues)),
                       list(dValues.values())).fetchone()[0]


def link(oDb, sTbl1, sPrime1, sKind, sTbl2, sPrime2):
    oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES (?, ?, ?, ?, ?)", (sTbl1, sPrime1, sKind, sTbl2, sPrime2))
    return True


def companions(dOrg):
    """The settings, report and saved searches that travel in the database, by organization."""
    sName, sShort, sOrg = dOrg["name"], dOrg["short"], dOrg["org"]
    return {
        sName + ".inix": """; %(name)s.inix -- how this database opens, and how each table is heard.
;
; %(upper)s. The resolutions adopted at the conventions of the %(org)s: its official policy, year by year. The window
; opens on resolutions, newest first. Shift+W says one whole; Enter goes to its topics, its convention, the earlier
; resolutions it cites and the magazine articles that print or discuss it, and Backspace comes back. Filter Records
; (Control+F) offers Full-text match on the full text. conventions has a row a year, topics a row a subject, and
; articles the %(magazine)s articles about resolutions, with their links.
;
; scripts\\makeResolutions in DbDo's development folder builds this database and writes this file.

[Database]
; A REFERENCE DATABASE: rebuilt from the sites, so the copy DbDo opens follows each newer build.
FollowTemplate = yes

InitialTable = resolutions

[Table:resolutions]

SelectFields = number, title, status, topics
OrderFields = year DESC, sequence

[Table:conventions]

SelectFields = year, place, resolutions
OrderFields = year DESC

[Table:topics]

SelectFields = name, resolutions

[Table:articles]

SelectFields = title, published, magazine
OrderFields = published DESC
""" % {"name": sName, "upper": sName.upper(), "org": sOrg, "magazine": dOrg["magazineTitle"]},
        "report.inix": """; Report definitions for the %(name)s template. Run them with Run Report (Alt+Shift+R).

FileTask = report

; The latest convention's resolutions, in full.
[latest_resolutions]
@table = resolutions
@filter = year = (SELECT max(year) FROM resolutions)
@sort = sequence
header = \"\"\"
# %(short)s Resolutions of the Latest Convention
\"\"\"
detail = \"\"\"
## Resolution $number: $title

- Status: $status
- Topics: $topics

$body
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "resolution" : "resolutions" }}.**
\"\"\"

; The resolutions you have marked, each with its short statement and link.
[marked_resolutions]
@table = resolutions
@filter = marked = 1
@sort = number
header = \"\"\"
# My Marked %(short)s Resolutions
\"\"\"
detail = \"\"\"
## Resolution $number: $title

$summary

- [Read it at %(site)s]($url)
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "resolution" : "resolutions" }}.**
\"\"\"
""" % {"name": sName, "short": sShort, "site": dOrg["site"]},
        "Find-Braille.sql": """-- Find-Braille.sql -- resolutions that mention braille, best match first, with the passage.
-- Change the word after MATCH to search for another.

SELECT r.number, r.title, snippet(resolutions_fts, -1, '', '', ' ... ', 18) AS passage
FROM resolutions_fts JOIN resolutions r ON r.resolution_id = resolutions_fts.rowid
WHERE resolutions_fts MATCH 'braille'
ORDER BY rank, r.number DESC;
""",
        "Latest-Convention.sql": """-- Latest-Convention.sql -- the newest convention's resolutions, in their order.

SELECT number, title, status, action
FROM resolutions
WHERE year = (SELECT max(year) FROM resolutions)
ORDER BY sequence;
""",
        "Commendations.sql": """-- Commendations.sql -- the resolutions that commend or thank someone, newest first.

SELECT number, title, summary
FROM resolutions
WHERE action IN ('commend', 'thank', 'congratulate', 'honor')
ORDER BY year DESC, sequence;
""",
        "Most-Cited.sql": """-- Most-Cited.sql -- the resolutions later resolutions name most often.

SELECT r.number, r.title, count(*) AS cited_by
FROM resolutions r JOIN maps m ON m.tbl2 = 'resolutions' AND m.prime2 = r.prime AND m.kind = 'cites' AND m.tbl1 = 'resolutions'
GROUP BY r.resolution_id
ORDER BY cited_by DESC, r.number DESC;
""",
        "Technology.dbdo": """; Technology.dbdo -- the resolutions about technology and its accessibility, newest first.

table = resolutions
where = topics LIKE '%Technology%'
order = year DESC, sequence
""",
    }


def build(oKb, oHarvest):
    dOrg = oHarvest.dOrg
    oDb = oKb.newDatabase()
    for sTable, sId, lsFields, lsLook, lsPrime in (("resolutions", "resolution_id", lsResolutionFields, ["number", "title"], ["number"]),
                                                   ("conventions", "convention_id", lsConventionFields, ["year", "place"], ["year"]),
                                                   ("topics", "topic_id", lsTopicFields, ["name"], ["name"]),
                                                   ("articles", "article_id", lsArticleFields, ["title", "published"], ["published", "title"])):
        oKb.table(oDb, sTable, sId, lsFields, lsLook, lsPrime, dTypes)
    oDb.execute('CREATE INDEX "idx_resolutions_year" ON resolutions (year, sequence)')
    dTopicPrimes = {}
    for sName, sDescription, sPattern in lTopics + [(sOtherTopic, "Resolutions whose words match none of the other topics.", "")]:
        dTopicPrimes[sName] = insert(oDb, "topics", {"name": sName, "description": sDescription, "tags": sName})
    dPrimes, lsUnparsed = {}, []
    for sNumber in sorted(oHarvest.dResolutions):
        dRes = oHarvest.dResolutions[sNumber]
        sBody = dRes["body"]
        sDate, sPlace, sAction = adoptedDate(sBody, dRes["year"]), placeOf(sBody), actionOf(sBody)
        if not sDate or not sPlace: lsUnparsed.append("%s%s%s" % (sNumber, "" if sDate else " date", "" if sPlace else " place"))
        lsTopics = topicsOf(dRes["title"], sBody)
        sStatus = oHarvest.dNotes.get(sNumber) or dRes["status"]
        sStatus = "failed" if sStatus == "defeated" else sStatus
        sSummary = dRes.get("summary") or firstResolved(sBody)
        lsSourceNotes = ["From %s." % ("the %s page for %d" % (dOrg["site"], dRes["year"]) if dRes["source"] == "website" else
                                       "the %s, %s, %s" % (dOrg["magazineTitle"], dRes["printed_in"][0], dRes["printed_in"][1]))]
        dPrimes[sNumber] = insert(oDb, "resolutions", {
            "number": sNumber, "year": dRes["year"], "sequence": dRes["sequence"], "title": dRes["title"], "status": sStatus,
            "action": sAction, "adopted_on": sDate, "place": sPlace, "summary": sSummary, "topics": "; ".join(lsTopics), "body": sBody,
            "words": wordCount(sBody), "source": dRes["source"], "url": dRes.get("url"),
            "tags": "\n".join([str(dRes["year"]), sStatus] + lsTopics + ([sAction] if sAction else [])),
            "notes": "\n\n".join(lsSourceNotes)})
        for sTopic in lsTopics: link(oDb, "resolutions", dPrimes[sNumber], "about", "topics", dTopicPrimes[sTopic])
        oHarvest.log("RESOLUTION %s %s [%s; %s; %s; %s] %s" % (sNumber, dRes["source"], sStatus, sAction or "no action", sDate or "no date",
                                                              sPlace or "no place", dRes["title"][:90]))
    if lsUnparsed: oHarvest.log("UNPARSED %d: %s" % (len(lsUnparsed), "; ".join(lsUnparsed)))
    iCites = 0
    for sNumber, dRes in oHarvest.dResolutions.items():
        for sCited in sorted({numberOf(m.group(1), m.group(2)) for m in oMention.finditer(dRes["body"])} - {sNumber}):
            if sCited in dPrimes and sCited < sNumber:
                link(oDb, "resolutions", dPrimes[sNumber], "cites", "resolutions", dPrimes[sCited])
                iCites += 1
    dByYear = collections.defaultdict(list)
    for sNumber, dRes in oHarvest.dResolutions.items(): dByYear[dRes["year"]].append(sNumber)
    for iYear in sorted(dByYear):
        lsNumbers = sorted(dByYear[iYear])
        lRows = [oDb.execute("SELECT status, adopted_on, place, words FROM resolutions WHERE number = ?", (s,)).fetchone() for s in lsNumbers]
        lsPlaces = [r[2] for r in lRows if r[2]]
        sPlace = collections.Counter(lsPlaces).most_common(1)[0][0] if lsPlaces else ""
        lsDates = sorted(r[1] for r in lRows if r[1])
        iAdopted = sum(1 for r in lRows if r[0] == "adopted")
        lsSeq = sorted(int(s.split("-")[1]) for s in lsNumbers)
        lsGaps = [str(i) for i in range(1, lsSeq[-1] + 1) if i not in lsSeq]
        if lsGaps: oHarvest.log("GAPS %d: numbers %s are not here" % (iYear, ", ".join(lsGaps)))
        sPrime = insert(oDb, "conventions", {
            "year": iYear, "place": sPlace, "convention_date": lsDates[0] if lsDates else None, "resolutions": len(lsNumbers), "adopted": iAdopted,
            "not_adopted": len(lsNumbers) - iAdopted, "words": sum(r[3] or 0 for r in lRows), "url": oHarvest.dYearPages.get(iYear),
            "notes": ("Numbers %s are not in the sources read; %s does not publish every resolution considered." % (", ".join(lsGaps), dOrg["short"])) if lsGaps else None,
            "tags": str(iYear)})
        for sNumber in lsNumbers: link(oDb, "conventions", sPrime, "considered", "resolutions", dPrimes[sNumber])
    setArticleKeys = set()
    for dArticle in oHarvest.lArticles:
        if (dArticle["published"], dArticle["title"]) in setArticleKeys: continue
        setArticleKeys.add((dArticle["published"], dArticle["title"]))
        sPrime = insert(oDb, "articles", {"title": dArticle["title"], "writer": dArticle["writer"], "published": dArticle["published"],
                                          "magazine": dArticle["magazine"], "year": dArticle["year"],
                                          "resolutions": len(set(dArticle["printed"]) | set(dArticle["mentioned"])), "words": dArticle["words"],
                                          "url": dArticle["url"], "tags": dArticle["magazine"]})
        for sNumber in dArticle["mentioned"]:
            if sNumber in dPrimes: link(oDb, "articles", sPrime, "discusses", "resolutions", dPrimes[sNumber])
        for sNumber in dArticle["printed"]:
            if sNumber in dPrimes: link(oDb, "resolutions", dPrimes[sNumber], "printed_in", "articles", sPrime)
    oDb.execute("UPDATE topics SET resolutions = (SELECT count(*) FROM maps m WHERE m.tbl2 = 'topics' AND m.prime2 = topics.prime AND m.kind = 'about')")
    sDescription = ("The resolutions adopted at the national conventions of the %s, its official policy statements, year by year: each "
                    "resolution's full text, status, topics and the convention that voted on it, searched by full text." % dOrg["org"])
    oKb.describe(oDb, {
        ("*", ""): sDescription,
        ("resolutions", ""): "One row a resolution, newest first. Shift+W says it whole; Enter goes to its topics, convention, citations and articles.",
        ("conventions", ""): "One row a convention year: where it met and how many resolutions it considered and adopted.",
        ("topics", ""): "The subjects resolutions are about, each with how many there are. Enter lists them.",
        ("articles", ""): "%s articles that print or discuss resolutions, with their links; the text stays at %s." % (dOrg["magazineTitle"], dOrg["site"]),
        ("resolutions", "number"): "The resolution's number: the year, then its place in that year's list, such as 2025-07.",
        ("resolutions", "year"): "The convention year.",
        ("resolutions", "sequence"): "Its place in the year's list.",
        ("resolutions", "title"): "Its title, as the organization gives it.",
        ("resolutions", "status"): "Adopted, failed, withdrawn, referred or tabled. Control+F2 lists them.",
        ("resolutions", "action"): "What it resolves to do: the first verb of its resolved clause, such as urge, commend or call upon.",
        ("resolutions", "adopted_on"): "The day the convention voted, from its resolved clause.",
        ("resolutions", "place"): "Where the convention met, or virtual.",
        ("resolutions", "summary"): "A short statement: the organization's own summary when it wrote one, else its first resolved clause.",
        ("resolutions", "topics"): "Its subjects, separated by semicolons. Control+F2 on the topics table lists them.",
        ("resolutions", "body"): "The full text: its WHEREAS and RESOLVED clauses.",
        ("resolutions", "words"): "How many words its text has.",
        ("resolutions", "source"): "website when the text is from the organization's page for the year, magazine when from its magazine.",
        ("conventions", "year"): "The convention year.",
        ("conventions", "place"): "Where it met, from its resolutions, or virtual.",
        ("conventions", "convention_date"): "The first day a resolution was adopted.",
        ("conventions", "resolutions"): "How many of its resolutions are here.",
        ("conventions", "adopted"): "How many were adopted.",
        ("conventions", "not_adopted"): "How many failed, or were withdrawn, referred or tabled.",
        ("conventions", "words"): "The words of its resolutions, in all.",
        ("topics", "name"): "The subject.",
        ("topics", "description"): "What it covers.",
        ("topics", "resolutions"): "How many resolutions are about it.",
        ("articles", "title"): "The article's title.",
        ("articles", "writer"): "Who wrote it.",
        ("articles", "published"): "The issue's month, as yyyy-mm.",
        ("articles", "magazine"): "The magazine.",
        ("articles", "year"): "The year it was published.",
        ("articles", "resolutions"): "How many resolutions it prints or names.",
        ("articles", "words"): "How long it is, in words.",
    })
    for sValue, sText in sorted(dStatuses.items()):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, descrip) VALUES ('makeResolutions', 'resolutions', 'status', ?, ?)", (sValue, sText))
    for sValue, sText in sorted(dSources.items()):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, descrip) VALUES ('makeResolutions', 'resolutions', 'source', ?, ?)", (sValue, sText))
    for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeResolutions', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
    lsActions = sorted({r[0] for r in oDb.execute("SELECT action FROM resolutions WHERE coalesce(action, '') <> ''")})
    for iOrdinal, sAction in enumerate(lsActions, 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal) VALUES ('makeResolutions', 'resolutions', 'action', ?, ?)", (sAction, iOrdinal))
    oKb.facts(oDb, {
        "license": "Public policy statements of the %s, shared as the public documents they are meant to be" % dOrg["org"],
        "licenseUrl": dOrg["url"],
        "notice": "The resolutions are the %s's own words, adopted as its public policy and published at %s; this database gathers them for "
                  "searching. Topics, actions and summaries drawn from resolved clauses are made by its builder. Magazine articles are "
                  "listed by title and link only." % (dOrg["org"], dOrg["site"]),
        "source": "The %s's resolutions pages and its %s" % (dOrg["org"], dOrg["magazineTitle"]),
        "sourceUrl": dOrg["url"],
    })
    oKb.index(oDb, "resolutions", "resolution_id", ["number", "title", "summary", "topics", "body"], "bm25(10.0, 10.0, 4.0, 3.0, 1.0)",
              ["braille", "employ*", "transportation OR transit", "\"audio description\""], ["number", "title"])
    oKb.index(oDb, "articles", "article_id", ["title", "writer", "magazine"], "bm25(10.0, 4.0, 1.0)", ["resolution*"], ["published", "title"])
    oDb.commit()
    for sName, sText in sorted(companions(dOrg).items()):
        if sName.endswith(".sql"):
            try:
                iRows = len(oDb.execute("\n".join(s for s in sText.splitlines() if not s.startswith("--"))).fetchall())
                oKb.log("SAVED SEARCH %s: %s" % (sName, kbCore.plural(iRows, "row")))
            except sqlite3.Error as oError:
                oKb.log("SAVED SEARCH %s failed: %s" % (sName, oError))
        io.open(os.path.join(oKb.sTemplate, sName), "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    iResolutions = oDb.execute("SELECT count(*) FROM resolutions").fetchone()[0]
    iYears = oDb.execute("SELECT count(*) FROM conventions").fetchone()[0]
    oKb.log("MAPS cites %d; totals %s" % (iCites, "; ".join("%s %d" % r for r in oDb.execute("SELECT kind, count(*) FROM maps GROUP BY kind ORDER BY kind"))))
    if not iResolutions: raise ValueError("no resolution was read from %s or the %s" % (dOrg["site"], dOrg["magazineTitle"]))
    return oKb.finish(oDb, "%s from %s" % (kbCore.plural(iResolutions, "resolution"), kbCore.plural(iYears, "convention")))


def isStale(oKb, iDays=30):
    """True when the database is older than iDays: a new convention's resolutions come each summer."""
    return os.path.isfile(oKb.sTarget) and (datetime.datetime.now().timestamp() - os.path.getmtime(oKb.sTarget)) > iDays * 86400


def runOne(sKey, lsLower):
    dOrg = dOrgs[sKey]
    oKb = kbCore.Builder(dOrg["name"], dOrg["name"], __file__)
    sMagazine = os.path.join(kbCore.sProject, "templates", dOrg["magazine"], dOrg["magazine"] + ".db")
    oKb.lsSources = [sMagazine] if os.path.isfile(sMagazine) else []
    if "--due" in lsLower and not oKb.isDue() and not isStale(oKb):
        print("%s.db is current." % dOrg["name"])
        return 0
    oKb.startLog()
    oKb.log("makeResolutions %s; organization %s; offline %s; refresh %s" % (sVersion, sKey, "--offline" in lsLower, "--refresh" in lsLower))
    try:
        oHarvest = Harvest(sKey, oKb, "--offline" in lsLower, "--refresh" in lsLower)
        oKb.lsSources = []
        oHarvest.readSite()
        oHarvest.readMagazine()
        return build(oKb, oHarvest)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("%s.db was not built: %s" % (dOrg["name"], oError))
        oKb.say("Log: " + oKb.sLogPath)
        return 1


def main(lsArgs):
    lsLower = [s.lower() for s in lsArgs]
    lsKnown = ("--due", "--offline", "--org", "--refresh", "acb", "nfb")
    lsUnknown = [s for s in lsLower if s not in lsKnown]
    if lsUnknown:
        print("Unknown option %s. The options are --org acb or nfb, --due, --offline and --refresh." % lsUnknown[0])
        return 2
    lsKeys = [s for s in ("acb", "nfb") if s in lsLower] or ["acb", "nfb"]
    iResult = 0
    for sKey in lsKeys: iResult = max(iResult, runOne(sKey, lsLower))
    return iResult


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
