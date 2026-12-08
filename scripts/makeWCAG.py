r"""makeWCAG.py -- builds DbDo's WCAG template, templates\WCAG\WCAG.db, from the W3C's own WCAG repository: WCAG 2.2, the
latest official version, and the W3C's supporting documents for it, each searched by full text.

    makeWCAG                 build from the repository, wherever it is found (below)
    makeWCAG C:\wcag-main    build from that folder
    makeWCAG --due           build only when the database is older than this script, kbCore or the repository
    makeWCAG --fetch         download the repository from GitHub first, into DbDo's sources folder, then build
    makeWCAG --check         compare each criterion's words in WCAG.db with the official WCAG 2.2 page at W3C, and log
                             any difference; nothing is built

WHY (29 November 2026). WCAG.db was built from WCAG in a Book, one Markdown file. Jamal then asked for "only WCAG material
... that relates to the latest official version", with no old or speculative versions, and "related support docs to
WCAG if also published by the W3C". The W3C's repository, github.com/w3c/wcag, is the source of all of it: each success
criterion is its own file, in a folder named for the version that added it; the glossary terms are files too; and the
Understanding documents, the Techniques and the ACT rules mapping are kept beside them. makeWCAGBook.py, the book
builder, was removed on 8 December 2026 (Jamal: "There should be a single db for WCAG called WCAG.db"); git keeps it.

WHAT GOES IN, all of it WCAG 2.2 or the W3C's own documents for it:
    criteria     the 86 success criteria of WCAG 2.2, each with its In brief answers, its Understanding document and its
                 techniques; 4.1.1 Parsing, which WCAG 2.2 removed, is left out, though the numbering keeps its gap
    guidelines   the 13 guidelines
    definitions  the glossary terms WCAG 2.2's own text includes, with the other names a term goes by
    techniques   the W3C's techniques and failures, less those it marks obsolete (Flash, Silverlight and others)
    act_rules    the W3C's approved ACT rules, each linked to the criteria it tests; proposed and deprecated rules are
                 left out, the first as not yet settled and the second as withdrawn
    publications WCAG 2.2's introduction and conformance sections and its input purposes, the general Understanding
                 documents, the WCAG 2.2 errata and the WCAG 2.2 requirements
TABLE NAMES (29 November 2026). Each user table starts with its own letter -- act_rules, criteria, definitions,
guidelines, publications, techniques -- so typing a letter in Open Table reaches one table; checkDb warned when terms,
techniques and test_rules shared T.
WHAT STAYS OUT: the 2.1 errata and requirements, the conformance-challenges research note (work toward the next major
version), the section on later versions, the change log and acknowledgements, and obsolete techniques.

LINKS in maps: part_of (criterion to guideline), uses_term (a glossary term WCAG links in the criterion's own words),
refers_to (another criterion its Understanding document links), sufficient_for, advisory_for and failure_of
(technique to criterion, as the Understanding document lists them), and tests (test rule to criterion).

WHERE. The repository: a folder named on the command line; the wcag environment variable; wcag or wcag-main at a
drive's root; or DbDo's sources folder, %LOCALAPPDATA%\DbDo\sources\wcag-main, where --fetch puts it. With none, the
database ships as it is.

THE OFFICIAL TEXT. The repository is the W3C's working copy, so its normative words can carry edits the published
Recommendation does not yet have. --check fetches https://www.w3.org/TR/WCAG22/ and compares each criterion's words with
WCAG.db's, logging every difference; build.cmd runs it after a rebuild. Log: logs\DbDo-makeWCAG-yyyyMMdd-HHmmss.log.
"""

import glob, hashlib, html, json, os, re, shutil, sys, time, traceback, urllib.request, zipfile

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

# KBCORE FIRST (29 November 2026): kbCore puts the kit's exec\Python on the path, where bestMarkdown lives.
import kbCore
import bestMarkdown

sArchiveUrl = "https://github.com/w3c/wcag/archive/refs/heads/main.zip"
sOfficialUrl = "https://www.w3.org/TR/WCAG22/"
sTechniquesUrl = "https://www.w3.org/WAI/WCAG22/Techniques/"
sUnderstandingUrl = "https://www.w3.org/WAI/WCAG22/Understanding/"
iExpectedCriteria = 86
iExpectedGuidelines = 13

dLevels = {"A": "The lowest level: content must meet these, or some people cannot use it at all.",
           "AA": "The middle level, which most laws and policies require along with Level A.",
           "AAA": "The highest level; W3C does not recommend requiring it for whole sites, since some content cannot meet it."}
dVersions = {"2.0": "In WCAG from the first, 2008.", "2.1": "Added by WCAG 2.1, 2018.", "2.2": "Added by WCAG 2.2, 2023."}
dTechnologies = {"aria": "WAI-ARIA", "client-side-script": "Client-side script", "css": "CSS", "failures": "Failures: ways content fails a criterion",
                 "general": "General, for any technology", "html": "HTML", "pdf": "PDF", "server-side-script": "Server-side script",
                 "smil": "SMIL", "text": "Plain text"}
dDocumentKinds = {"WCAG 2.2": "A part of the WCAG 2.2 Recommendation itself, other than its criteria and glossary.",
                  "Understanding": "A general Understanding document, about WCAG as a whole rather than one criterion.",
                  "errata": "Corrections the W3C has published to WCAG 2.2.",
                  "requirements": "The requirements the W3C set for WCAG 2.2."}
dMapKinds = {"advisory_for": "The technique (subject) is advisory for the criterion (object): good practice beyond what it requires.",
             "failure_of": "The failure (subject) is a way content fails the criterion (object).",
             "part_of": "The criterion (subject) belongs to the guideline (object).",
             "refers_to": "The criterion's Understanding document (subject) links the other criterion (object).",
             "sufficient_for": "The technique (subject) is sufficient for meeting the criterion (object), alone or with others.",
             "tests": "The ACT test rule (subject) tests the criterion (object).",
             "uses_term": "The criterion's own words (subject) use the glossary term (object), whose definition applies."}
dTypes = {"number": "TEXTLINE", "name": "TEXTLINE", "level": "TEXTLINE", "version": "TEXTLINE", "guideline": "TEXTLINE", "principle": "TEXTLINE",
          "criterion": "TEXTMARKDOWN", "goal": "TEXTLINE", "what_to_do": "TEXTLINE", "why": "TEXTLINE", "understanding": "TEXTMARKDOWN",
          "plain_text": "TEXTMEMO", "words": "INTEGER", "seq": "INTEGER", "text": "TEXTMARKDOWN", "criteria": "INTEGER", "term": "TEXTLINE",
          "definition": "TEXTMARKDOWN", "also_called": "TEXTLINE", "title": "TEXTLINE", "kind": "TEXTLINE", "body": "TEXTMARKDOWN",
          "code": "TEXTLINE", "technology": "TEXTLINE", "applicability": "TEXTLINE", "rule": "TEXTLINE", "rule_type": "TEXTLINE",
          "description": "TEXTMEMO", "techniques": "INTEGER"}
lsSamples = ["\"keyboard trap\"", "contrast", "NEAR(focus visible, 5)", "captions OR subtitles", "\"target size\""]

sLocalSources = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "DbDo", "sources")
sPandoc = ""
sFilter = ""


# ---- finding and fetching the repository -------------------------------------------------------------------------

def isRepository(sFolder):
    return os.path.isfile(os.path.join(sFolder, "guidelines", "index.html")) and os.path.isdir(os.path.join(sFolder, "understanding"))


def sourceFiles(sFolder):
    lsFiles = [os.path.join(sFolder, "guidelines", "index.html"), os.path.join(sFolder, "guidelines", "act-mapping.json"),
               os.path.join(sFolder, "understanding", "understanding.11tydata.js")]
    for sPattern in ("guidelines/sc/*/*.html", "guidelines/terms/*/*.html", "understanding/*/*.html", "understanding/*.html",
                     "techniques/*/*.html", "techniques/*/*.json", "errata/22.html", "requirements/22/index.html", "guidelines/input-purposes.html"):
        lsFiles += glob.glob(os.path.join(sFolder, *sPattern.split("/")))
    return [s for s in lsFiles if os.path.isfile(s)]


def findRepository(lsArgs, oKb):
    lsPlaces = [s for s in lsArgs if not s.startswith("--")]
    if os.environ.get("wcag"): lsPlaces.append(os.environ["wcag"])
    for sDrive in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        lsPlaces += [sDrive + ":\\wcag", sDrive + ":\\wcag-main"]
    lsPlaces.append(os.path.join(sLocalSources, "wcag-main"))
    for sPlace in lsPlaces:
        if os.path.isdir(sPlace):
            # A zip unpacked as it came holds the repository one folder down.
            for sTry in (sPlace, os.path.join(sPlace, "wcag-main")):
                if isRepository(sTry):
                    oKb.lsSources = sourceFiles(sTry)
                    return os.path.abspath(sTry)
    return ""


def fetchRepository(oKb):
    """The repository from GitHub, as a zip, unpacked into DbDo's sources folder. Returns the folder, or "" on failure."""
    os.makedirs(sLocalSources, exist_ok=True)
    sZip = os.path.join(sLocalSources, "wcag-main.zip")
    sTarget = os.path.join(sLocalSources, "wcag-main")
    oKb.say("Fetching the W3C's WCAG repository from GitHub; it is about 30 MB.")
    oKb.log("FETCH %s to %s" % (sArchiveUrl, sZip))
    try:
        oRequest = urllib.request.Request(sArchiveUrl, headers={"User-Agent": "DbDo-makeWCAG"})
        with urllib.request.urlopen(oRequest, timeout=300) as oResponse, open(sZip, "wb") as fOut: shutil.copyfileobj(oResponse, fOut)
        if os.path.isdir(sTarget): shutil.rmtree(sTarget)
        with zipfile.ZipFile(sZip) as oZip: oZip.extractall(sLocalSources)
        oKb.log("FETCH unpacked into %s" % sTarget)
        return sTarget if isRepository(sTarget) else ""
    except Exception as oError:
        oKb.log("FETCH failed: %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("The repository could not be fetched: %s" % oError)
        return ""


def refreshRepository(oKb, sFolder):
    """THE LATEST, NOT THE FIRST (8 December 2026, Jamal: WCAG.db "should be the latest and greatest official WCAG-related
    material from the W3C"). --fetch downloaded the repository only when none was here, so the copy fetched on 2 December
    would have stayed the source for good while the W3C kept revising techniques, Understanding documents and ACT
    mappings. The copy --fetch keeps in DbDo's sources folder is now downloaded again when it is over iRefreshDays old.
    The new zip replaces the old copy only when its bytes differ, so WCAG.db is rebuilt, and the library republishes it,
    only when the W3C changed something. A repository the person keeps elsewhere (C:\\wcag, the wcag variable) is theirs
    and is never replaced. Any failure keeps the copy already here. Returns the folder to build from."""
    sKept = os.path.join(sLocalSources, "wcag-main")
    sZip = os.path.join(sLocalSources, "wcag-main.zip")
    if os.path.normcase(os.path.abspath(sFolder)) != os.path.normcase(os.path.abspath(sKept)): return sFolder
    fAge = (time.time() - os.path.getmtime(sZip)) / 86400 if os.path.isfile(sZip) else iRefreshDays + 1
    if fAge <= iRefreshDays:
        print("The W3C's WCAG repository was fetched %d days ago; it is fetched again after %d." % (int(fAge), iRefreshDays))
        return sFolder
    oKb.startLog()
    sNew = sZip + ".new"
    oKb.say("Checking the W3C's WCAG repository for changes; the copy here is %d days old." % int(fAge))
    oKb.log("REFRESH %s to %s; the kept copy is %.1f days old" % (sArchiveUrl, sNew, fAge))
    try:
        oRequest = urllib.request.Request(sArchiveUrl, headers={"User-Agent": "DbDo-makeWCAG"})
        with urllib.request.urlopen(oRequest, timeout=300) as oResponse, open(sNew, "wb") as fOut: shutil.copyfileobj(oResponse, fOut)
        def sha(sPath):
            oHash = hashlib.sha256()
            with open(sPath, "rb") as fIn:
                for bChunk in iter(lambda: fIn.read(1 << 20), b""): oHash.update(bChunk)
            return oHash.hexdigest()
        sOld = sha(sZip) if os.path.isfile(sZip) else ""
        sNewSha = sha(sNew)
        if sNewSha == sOld:
            os.remove(sNew)
            os.utime(sZip, None)
            oKb.log("REFRESH unchanged since the last fetch (sha256 %s); the copy is kept and its clock restarted" % sNewSha)
            print("The W3C's WCAG repository has not changed since it was last fetched.")
            return sFolder
        with zipfile.ZipFile(sNew) as oZip: oZip.testzip()
        os.replace(sNew, sZip)
        shutil.rmtree(sKept)
        with zipfile.ZipFile(sZip) as oZip: oZip.extractall(sLocalSources)
        if not isRepository(sKept): raise RuntimeError("the new zip does not hold the repository as expected")
        oKb.lsSources = sourceFiles(sKept)
        oKb.log("REFRESH replaced the kept copy: sha256 %s was %s" % (sNewSha, sOld or "none"))
        oKb.say("The W3C changed its WCAG repository since the last fetch, so WCAG.db is built again from the new copy.")
        return sKept
    except Exception as oError:
        oKb.log("REFRESH failed, so the copy here is kept: %s\n%s" % (oError, traceback.format_exc()))
        print("The W3C's WCAG repository could not be checked for changes (%s); the copy here is used." % oError)
        try:
            if os.path.isfile(sNew): os.remove(sNew)
        except OSError:
            pass
        return sKept if isRepository(sKept) else ""


iRefreshDays = 7


# ---- reading HTML ------------------------------------------------------------------------------------------------

def readText(sPath):
    with open(sPath, encoding="utf-8-sig", errors="replace") as oFile: sText = oFile.read()
    # A file may open with front matter between lines of three dashes, which the W3C's site generator reads.
    if sText.startswith("---"):
        iEnd = sText.find("\n---", 3)
        if iEnd > 0: sText = sText[iEnd + 4:]
    return sText


def frontMatter(sPath):
    with open(sPath, encoding="utf-8-sig", errors="replace") as oFile: sText = oFile.read()
    if not sText.startswith("---"): return {}
    iEnd = sText.find("\n---", 3)
    dOut = {}
    for sLine in sText[3:iEnd].split("\n"):
        oMatch = re.match(r"^(\w+):\s*(.*)$", sLine)
        if oMatch: dOut[oMatch.group(1)] = oMatch.group(2).strip().strip("\"'")
    return dOut


def plain(sHtml):
    """Text without tags, spaces collapsed."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", sHtml or ""))).strip()


def balancedEnd(sHtml, iStart, sTag):
    """Where the element opened at iStart, a <sTag ...>, ends: just past its matching close tag."""
    oTag = re.compile(r"(?i)<(/?)%s\b[^>]*>" % sTag)
    iDepth = 0
    for oMatch in oTag.finditer(sHtml, iStart):
        iDepth += -1 if oMatch.group(1) else 1
        if iDepth == 0: return oMatch.end()
    return len(sHtml)


def sectionById(sHtml, sId, sTag="section"):
    oMatch = re.search(r'(?i)<%s\b[^>]*\bid="%s"[^>]*>' % (sTag, re.escape(sId)), sHtml)
    if not oMatch: return ""
    return sHtml[oMatch.start():balancedEnd(sHtml, oMatch.start(), sTag)]


def withoutElement(sHtml, sPattern, sTag):
    """The HTML with every element whose opening tag matches sPattern taken out."""
    while True:
        oMatch = re.search(sPattern, sHtml)
        if not oMatch: return sHtml
        sHtml = sHtml[:oMatch.start()] + sHtml[balancedEnd(sHtml, oMatch.start(), sTag):]


def toMarkdown(sHtml, sBase):
    """Markdown from an HTML fragment, through the kit's Pandoc route; relative links made absolute against sBase."""
    def absolute(oMatch):
        sHref = oMatch.group(2)
        if re.match(r"(?i)^(https?:|mailto:|#)", sHref): return oMatch.group(0)
        return oMatch.group(1) + urllib.request.urljoin(sBase, sHref) + oMatch.group(3)
    sHtml = re.sub(r'(?i)(<a\b[^>]*\bhref=")([^"]*)(")', absolute, sHtml)
    sMarkdown = bestMarkdown.pandoc(sPandoc, sFilter, "html", sInput=sHtml)
    sMarkdown = bestMarkdown.tidy(sMarkdown)
    return re.sub(r"\[([^\]]+)\]\(\)", r"\1", sMarkdown)


def shifted(sMarkdown, iTop):
    """Headings moved so the highest one in the text sits at level iTop."""
    liLevels = [len(s) for s in re.findall(r"(?m)^(#{1,6}) ", sMarkdown)]
    if not liLevels: return sMarkdown
    iBy = iTop - min(liLevels)
    return re.sub(r"(?m)^(#{1,6}) ", lambda o: "#" * max(1, min(6, len(o.group(1)) + iBy)) + " ", sMarkdown)


# ---- the technique associations: a JavaScript data file, read as data ---------------------------------------------

def jsValue(sText, iAt):
    """A JavaScript object literal read as Python data. The file holds objects, arrays, strings in all three quote
    marks (with no ${} inside), numbers, true, false and null, with comments and trailing commas; that is all this
    reads, and a bare word as a value is kept as its name. (Read here, so the build needs no Node.)"""
    oIdent = re.compile(r"[A-Za-z_$][\w$.]*")
    oNumber = re.compile(r"-?\d+(?:\.\d+)?")

    def skip(i):
        while i < len(sText):
            if sText[i] in " \t\r\n,": i += 1
            elif sText.startswith("//", i):
                i = sText.find("\n", i)
                if i < 0: i = len(sText)
            elif sText.startswith("/*", i): i = sText.find("*/", i) + 2
            else: break
        return i

    def string(i):
        sQuote, lsOut = sText[i], []
        i += 1
        while sText[i] != sQuote:
            if sText[i] == "\\":
                lsOut.append({"n": "\n", "t": "\t"}.get(sText[i + 1], sText[i + 1])); i += 2
            else:
                lsOut.append(sText[i]); i += 1
        return "".join(lsOut), i + 1

    def value(i):
        i = skip(i)
        c = sText[i]
        if c == "{":
            dOut = {}
            i += 1
            while True:
                i = skip(i)
                if sText[i] == "}": return dOut, i + 1
                if sText[i] in "\"'`": sKey, i = string(i)
                else:
                    oMatch = oIdent.match(sText, i); sKey = oMatch.group(0); i = oMatch.end()
                i = skip(i)
                if sText[i] != ":": raise ValueError("expected a colon near: " + sText[max(0, i - 40):i + 40])
                vItem, i = value(i + 1)
                dOut[sKey] = vItem
        if c == "[":
            lOut = []
            i += 1
            while True:
                i = skip(i)
                if sText[i] == "]": return lOut, i + 1
                vItem, i = value(i)
                lOut.append(vItem)
        if c in "\"'`": return string(i)
        oMatch = oNumber.match(sText, i)
        if oMatch: return (float(oMatch.group(0)) if "." in oMatch.group(0) else int(oMatch.group(0))), oMatch.end()
        oMatch = oIdent.match(sText, i)
        return {"true": True, "false": False, "null": None}.get(oMatch.group(0), oMatch.group(0)), oMatch.end()

    return value(iAt)[0]


def associations(sFolder):
    sText = readText(os.path.join(sFolder, "understanding", "understanding.11tydata.js"))
    iAt = sText.find("associatedTechniques:")
    if iAt < 0: raise RuntimeError("understanding.11tydata.js has no associatedTechniques; the W3C may have moved it")
    return jsValue(sText, sText.find("{", iAt))


def techniquesHtml(dEntry, dTechniques):
    """The Understanding document's Techniques section, as the W3C's own templates write it from the associations."""
    lsIds = {"sufficient": [], "advisory": [], "failure": []}

    def entry(vItem, sType):
        dItem = {"id": vItem} if isinstance(vItem, str) and vItem in dTechniques else ({"title": vItem} if isinstance(vItem, str) else vItem)
        lsOut = []
        if dItem.get("prefix"): lsOut.append(dItem["prefix"])
        if dItem.get("id"):
            sId = dItem["id"]
            dTech = dTechniques.get(sId)
            if dTech:
                lsIds[sType].append(sId)
                lsOut.append('<a href="%s">%s: %s</a>' % (dTech["url"], sId, html.escape(dTech["title"])))
            else:
                lsOut.append(sId)
        elif dItem.get("title"):
            lsOut.append(dItem["title"])
        if dItem.get("suffix"): lsOut.append(dItem["suffix"])
        return " ".join(lsOut)

    def itemList(lItems, sType, lGroups=None):
        lsOut = ["<ul>"]
        for vItem in lItems:
            dItem = vItem if isinstance(vItem, dict) else {}
            sLine = (" " + dItem.get("andConjunction", "<strong>AND</strong>") + " ").join(entry(v, sType) for v in dItem["and"]) if dItem.get("and") else entry(vItem, sType)
            if lGroups:
                sLine += "".join((" using " if i == 0 else " <strong>AND</strong> ") + "one of the following <strong>%s</strong>" % g.get("title", "")
                                 for i, g in enumerate(lGroups))
                lsOut.append("<li>%s</li>" % sLine)
            elif dItem.get("using"):
                if not dItem.get("skipUsingPhrase"):
                    sQuantity = dItem.get("usingQuantity", "one")
                    sLine += " %s%s %s %sthe following techniques" % ((dItem["usingPrefix"] + " ") if dItem.get("usingPrefix") else "",
                                                                   dItem.get("usingConjunction", "using"), sQuantity, "of " if sQuantity else "")
                lsOut.append("<li><p>%s:</p>%s</li>" % (sLine, itemList(dItem["using"], sType)))
            else:
                lsOut.append("<li>%s</li>" % sLine)
        lsOut.append("</ul>")
        return "\n".join(lsOut)

    def subsection(sType):
        lItems = dEntry.get(sType) or []
        if lItems and isinstance(lItems[0], dict) and lItems[0].get("techniques") is not None:
            lsOut = []
            for dSection in lItems:
                lsOut.append("<h4>%s</h4>" % dSection.get("title", ""))
                lsOut.append(itemList(dSection.get("techniques") or [], sType, dSection.get("groups")))
                for dGroup in dSection.get("groups") or []:
                    lsOut.append("<p><strong>%s</strong>:</p>" % dGroup.get("title", ""))
                    lsOut.append(itemList(dGroup.get("techniques") or [], sType))
                if dSection.get("note"): lsOut.append("<p>Note: %s</p>" % dSection["note"])
            return "\n".join(lsOut)
        return itemList(lItems, sType)

    lsOut = ["<section><h2>Techniques</h2>",
             "<p>Each item here is a technique, or a combination of techniques, that the W3C's Accessibility Guidelines Working Group "
             "deems sufficient for meeting this success criterion, followed by advisory techniques and known failures.</p>"]
    if dEntry.get("sufficient"):
        lsOut.append("<h3>Sufficient Techniques</h3>")
        if dEntry.get("sufficientIntro"): lsOut.append("<p>%s</p>" % dEntry["sufficientIntro"])
        lsOut.append(subsection("sufficient"))
        if dEntry.get("sufficientNote"): lsOut.append("<p>Note: %s</p>" % dEntry["sufficientNote"].strip())
    if dEntry.get("advisory"):
        lsOut.append("<h3>Advisory Techniques</h3><p>Advisory techniques go beyond what the criterion requires, for better accessibility.</p>")
        lsOut.append(subsection("advisory"))
    if dEntry.get("failure"):
        lsOut.append("<h3>Failures</h3><p>Each failure is a way content fails this success criterion.</p>")
        lsOut.append(subsection("failure"))
    lsOut.append("</section>")
    return "\n".join(lsOut), lsIds


# ---- the parts of the repository ----------------------------------------------------------------------------------

def readTechniques(sFolder, oKb):
    """Every technique and failure the W3C has not marked obsolete, by its id."""
    dOut = {}
    iObsolete = 0
    for sDir in sorted(glob.glob(os.path.join(sFolder, "techniques", "*"))):
        if not os.path.isdir(sDir): continue
        sTech = os.path.basename(sDir)
        dFolder = {}
        for sJson in glob.glob(os.path.join(sDir, "*.11tydata.json")):
            try: dFolder = json.load(open(sJson, encoding="utf-8"))
            except Exception: pass
        for sPath in sorted(glob.glob(os.path.join(sDir, "*.html"))):
            sId = os.path.splitext(os.path.basename(sPath))[0]
            if not re.match(r"^[A-Z]+\d+$", sId): continue
            sObsolete = frontMatter(sPath).get("obsoleteSince") or str(dFolder.get("obsoleteSince", "") or "")
            if sObsolete and sObsolete <= "22":
                iObsolete += 1
                continue
            sHtml = readText(sPath)
            oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sHtml)
            sType = plain((re.search(r'(?is)<p class="type">(.*?)</p>', sHtml) or re.search("()", "")).group(1)).replace("Type:", "").strip()
            sBody = re.search(r"(?is)<body[^>]*>(.*)</body>", sHtml)
            sBody = sBody.group(1) if sBody else sHtml
            sBody = withoutElement(sBody, r'(?i)<section class="meta"', "section")
            sBody = re.sub(r"(?is)<h1[^>]*>.*?</h1>", "", sBody)
            sApplies = plain(sectionById(sBody, "applicability"))
            sApplies = re.sub(r"^When to Use\s*", "", sApplies)
            sUrl = sTechniquesUrl + sTech + "/" + sId
            dOut[sId] = {"code": sId, "title": plain(oTitle.group(1)) if oTitle else sId, "technology": sTech,
                         "kind": "failure" if sTech == "failures" or sType.lower() == "failure" else "technique",
                         "applicability": sApplies[:500] or None, "html": sBody, "url": sUrl}
    oKb.log("TECHNIQUES %s read, %s obsolete left out" % (len(dOut), iObsolete))
    return dOut


def readTerms(sFolder, sIndex):
    """The glossary terms WCAG 2.2's own index includes, in its order, each with the other names it goes by."""
    lOut = []
    for sInclude in re.findall(r'data-include="(terms/[^"]+)"', sIndex):
        sHtml = readText(os.path.join(sFolder, "guidelines", *sInclude.split("/")))
        oDfn = re.search(r'(?is)<dfn\b([^>]*)>(.*?)</dfn>', sHtml)
        oDd = re.search(r"(?is)<dd\b[^>]*>(.*)</dd>", sHtml)
        if not oDfn or not oDd: continue
        sTerm = plain(oDfn.group(2))
        oLt = re.search(r'data-lt="([^"]*)"', oDfn.group(1))
        lsNames = [s.strip() for s in (oLt.group(1).split("|") if oLt else []) if s.strip()]
        sDefinition = re.sub(r'(?is)<p class="change">.*?</p>', "", oDd.group(1))
        lOut.append({"term": sTerm, "names": sorted(set([sTerm.lower()] + [s.lower() for s in lsNames])),
                     "also_called": "; ".join(s for s in lsNames if s.lower() != sTerm.lower()) or None, "html": sDefinition})
    return lOut


def termFor(sAnchor, dByName):
    """The glossary term a ReSpec link's words name: as written, or without a plural ending."""
    sKey = re.sub(r"\s+", " ", sAnchor.lower()).strip()
    for sTry in (sKey, re.sub(r"ies$", "y", sKey), re.sub(r"es$", "", sKey), re.sub(r"s$", "", sKey)):
        if sTry in dByName: return dByName[sTry]
    return None


def readCriteria(sFolder, sIndex, oKb):
    """Principles, guidelines and criteria from WCAG 2.2's index, in its order, numbered as WCAG numbers them."""
    dPrinciples, lGuidelines, lCriteria, lsRemoved = {}, [], [], []
    for iP, oPrinciple in enumerate(re.finditer(r'(?is)<section class="principle" id="([^"]+)">', sIndex), 1):
        sPrincipleHtml = sIndex[oPrinciple.start():balancedEnd(sIndex, oPrinciple.start(), "section")]
        sPrinciple = plain(re.search(r"(?is)<h2[^>]*>(.*?)</h2>", sPrincipleHtml).group(1))
        dPrinciples[sPrinciple] = plain(re.search(r"(?is)</h2>\s*<p>(.*?)</p>", sPrincipleHtml).group(1))
        for iG, oGuideline in enumerate(re.finditer(r'(?is)<section class="guideline" id="([^"]+)">', sPrincipleHtml), 1):
            sGuidelineHtml = sPrincipleHtml[oGuideline.start():balancedEnd(sPrincipleHtml, oGuideline.start(), "section")]
            sNumber = "%d.%d" % (iP, iG)
            dGuideline = {"number": sNumber, "name": plain(re.search(r"(?is)<h3[^>]*>(.*?)</h3>", sGuidelineHtml).group(1)), "principle": sPrinciple,
                          "text": plain(re.search(r"(?is)</h3>\s*<p>(.*?)</p>", sGuidelineHtml).group(1)),
                          "url": sOfficialUrl + "#" + oGuideline.group(1)}
            lGuidelines.append(dGuideline)
            for iC, sInclude in enumerate(re.findall(r'data-include="(sc/[^"]+)"', sGuidelineHtml), 1):
                sVersionDir, sFile = sInclude.split("/")[1], sInclude.split("/")[2]
                sSlug = os.path.splitext(sFile)[0]
                sHtml = readText(os.path.join(sFolder, "guidelines", *sInclude.split("/")))
                sName = plain(re.search(r"(?is)<h4[^>]*>(.*?)</h4>", sHtml).group(1))
                sCriterionNumber = "%s.%d" % (sNumber, iC)
                # REMOVED FROM WCAG 2.2: 4.1.1 Parsing, "Obsolete and removed". Its number stays a gap, as in WCAG.
                if re.search(r"(?i)obsolete|removed", sName):
                    lsRemoved.append("%s %s" % (sCriterionNumber, sName))
                    continue
                oLevel = re.search(r'(?is)<p class="conformance-level">\s*(A{1,3})\s*</p>', sHtml)
                sOwn = re.sub(r"(?is)^.*?<h4[^>]*>.*?</h4>", "", sHtml.strip())
                sOwn = re.sub(r'(?is)<p class="(conformance-level|change)">.*?</p>', "", sOwn)
                sOwn = re.sub(r"(?is)</section>\s*$", "", sOwn)
                lCriteria.append({"seq": len(lCriteria) + 1, "number": sCriterionNumber, "name": sName, "level": oLevel.group(1) if oLevel else None,
                                  "version": "2.%s" % sVersionDir[1], "guideline": "%s %s" % (sNumber, dGuideline["name"]), "principle": sPrinciple,
                                  "slug": sSlug, "versionDir": sVersionDir, "ownHtml": sOwn,
                                  "url": sUnderstandingUrl + sSlug + ".html"})
    oKb.log("CRITERIA %s in %s guidelines; removed from WCAG 2.2 and left out: %s" % (len(lCriteria), len(lGuidelines), ", ".join(lsRemoved) or "none"))
    return dPrinciples, lGuidelines, lCriteria


def understandingOf(sFolder, dCriterion, dAssoc, dTechniques):
    """The In brief answers, and the Understanding document as Markdown with its Techniques section filled in."""
    sPath = os.path.join(sFolder, "understanding", dCriterion["versionDir"], dCriterion["slug"] + ".html")
    if not os.path.isfile(sPath): return {}, "", {"sufficient": [], "advisory": [], "failure": []}
    sHtml = readText(sPath)
    sBody = re.search(r"(?is)<body[^>]*>(.*)</body>", sHtml)
    sBody = sBody.group(1) if sBody else sHtml
    dBrief = {}
    sBrief = sectionById(sBody, "brief")
    for sLabel, sKey in (("Goal", "goal"), ("What to do", "what_to_do"), ("Why it's important", "why")):
        oMatch = re.search(r"(?is)<dt>\s*%s\s*</dt>\s*<dd>(.*?)</dd>" % re.escape(sLabel).replace("'", "['\u2019]"), sBrief)
        dBrief[sKey] = plain(oMatch.group(1)) if oMatch else None
    sBody = withoutElement(sBody, r'(?i)<section\b[^>]*\bid="brief"', "section")
    sBody = re.sub(r"(?is)<h1[^>]*>.*?</h1>", "", sBody)
    sTech, dIds = techniquesHtml(dAssoc.get(dCriterion["slug"], {}), dTechniques)
    sBody = re.sub(r"(?s)\{%[^%]*include \"understanding/techniques.html\"[^%]*%\}", lambda o: sTech, sBody)
    sBody = re.sub(r"(?s)\{%.*?%\}", "", sBody)
    sMarkdown = shifted(toMarkdown(sBody, sUnderstandingUrl + dCriterion["slug"] + ".html"), 2)
    return dBrief, sMarkdown, dIds


def documentOf(sTitle, sKind, sHtml, sBase, sUrl):
    sHtml = re.sub(r"(?s)\{%.*?%\}", "", sHtml)
    sMarkdown = shifted(toMarkdown(sHtml, sBase), 2)
    sPlain = bestMarkdown.plainWords(sMarkdown)
    return {"title": sTitle, "kind": sKind, "body": sMarkdown, "plain_text": sPlain, "words": len(sPlain.split()), "url": sUrl}


def readDocuments(sFolder, sIndex, oKb):
    lOut = []
    # WCAG 2.2's own introduction, without the section on later versions, which looks ahead to a version not yet made.
    sIntro = withoutElement(sectionById(sIndex, "intro"), r'(?i)<section\b[^>]*\bid="later-versions-of-accessibility-guidelines"', "section")
    lOut.append(documentOf("Introduction to WCAG 2.2", "WCAG 2.2", sIntro, sOfficialUrl, sOfficialUrl + "#intro"))
    oConformance = re.search(r'(?is)<section>\s*<h[12]>\s*Conformance\s*</h[12]>', sIndex)
    if oConformance:
        sConf = sIndex[oConformance.start():balancedEnd(sIndex, oConformance.start(), "section")]
        lOut.append(documentOf("Conformance", "WCAG 2.2", sConf, sOfficialUrl, sOfficialUrl + "#conformance"))
    else:
        oKb.log("CHECK the conformance section was not found in the index")
    sPurposes = os.path.join(sFolder, "guidelines", "input-purposes.html")
    if os.path.isfile(sPurposes):
        lOut.append(documentOf("Input Purposes for User Interface Components", "WCAG 2.2", readText(sPurposes), sOfficialUrl, sOfficialUrl + "#input-purposes"))
    for sFile, sTitle in (("intro.html", "Introduction to Understanding WCAG 2.2"), ("conformance.html", "Understanding Conformance"),
                          ("refer-to-wcag.html", "How to Refer to WCAG 2.2 from Other Documents"),
                          ("documenting-accessibility-support.html", "Documenting Accessibility Support for Uses of a Web Technology"),
                          ("understanding-techniques.html", "Understanding Techniques for WCAG Success Criteria"),
                          ("understanding-act-rules.html", "Understanding Test Rules for WCAG Success Criteria")):
        sPath = os.path.join(sFolder, "understanding", sFile)
        if not os.path.isfile(sPath):
            oKb.log("CHECK missing %s" % sFile); continue
        sHtml = readText(sPath)
        sBody = re.search(r"(?is)<body[^>]*>(.*)</body>", sHtml)
        sBody = re.sub(r"(?is)<h1[^>]*>.*?</h1>", "", sBody.group(1) if sBody else sHtml)
        sUrl = sUnderstandingUrl + sFile
        lOut.append(documentOf(sTitle, "Understanding", sBody, sUrl, sUrl))
    for sRel, sTitle, sKind, sUrl in (("errata/22.html", "WCAG 2.2 Errata", "errata", "https://www.w3.org/WAI/WCAG22/errata/"),
                                      ("requirements/22/index.html", "Requirements for WCAG 2.2", "requirements", "https://www.w3.org/TR/wcag-2.2-requirements/")):
        sPath = os.path.join(sFolder, *sRel.split("/"))
        if not os.path.isfile(sPath):
            oKb.log("CHECK missing %s" % sRel); continue
        sHtml = readText(sPath)
        sBody = re.search(r"(?is)<body[^>]*>(.*)</body>", sHtml)
        sBody = sBody.group(1) if sBody else sHtml
        sBody = withoutElement(sBody, r'(?i)<section\b[^>]*\bid="sotd"', "section")
        sBody = re.sub(r"(?is)<h1[^>]*>.*?</h1>", "", sBody)
        lOut.append(documentOf(sTitle, sKind, sBody, sUrl, sUrl))
    for iSeq, dDoc in enumerate(lOut, 1): dDoc["seq"] = iSeq
    oKb.log("DOCUMENTS " + "; ".join("%s (%s words)" % (d["title"], d["words"]) for d in lOut))
    return lOut


def readTestRules(sFolder, dCriteriaBySlug, oKb):
    dMapping = json.load(open(os.path.join(sFolder, "guidelines", "act-mapping.json"), encoding="utf-8"))
    lOut, iLeftOut = [], 0
    for dRule in dMapping.get("act-rules", []):
        if dRule.get("deprecated") or dRule.get("proposed"):
            iLeftOut += 1
            continue
        dFront = dRule.get("frontmatter", {})
        lsNumbers = [dCriteriaBySlug[s]["number"] for s in dRule.get("successCriteria", []) if s in dCriteriaBySlug]
        lOut.append({"rule": dFront.get("id"), "title": dRule.get("title") or dFront.get("name"), "rule_type": dFront.get("rule_type"),
                     "description": (dFront.get("description") or "").strip(), "numbers": lsNumbers, "criteria": len(lsNumbers),
                     "url": "https://www.w3.org" + dRule.get("permalink", "")})
    oKb.log("TEST RULES %s approved; %s proposed or deprecated left out" % (len(lOut), iLeftOut))
    return lOut


# ---- the build ----------------------------------------------------------------------------------------------------

def insert(oDb, sTable, dRow, lsFields):
    lsUsed = [s for s in lsFields if s in dRow]
    oDb.execute('INSERT INTO "%s" (%s) VALUES (%s)' % (sTable, ", ".join('"%s"' % s for s in lsUsed), ", ".join("?" * len(lsUsed))), [dRow[s] for s in lsUsed])


def mapRow(oDb, sTbl1, sPrime1, sKind, sTbl2, sPrime2):
    oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES (?, ?, ?, ?, ?)", (sTbl1, sPrime1, sKind, sTbl2, sPrime2))


def build(oKb, sFolder):
    global sPandoc, sFilter
    sPandoc = bestMarkdown.pandocPath()
    if not sPandoc: raise RuntimeError("Pandoc was not found; the kit's conversions fetch it, so build HomerDev first")
    sFilter = bestMarkdown.filterPath(os.path.dirname(oKb.sLogPath) or sHere)
    oKb.log("SOURCE %s; Pandoc %s" % (sFolder, sPandoc))
    sIndex = readText(os.path.join(sFolder, "guidelines", "index.html"))

    dPrinciples, lGuidelines, lCriteria = readCriteria(sFolder, sIndex, oKb)
    if len(lCriteria) != iExpectedCriteria or len(lGuidelines) != iExpectedGuidelines:
        raise RuntimeError("expected %d criteria and %d guidelines in WCAG 2.2, found %d and %d; the repository may have changed"
                           % (iExpectedCriteria, iExpectedGuidelines, len(lCriteria), len(lGuidelines)))
    lTerms = readTerms(sFolder, sIndex)
    dTermByName = {}
    for dTerm in lTerms:
        for sName in dTerm["names"]: dTermByName.setdefault(sName, dTerm)
    dTechniques = readTechniques(sFolder, oKb)
    dAssoc = associations(sFolder)
    dCriteriaBySlug = {d["slug"]: d for d in lCriteria}
    # THE OFFICIAL WORDS (30 November 2026). The repository is the W3C's working copy, and its words for 6 criteria had
    # moved on from the WCAG 2.2 Recommendation ("all of the following" for "the following", among others); Jamal asked
    # for the latest official version only. Each criterion's own words now come from the published page, with its
    # links made whole; the repository still gives everything else, and its own copy still finds the glossary terms
    # a criterion uses. A criterion the page does not give keeps the repository's words, and the log says which.
    sPage = fetchOfficial(oKb)
    dOfficialHtml, sWay = officialCriteria(sPage) if sPage else ({}, "not fetched")
    if len(dOfficialHtml) * 2 < len(lCriteria): dOfficialHtml = {}
    lsFromRepository = [d["number"] for d in lCriteria if d["number"] not in dOfficialHtml]
    oKb.log("OFFICIAL words for %d of %d criteria from %s, read %s%s" % (len(lCriteria) - len(lsFromRepository), len(lCriteria), sOfficialUrl, sWay,
            "; from the repository: " + ", ".join(lsFromRepository) if lsFromRepository else ""))

    oDb = oKb.newDatabase()
    lsCriteria = ["seq", "number", "name", "level", "version", "guideline", "principle", "criterion", "goal", "what_to_do", "why",
                  "understanding", "techniques", "words", "plain_text"]
    oKb.table(oDb, "criteria", "criterion_id", lsCriteria, ["number", "name", "level"], ["number"], dTypes, ["level", "version", "guideline"])
    oKb.table(oDb, "guidelines", "guideline_id", ["number", "name", "principle", "text", "criteria"], ["number", "name"], ["number"], dTypes, ["principle"])
    oKb.table(oDb, "definitions", "definition_id", ["term", "also_called", "definition", "criteria"], ["term"], ["term"], dTypes)
    oKb.table(oDb, "techniques", "technique_id", ["code", "title", "technology", "kind", "applicability", "body", "criteria", "words", "plain_text"],
              ["code", "title"], ["code"], dTypes, ["technology", "kind"])
    oKb.table(oDb, "act_rules", "act_rule_id", ["rule", "title", "rule_type", "description", "criteria"], ["title"], ["rule"], dTypes, ["rule_type"])
    oKb.table(oDb, "publications", "publication_id", ["seq", "title", "kind", "body", "words", "plain_text"], ["title"], ["title"], dTypes, ["kind"])

    # CRITERIA, each with its In brief answers and its Understanding document; the techniques it lists become links.
    dTechCriteria = {}
    iUses, iRefers = 0, 0
    for dCriterion in lCriteria:
        oKb.heartbeat("WCAG: criterion %s of %s, %s" % (dCriterion["seq"], len(lCriteria), dCriterion["number"]))
        dBrief, sUnderstanding, dIds = understandingOf(sFolder, dCriterion, dAssoc, dTechniques)
        dCriterion.update(dBrief)
        sOfficialHtml = dOfficialHtml.get(dCriterion["number"], "")
        if sOfficialHtml: sOfficialHtml = re.sub(r'(?i)(<a\b[^>]*\bhref=")#', r"\1" + sOfficialUrl + "#", sOfficialHtml)
        # NO HOVER TEXT (30 November 2026): the published page gives each glossary link a title holding the term's
        # definition, which Pandoc keeps as the link's title, so "images of text" read on with "in order to achieve a
        # particular visual effect" -- 16 criteria differed from the official words for that alone. The titles go;
        # the definitions are in the definitions table.
        if sOfficialHtml: sOfficialHtml = re.sub(r"(?is)\s+title\s*=\s*(\"[^\"]*\"|'[^']*')", "", sOfficialHtml)
        dCriterion["criterion"] = toMarkdown(sOfficialHtml or dCriterion["ownHtml"], sOfficialUrl)
        dCriterion["understanding"] = sUnderstanding
        dCriterion["techniques"] = len(set(dIds["sufficient"] + dIds["advisory"] + dIds["failure"]))
        sPlain = bestMarkdown.plainWords(dCriterion["criterion"] + "\n\n" + sUnderstanding)
        dCriterion["plain_text"] = sPlain
        dCriterion["words"] = len(sPlain.split())
        insert(oDb, "criteria", dCriterion, lsCriteria + ["url"])
        for sType, sKind in (("sufficient", "sufficient_for"), ("advisory", "advisory_for"), ("failure", "failure_of")):
            for sId in dict.fromkeys(dIds[sType]):
                mapRow(oDb, "techniques", sId, sKind, "criteria", dCriterion["number"])
                dTechCriteria.setdefault(sId, set()).add(dCriterion["number"])
        # uses_term: the glossary terms WCAG itself links in the criterion's words, a ReSpec link with no address.
        for sAnchor in re.findall(r"(?is)<a>(.*?)</a>", dCriterion["ownHtml"]):
            dTerm = termFor(plain(sAnchor), dTermByName)
            if dTerm:
                mapRow(oDb, "criteria", dCriterion["number"], "uses_term", "definitions", dTerm["term"])
                dTerm.setdefault("used", set()).add(dCriterion["number"])
        # refers_to: another criterion's Understanding document linked from this one.
        for sOther in sorted(set(re.findall(r"Understanding/([a-z0-9-]+)(?:\.html)?\)", sUnderstanding)) - {dCriterion["slug"]}):
            if sOther in dCriteriaBySlug:
                mapRow(oDb, "criteria", dCriterion["number"], "refers_to", "criteria", dCriteriaBySlug[sOther]["number"]); iRefers += 1
    for dGuideline in lGuidelines:
        lsIn = [d for d in lCriteria if d["guideline"].split(" ")[0] == dGuideline["number"]]
        dGuideline["criteria"] = len(lsIn)
        insert(oDb, "guidelines", dGuideline, ["number", "name", "principle", "text", "criteria", "url"])
        for d in lsIn: mapRow(oDb, "criteria", d["number"], "part_of", "guidelines", dGuideline["number"])
    for dTerm in lTerms:
        dTerm["definition"] = toMarkdown(dTerm["html"], sOfficialUrl)
        dTerm["criteria"] = len(dTerm.get("used", ()))
        iUses += dTerm["criteria"]
        insert(oDb, "definitions", dTerm, ["term", "also_called", "definition", "criteria"])
    iTech = 0
    for sId, dTech in sorted(dTechniques.items()):
        iTech += 1
        oKb.heartbeat("WCAG: technique %s of %s, %s" % (iTech, len(dTechniques), sId))
        dTech["body"] = shifted(toMarkdown(dTech["html"], dTech["url"]), 2)
        sPlain = bestMarkdown.plainWords(dTech["title"] + "\n\n" + dTech["body"])
        dTech["plain_text"] = sPlain
        dTech["words"] = len(sPlain.split())
        dTech["criteria"] = len(dTechCriteria.get(sId, ()))
        insert(oDb, "techniques", dTech, ["code", "title", "technology", "kind", "applicability", "body", "criteria", "words", "plain_text", "url"])
    lRules = readTestRules(sFolder, dCriteriaBySlug, oKb)
    for dRule in lRules:
        insert(oDb, "act_rules", dRule, ["rule", "title", "rule_type", "description", "criteria", "url"])
        for sNumber in dRule["numbers"]: mapRow(oDb, "act_rules", dRule["rule"], "tests", "criteria", sNumber)
    lDocuments = readDocuments(sFolder, sIndex, oKb)
    for dDoc in lDocuments: insert(oDb, "publications", dDoc, ["seq", "title", "kind", "body", "words", "plain_text", "url"])
    oKb.log("LINKS %s part_of, %s uses_term, %s refers_to, %s technique links, %s tests; %s glossary terms used by no criterion's own words"
            % (len(lCriteria), iUses, iRefers, sum(len(v) for v in dTechCriteria.values()), sum(d["criteria"] for d in lRules),
               sum(1 for t in lTerms if not t["criteria"])))

    # PICK LISTS, each with words for its values.
    sSource = os.path.splitext(os.path.basename(oKb.sScript))[0]
    def pick(sTbl, sFld, dValues):
        for iOrdinal, (sValue, sWords) in enumerate(sorted(dValues.items(), key=lambda t: t[0].lower()), 1):
            oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, ?, ?, ?, ?, ?)", (sSource, sTbl, sFld, sValue, iOrdinal, sWords))
    for sTbl in ("criteria", "guidelines"): pick(sTbl, "principle", dPrinciples)
    pick("criteria", "level", dLevels)
    pick("criteria", "version", dVersions)
    pick("techniques", "technology", {k: v for k, v in dTechnologies.items() if any(t["technology"] == k for t in dTechniques.values())})
    pick("techniques", "kind", {"failure": "A way content fails a criterion.", "technique": "A way to meet a criterion, or to go beyond it."})
    pick("act_rules", "rule_type", {"atomic": "A rule that tests one thing directly.", "composite": "A rule that combines the results of other rules."})
    pick("publications", "kind", dDocumentKinds)
    pick("maps", "kind", dMapKinds)

    oKb.describe(oDb, {
        ("*", ""): "WCAG 2.2 in a database: each success criterion with its W3C Understanding document and techniques, the guidelines, the glossary, the W3C's techniques and failures, its approved ACT test rules, and WCAG 2.2's other documents, searched by full text. From the W3C's WCAG repository; W3C text Copyright World Wide Web Consortium, used under the W3C Document License.",
        ("criteria", ""): "The 86 success criteria of WCAG 2.2, one a row, in WCAG's order; maps links each to its guideline, the glossary terms in its words, the criteria its Understanding document links, its techniques and its test rules.",
        ("criteria", "seq"): "The criterion's place in WCAG's own order, so 1.4.10 comes after 1.4.9.",
        ("criteria", "number"): "The criterion's number: principle, guideline and criterion, such as 2.4.7. 4.1.1 is a gap: WCAG 2.2 removed Parsing.",
        ("criteria", "name"): "The criterion's short name, such as Focus Visible.",
        ("criteria", "level"): "The conformance level: A, AA or AAA. F4 says what each means.",
        ("criteria", "version"): "The WCAG version that added the criterion: 2.0, 2.1 or 2.2. A filter on 2.2 finds what is new.",
        ("criteria", "guideline"): "The guideline the criterion is under, by number and name.",
        ("criteria", "principle"): "The principle the criterion is under: Perceivable, Operable, Understandable or Robust.",
        ("criteria", "criterion"): "The success criterion's own words, the normative requirement.",
        ("criteria", "goal"): "In brief: what the criterion is for.",
        ("criteria", "what_to_do"): "In brief: what an author does to meet it.",
        ("criteria", "why"): "In brief: who it helps, and how.",
        ("criteria", "understanding"): "The W3C Understanding document: intent, benefits, examples, resources, and the techniques and failures. Control+Shift+H shows it as a web page.",
        ("criteria", "techniques"): "How many techniques and failures the Understanding document lists.",
        ("criteria", "words"): "How many words the criterion and its Understanding document hold.",
        ("criteria", "plain_text"): "The criterion and its Understanding document as words alone, which the full-text index reads.",
        ("criteria", "url"): "The Understanding document at W3C.",
        ("guidelines", ""): "The 13 WCAG 2.2 guidelines, one a row; Shift+W on one says its criteria.",
        ("guidelines", "number"): "The guideline's number, such as 1.4.",
        ("guidelines", "name"): "The guideline's name, such as Distinguishable.",
        ("guidelines", "principle"): "The principle the guideline is under.",
        ("guidelines", "text"): "The guideline's own words.",
        ("guidelines", "criteria"): "How many success criteria the guideline holds.",
        ("guidelines", "url"): "The guideline in the WCAG 2.2 Recommendation at W3C.",
        ("definitions", ""): "The WCAG 2.2 glossary, one term and its definition a row; where a criterion uses a defined term, the definition applies, and Shift+W says which criteria use it.",
        ("definitions", "term"): "The term WCAG defines.",
        ("definitions", "also_called"): "Other words WCAG uses for the same term, such as a plural.",
        ("definitions", "definition"): "WCAG's definition, with its notes and examples.",
        ("definitions", "criteria"): "How many criteria link the term in their own words.",
        ("techniques", ""): "The W3C's techniques and failures for WCAG 2.2, one a row, less those it marks obsolete; Shift+W on one says the criteria it serves.",
        ("techniques", "code"): "The technique's code, such as H37 or F65; its letters name its technology.",
        ("techniques", "title"): "What the technique does, or the failure it describes.",
        ("techniques", "technology"): "The technology it applies to, such as html or aria; F4 says what each means.",
        ("techniques", "kind"): "technique, a way to meet or go beyond a criterion; or failure, a way content fails one.",
        ("techniques", "applicability"): "When to use it, in the W3C's words.",
        ("techniques", "body"): "The technique: description, examples, tests and resources. Control+Shift+H shows it as a web page.",
        ("techniques", "criteria"): "How many success criteria list it.",
        ("techniques", "words"): "How many words the technique holds.",
        ("techniques", "plain_text"): "The technique as words alone, which the full-text index reads.",
        ("techniques", "url"): "The technique at W3C.",
        ("act_rules", ""): "The W3C's approved ACT rules, Accessibility Conformance Testing, one a row: tests that tools and people can run the same way; Shift+W says the criteria each tests.",
        ("act_rules", "rule"): "The rule's short id at W3C.",
        ("act_rules", "title"): "What the rule checks.",
        ("act_rules", "rule_type"): "atomic, testing one thing; or composite, combining other rules.",
        ("act_rules", "description"): "What the rule checks, in a sentence.",
        ("act_rules", "criteria"): "How many success criteria the rule tests.",
        ("act_rules", "url"): "The rule at W3C.",
        ("publications", ""): "The W3C's publications for WCAG 2.2 beyond its criteria, one a row: its introduction, conformance and input purposes, the general Understanding documents, the errata and the requirements.",
        ("publications", "seq"): "The document's place in this list.",
        ("publications", "title"): "The document's title.",
        ("publications", "kind"): "What the document is: part of WCAG 2.2, an Understanding document, errata or requirements.",
        ("publications", "body"): "The document, as Markdown. Control+Shift+H shows it as a web page.",
        ("publications", "words"): "How many words the document holds.",
        ("publications", "plain_text"): "The document as words alone, which the full-text index reads.",
        ("publications", "url"): "The document at W3C."})
    # THE DATABASE'S FACTS (29 November 2026, the library plan). The W3C Document License (2023) lets the documents be
    # copied in any medium, without fee, provided each copy carries a link to the original, the W3C's copyright notice
    # and the document's status; the notice fact carries all three, inside the database, so it travels with the file.
    oKb.facts(oDb, {
        "license": "W3C Document License (2023)",
        "licenseUrl": "https://www.w3.org/copyright/document-license-2023/",
        "notice": ("Includes material copied from Web Content Accessibility Guidelines (WCAG) 2.2, W3C Recommendation 12 December 2024 "
                   "(https://www.w3.org/TR/WCAG22/), and from its Understanding, Techniques and ACT rule documents. "
                   "Copyright 2020-2024 World Wide Web Consortium (W3C). Used under the W3C Document License: "
                   "https://www.w3.org/copyright/document-license-2023/"),
        "source": "W3C, Web Content Accessibility Guidelines (WCAG) 2.2 and its supporting documents, from the W3C's wcag repository",
        "sourceUrl": "https://github.com/w3c/wcag",
    })
    oKb.index(oDb, "criteria", "criterion_id", ["number", "name", "criterion", "goal", "what_to_do", "why", "plain_text", "tags"],
              "bm25(5.0, 10.0, 5.0, 3.0, 3.0, 3.0, 1.0, 1.0)", lsSamples, ["number", "name"])
    oKb.index(oDb, "definitions", "definition_id", ["term", "also_called", "definition"], "bm25(10.0, 5.0, 1.0)", ["focus", "\"keyboard interface\""], ["term"])
    oKb.index(oDb, "techniques", "technique_id", ["code", "title", "applicability", "plain_text"], "bm25(10.0, 8.0, 3.0, 1.0)", ["alt", "\"aria-label\"", "contrast"], ["code", "title"])
    oKb.index(oDb, "act_rules", "act_rule_id", ["title", "description"], "bm25(10.0, 3.0)", ["name", "contrast"], ["title"])
    oKb.index(oDb, "publications", "publication_id", ["title", "plain_text"], "bm25(10.0, 1.0)", ["conformance", "\"accessibility supported\""], ["title"])
    iWords = sum(d["words"] for d in lCriteria) + sum(d["words"] for d in dTechniques.values()) + sum(d["words"] for d in lDocuments)
    return oKb.finish(oDb, "%s, %s, %s, %s, %s, %s; %s words" % (
        kbCore.plural(len(lCriteria), "criterion", "criteria"), kbCore.plural(len(lGuidelines), "guideline"), kbCore.plural(len(lTerms), "glossary term"),
        kbCore.plural(len(dTechniques), "technique"), kbCore.plural(len(lRules), "test rule"), kbCore.plural(len(lDocuments), "document"), "{:,}".format(iWords)))


# ---- the official text --------------------------------------------------------------------------------------------

def officialCriteria(sPage):
    """Each criterion's own words on the official WCAG 2.2 page, as HTML, by number, and how they were found. The
    criterion's heading, its level, its change note and ReSpec's own labels are left out.

    BY HEADING WHEN NO SECTION SAYS sc (30 November 2026). Jamal's build fetched the page whole -- ReSpec 35.2, 140
    sections and 97 h4 headings -- and not one section carried the class sc this looked for. Each criterion is an h4
    whose words begin with its number, so each is also found that way: its words run from its heading to the next
    heading of level 2 to 4, or the end of its section."""
    def cleaned(sBody):
        sBody = re.sub(r'(?is)<(p|div) class="(conformance-level|change|doclinks)"[^>]*>.*?</\1>', "", sBody)
        sBody = re.sub(r"(?is)<a [^>]*class=\"self-link\"[^>]*>.*?</a>", "", sBody)
        # ReSpec's own labels, which the source does not hold: "Note 1", "Example", section numbers.
        return re.sub(r'(?is)<(div|span|bdi)\b[^>]*class="[^"]*\b(note-title|marker|secno|example-title)\b[^"]*"[^>]*>.*?</\1>', "", sBody)
    dBySection = {}
    for oSc in re.finditer(r'(?is)<section\b[^>]*class="[^"]*\bsc\b[^"]*"[^>]*>', sPage):
        sSc = sPage[oSc.start():balancedEnd(sPage, oSc.start(), "section")]
        oHead = re.search(r"(?is)<h4[^>]*>(.*?)</h4>", sSc)
        if not oHead: continue
        oNumber = re.search(r"(\d\.\d+\.\d+)", plain(oHead.group(1)))
        if oNumber: dBySection[oNumber.group(1)] = cleaned(re.sub(r"(?is)<h4[^>]*>.*?</h4>", "", sSc))
    if len(dBySection) * 2 >= iExpectedCriteria: return dBySection, "by sections of class sc"
    dByHeading = {}
    lHeads = list(re.finditer(r"(?is)<h([2-4])\b[^>]*>(.*?)</h\1>", sPage))
    for iAt, oHead in enumerate(lHeads):
        if oHead.group(1) != "4": continue
        oNumber = re.match(r"\s*(?:Success Criterion\s+)?(\d\.\d+\.\d+)\b", plain(oHead.group(2)))
        if not oNumber or oNumber.group(1) in dByHeading: continue
        iEnd = lHeads[iAt + 1].start() if iAt + 1 < len(lHeads) else len(sPage)
        sBody = sPage[oHead.end():iEnd]
        oClose = re.search(r"(?is)</section>", sBody)
        if oClose: sBody = sBody[:oClose.start()]
        dByHeading[oNumber.group(1)] = cleaned(sBody)
    return (dByHeading, "by h4 headings") if len(dByHeading) > len(dBySection) else (dBySection, "by sections of class sc")


def fetchOfficial(oKb):
    """The official WCAG 2.2 page's text, or "" when it cannot be had (logged)."""
    try:
        oRequest = urllib.request.Request(sOfficialUrl, headers={"User-Agent": "DbDo-makeWCAG"})
        with urllib.request.urlopen(oRequest, timeout=120) as oResponse: return oResponse.read().decode("utf-8", "replace")
    except Exception as oError:
        oKb.log("OFFICIAL page not fetched: %s" % oError)
        return ""


def check(oKb):
    """Each criterion's words in WCAG.db against the official WCAG 2.2 page; every difference logged. Returns 0 when they
    agree or the page cannot be had (said so), 2 when any differ."""
    import sqlite3
    # ONCE PER DATABASE (29 November 2026): build.cmd asks on every build, but the page is fetched only when WCAG.db has
    # changed since the last comparison; the stamp, in DbDo's sources folder, keeps the database's time and the answer.
    # The stamp's name changed on 30 November 2026, when a page not recognized stopped counting as 86 differences, so the
    # stamp that recorded that answer is not trusted.
    sStamp = os.path.join(sLocalSources, "wcag-official-check2.txt")
    sWhen = "%.0f" % os.path.getmtime(oKb.sTarget) if os.path.isfile(oKb.sTarget) else ""
    try:
        lsStamp = open(sStamp, encoding="utf-8").read().split("\n", 1)
        if sWhen and lsStamp[0].strip() == sWhen:
            print(lsStamp[1].strip() if len(lsStamp) > 1 else "WCAG.db was compared with the official page before; nothing has changed.")
            return 0
    except OSError:
        pass
    oKb.startLog()
    oKb.log("CHECK against %s" % sOfficialUrl)
    sPage = fetchOfficial(oKb)
    if not sPage:
        oKb.say("WCAG.db was not compared with the official WCAG 2.2 page, which could not be fetched; the log says why.")
        return 0
    def words(sText): return re.sub(r"[^a-z0-9]+", " ", html.unescape(sText).lower()).split()
    dOfficialHtml, sWay = officialCriteria(sPage)
    dOfficial = dict((sNumber, words(plain(sBody))) for sNumber, sBody in dOfficialHtml.items())
    oKb.log("CHECK read %d criteria from the page, %s" % (len(dOfficial), sWay))
    # A PAGE NOT RECOGNIZED IS NOT 86 DIFFERENCES (30 November 2026). Jamal's build fetched the page and found none of
    # its criteria, so every one was reported as differing. When fewer than half are found, the page is not the one the
    # parser knows (a changed layout, or a page put in front of it); say so, keep a copy for the next cycle to study,
    # and write no stamp, so the next build asks again.
    oDbCount = sqlite3.connect(oKb.sTarget)
    iExpected = oDbCount.execute("SELECT count(*) FROM criteria").fetchone()[0]
    oDbCount.close()
    if len(dOfficial) * 2 < iExpected:
        sCopy = os.path.join(sLocalSources, "wcag-official-page.html")
        try:
            os.makedirs(sLocalSources, exist_ok=True)
            with open(sCopy, "w", encoding="utf-8") as fCopy: fCopy.write(sPage)
        except OSError as oError:
            sCopy = "not saved: %s" % oError
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sPage)
        oKb.log("CHECK page not recognized: %d characters, title \"%s\", %d criteria sections found of %d; %d <section> tags, %d h4 tags; copy %s"
                % (len(sPage), plain(oTitle.group(1)) if oTitle else "", len(dOfficial), iExpected, len(re.findall(r"(?i)<section\b", sPage)),
                   len(re.findall(r"(?i)<h4\b", sPage)), sCopy))
        oKb.log("CHECK page begins: %s" % re.sub(r"\s+", " ", sPage[:1500]))
        oKb.say("WCAG.db was not compared: the official WCAG 2.2 page did not look as expected. The log says what came back.")
        return 0
    oDb = sqlite3.connect(oKb.sTarget)
    lsDiffer = []
    iCompared = 0
    for sNumber, sName, sCriterion in oDb.execute("SELECT number, name, criterion FROM criteria ORDER BY seq"):
        lsOurs = words(bestMarkdown.plainWords(sCriterion or ""))
        lsTheirs = dOfficial.get(sNumber)
        if lsTheirs is None:
            lsDiffer.append(sNumber); oKb.log("DIFFER %s %s: not found on the official page" % (sNumber, sName)); continue
        iCompared += 1
        if lsOurs != lsTheirs:
            # The first place the words part, with a little on each side, is what a person needs to judge it.
            iAt = next((i for i, (a, b) in enumerate(zip(lsOurs, lsTheirs)) if a != b), min(len(lsOurs), len(lsTheirs)))
            lsDiffer.append(sNumber)
            oKb.log("DIFFER %s %s at word %d: WCAG.db \"%s\"; official \"%s\"" % (sNumber, sName, iAt, " ".join(lsOurs[max(0, iAt - 6):iAt + 10]),
                                                                              " ".join(lsTheirs[max(0, iAt - 6):iAt + 10])))
    oDb.close()
    oKb.log("CHECK %d compared, %d differ" % (iCompared, len(lsDiffer)))
    if lsDiffer:
        sAnswer = "WCAG.db's words differ from the official WCAG 2.2 page in %s: %s. The log of the comparison shows where." % (
            kbCore.plural(len(lsDiffer), "criterion", "criteria"), ", ".join(lsDiffer))
    else:
        sAnswer = "WCAG.db matches the official WCAG 2.2 page in all %d criteria." % iCompared
    oKb.say(sAnswer)
    try:
        os.makedirs(sLocalSources, exist_ok=True)
        with open(sStamp, "w", encoding="utf-8") as fStamp: fStamp.write(sWhen + "\n" + sAnswer + "\n")
    except OSError as oError:
        oKb.log("CHECK could not write its stamp: %s" % oError)
    return 2 if lsDiffer else 0


def main(lsArgs):
    oKb = kbCore.Builder("WCAG", "wcag", __file__)
    if "--check" in lsArgs: return check(oKb)
    sFolder = findRepository(lsArgs, oKb)
    if sFolder and "--fetch" in lsArgs: sFolder = refreshRepository(oKb, sFolder)
    if not sFolder and "--fetch" in lsArgs:
        oKb.startLog()
        sFolder = fetchRepository(oKb)
        if sFolder: oKb.lsSources = sourceFiles(sFolder)
    if not sFolder:
        # NOT AN ERROR (29 November 2026). WCAG.db ships built, so a computer without the repository keeps it.
        print("WCAG.db is kept as it ships; the W3C's WCAG repository is not on this computer (makeWCAG --fetch gets it).")
        return 0
    if "--due" in lsArgs and not oKb.isDue():
        print("WCAG.db is current.")
        return 0
    if oKb.fLog is None: oKb.startLog()
    try:
        return build(oKb, sFolder)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("WCAG.db was not built: %s" % oError)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
