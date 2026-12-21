r"""addImages.py -- gives every template table that knows its records' Wikidata items an image field, filled with each
item's free picture.

WHY (20 December 2026, Jamal: "I am also wondering whether I should add an "image" field as a standard column of
DbDo ... It seems like sighted people like to view images a lot"; then "Yes go ahead ... Clearly distinguish in Homer
guidelines, documentation, and practice, the difference(s) between the optional, image field, and the standard, url
field"). The ruling: image is an optional field, TEXTURL, the address of one picture of the record, in a table whose
every record is one thing worth seeing; url stays the standard field, the page most about the record. A table with
a wikidata field already knows its records' Wikidata items, and Wikidata's image property (P18) names a Wikimedia
Commons file, whose license lets anyone show it with credit. So such a table gets an image field, and each record
whose item has a picture gets its address.

WHAT IT DOES. For each templates\<name>\<name>.db, each table with a wikidata field: adds image TEXTURL when missing
(the template check then puts it in the table's own order, as the last data field, and has the edited trigger watch
it); asks Wikidata, 200 items at a time, about the items not asked lately; and writes the picture's address where a
record's image is empty, never over one a builder or a person gave. A record whose item has no picture keeps an
empty image.

WORDS ABOUT THE PICTURE (21 December 2026, Jamal approved: image stays TEXTURL, the words go beside it). A table with
an image field also gets two optional companions, kept right after it:
    image_summary  TEXTLINE      the alt text, one line of at most 250 characters, as the IPTC caption standard caps it;
    image_details  TEXTINIX      the long description, the picture's author, license and source, as inix keys
                                 (description, author, license, license_url, source, source_url), since many
                                 Commons pictures are CC BY-SA and ask for that credit wherever they are shown.
                                 INIX, NOT MARKDOWN (21 December 2026, Jamal: "inix content is easy to parse"): the
                                 details are key/value facts, and a second Markdown field would make Browse HTML
                                 and Hear Text ask which field to use in every table with pictures.
Both come from Wikimedia Commons' own record of the file (its extmetadata: ImageDescription, ObjectName, Artist,
LicenseShortName, LicenseUrl), asked 50 files at a time, and are written only where a record's image_summary is
empty, never over words a builder or a person gave. DbDo's Describe Image (Alt+I) reads them first, and Browse HTML
puts the summary in the picture's alt text.

KEPT ANSWERS. data\images\wikidataImages.json keeps each item's answer and when it was asked, so a build asks only
about items not asked in 60 days, or 14 for an item that had no picture then. The file stays on this computer.

    scripts\addImages [--seconds <n>] [--offline]

--seconds caps the time spent asking Wikidata (default 300); --offline asks nothing and uses the kept answers. A
detailed log goes to logs\DbDo-addImages-<stamp>.log. Exit code 0, or 1 when a database could not be changed.
"""

import datetime, glob, json, os, platform, re, sqlite3, sys, time, traceback, urllib.parse, urllib.request

sProject = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sCache = os.path.join(sProject, "data", "images", "wikidataImages.json")
sLogPath = os.path.join(sProject, "logs", "DbDo-addImages-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
sCommonsCache = os.path.join(sProject, "data", "images", "commonsInfo.json")
sEndpoint = "https://query.wikidata.org/sparql"
sCommonsApi = "https://commons.wikimedia.org/w/api.php"
iCommonsBatch, iSummaryMax = 50, 250
# Wikidata asks every client to name itself; the project's page is its contact, as homerFetch's agent is.
sUserAgent = "DbDo-addImages/1 (+https://github.com/JamalMazrui/DbDo)"
iBatch, iFreshDays, iFreshEmptyDays, iWidth = 200, 60, 14, 400
reQid = re.compile(r"\bQ\d+\b")
fLog = None


def log(sText):
    global fLog
    if fLog is None:
        os.makedirs(os.path.dirname(sLogPath), exist_ok=True)
        fLog = open(sLogPath, "w", encoding="utf-8-sig", newline="\r\n")
    fLog.write(datetime.datetime.now().strftime("%H:%M:%S ") + sText + "\n")
    fLog.flush()


def say(sText):
    print(sText, flush=True)
    log("SAY " + sText)


def quoted(sName): return '"' + sName.replace('"', '""') + '"'


def readCache():
    try:
        with open(sCache, encoding="utf-8-sig") as f: return json.load(f)
    except (OSError, ValueError): return {}


def writeCache(dCache):
    os.makedirs(os.path.dirname(sCache), exist_ok=True)
    with open(sCache, "w", encoding="utf-8-sig", newline="\r\n") as f: json.dump(dCache, f, ensure_ascii=False, indent=0, sort_keys=True)


def isFresh(dAnswer):
    """True when an item's kept answer is recent enough to use without asking again."""
    try: nAge = (datetime.datetime.now() - datetime.datetime.strptime(dAnswer["asked"], "%Y-%m-%d")).days
    except (KeyError, ValueError): return False
    return nAge < (iFreshDays if dAnswer.get("file") else iFreshEmptyDays)


def askWikidata(lsQids):
    """{qid: Commons file name or ""} for these items, from Wikidata's image property; raises on a failed request."""
    sQuery = "SELECT ?item ?image WHERE { VALUES ?item { %s } OPTIONAL { ?item wdt:P18 ?image } }" % " ".join("wd:" + s for s in lsQids)
    oRequest = urllib.request.Request(sEndpoint, data=urllib.parse.urlencode({"query": sQuery, "format": "json"}).encode("utf-8"),
                                      headers={"User-Agent": sUserAgent, "Accept": "application/sparql-results+json"})
    with urllib.request.urlopen(oRequest, timeout=90) as oResponse: dAnswer = json.load(oResponse)
    dFound = dict((s, "") for s in lsQids)
    for d in dAnswer.get("results", {}).get("bindings", []):
        sQid = d["item"]["value"].rsplit("/", 1)[-1]
        sImage = d.get("image", {}).get("value", "")
        # An item with several pictures keeps the first one Wikidata gives.
        if sImage and not dFound.get(sQid): dFound[sQid] = urllib.parse.unquote(sImage.rsplit("/", 1)[-1])
    return dFound


def readJson(sPath):
    try:
        with open(sPath, encoding="utf-8-sig") as f: return json.load(f)
    except (OSError, ValueError): return {}


def writeJson(sPath, dData):
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    with open(sPath, "w", encoding="utf-8-sig", newline="\r\n") as f: json.dump(dData, f, ensure_ascii=False, indent=0, sort_keys=True)


def plainText(sHtml):
    """Commons' extmetadata values are HTML; the words alone, spaces tidied."""
    import html as htmlModule
    sText = re.sub(r"<[^>]+>", " ", sHtml or "")
    return re.sub(r"\s+", " ", htmlModule.unescape(sText)).strip()


def askCommons(lsFiles):
    """{file: {"description", "name", "artist", "license", "licenseUrl"}} from Commons for up to 50 file names; raises
    on a failed request. A file Commons does not know gets {} so it is not asked again soon."""
    dQuery = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "extmetadata", "iiextmetadatalanguage": "en",
              "iiextmetadatafilter": "ImageDescription|ObjectName|Artist|LicenseShortName|LicenseUrl",
              "titles": "|".join("File:" + s for s in lsFiles)}
    oRequest = urllib.request.Request(sCommonsApi + "?" + urllib.parse.urlencode(dQuery), headers={"User-Agent": sUserAgent})
    with urllib.request.urlopen(oRequest, timeout=90) as oResponse: dAnswer = json.load(oResponse)
    dQuery = dAnswer.get("query", {})
    dTitle = dict((s, s) for s in ("File:" + f for f in lsFiles))
    for d in dQuery.get("normalized", []): dTitle[d.get("from", "")] = d.get("to", "")
    dByTitle = {}
    for dPage in dQuery.get("pages", {}).values():
        lInfo = dPage.get("imageinfo") or [{}]
        dMeta = lInfo[0].get("extmetadata", {})
        dByTitle[dPage.get("title", "")] = dict((sKey, plainText(dMeta.get(sField, {}).get("value", ""))) for sKey, sField in
            (("description", "ImageDescription"), ("name", "ObjectName"), ("artist", "Artist"), ("license", "LicenseShortName"), ("licenseUrl", "LicenseUrl")))
    return dict((sFile, dByTitle.get(dTitle.get("File:" + sFile, ""), {})) for sFile in lsFiles)


def summaryOf(dInfo):
    """The alt text: the description's first sentence, else the picture's title, cut at a word to 250 characters."""
    sText = dInfo.get("description", "")
    oSentence = re.match(r"(.+?[.!?])(\s|$)", sText)
    if oSentence and len(oSentence.group(1)) >= 20: sText = oSentence.group(1)
    if not sText: sText = dInfo.get("name", "")
    if len(sText) > iSummaryMax: sText = sText[:iSummaryMax].rsplit(" ", 1)[0].rstrip(",;:") + "..."
    return sText


def inixValue(sKey, sValue):
    """One inix pair. A value with a line break or an equals sign is fenced with backticks, or with triple quotes
    when it holds a backtick, as the inix rules say; any other value is one plain line."""
    sValue = (sValue or "").strip()
    if "\n" not in sValue and "=" not in sValue: return "%s=%s" % (sKey, sValue)
    sFence = '"""' if "`" in sValue else "`"
    return "%s=%s\n%s\n%s" % (sKey, sFence, sValue, sFence)


def detailsOf(sFile, dInfo):
    """The picture's details as inix: its long description, then the credit Commons asks for -- author, license and
    the file's own page. Empty values are left out, as a field earns its line."""
    lPairs = [("description", dInfo.get("description", "")), ("author", dInfo.get("artist", "")), ("license", dInfo.get("license", "")),
              ("license_url", dInfo.get("licenseUrl", "")), ("source", "Wikimedia Commons"),
              ("source_url", "https://commons.wikimedia.org/wiki/File:%s" % urllib.parse.quote(sFile.replace(" ", "_")))]
    return "\n".join(inixValue(sKey, sValue) for sKey, sValue in lPairs if sValue)


def commonsFile(sUrl):
    """The Commons file name in an image address addImages wrote; "" for any other address."""
    oMatch = re.match(r"^https?://commons\.wikimedia\.org/wiki/Special:FilePath/([^?#]+)", sUrl or "", re.I)
    return urllib.parse.unquote(oMatch.group(1)).replace("_", " ") if oMatch else ""


def imageUrl(sFile):
    """The picture's address: its Commons file, scaled to iWidth pixels wide, so a page of them stays light."""
    return "https://commons.wikimedia.org/wiki/Special:FilePath/%s?width=%d" % (urllib.parse.quote(sFile.replace(" ", "_")), iWidth)


def wikidataTables(oDb):
    """The user tables whose records name their Wikidata items."""
    lOut = []
    for (sTable,) in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite%' AND name NOT LIKE '%_fts%'").fetchall():
        if sTable in ("defs", "maps", "files"): continue
        if "wikidata" in [r[1] for r in oDb.execute("PRAGMA table_info(%s)" % quoted(sTable))]: lOut.append(sTable)
    return lOut


def main(lsArgs):
    lsLower = [s.lower() for s in lsArgs]
    nSeconds = 300.0
    if "--seconds" in lsLower:
        iAt = lsLower.index("--seconds")
        if iAt + 1 < len(lsArgs) and re.match(r"^\d+(\.\d+)?$", lsArgs[iAt + 1]): nSeconds = float(lsArgs[iAt + 1])
    bOffline = "--offline" in lsLower
    log("addImages started: %s" % os.path.abspath(__file__))
    log("python %s on %s; cwd %s; command line %s" % (sys.version.split()[0], platform.platform(), os.getcwd(), " ".join(sys.argv)))
    log("settings: seconds %d; offline %s; cache %s; batch %d; fresh %d days, %d for an item with no picture" % (nSeconds, bOffline, sCache, iBatch, iFreshDays, iFreshEmptyDays))
    dCache = readCache()
    dTargets = {}
    for sDb in sorted(glob.glob(os.path.join(sProject, "templates", "*", "*.db"))):
        if os.path.basename(os.path.dirname(sDb)).lower() + ".db" != os.path.basename(sDb).lower(): continue
        try:
            with sqlite3.connect(sDb) as oDb: lTables = wikidataTables(oDb)
        except sqlite3.Error as oError:
            log("SKIP %s: %s" % (sDb, oError)); continue
        if lTables: dTargets[sDb] = lTables
    if not dTargets:
        say("Images: no template table has Wikidata ids.")
        return 0
    say("Images: %d databases have tables with Wikidata ids: %s." % (len(dTargets), ", ".join(os.path.basename(s)[:-3] for s in dTargets)))
    setAll = set()
    for sDb, lTables in dTargets.items():
        with sqlite3.connect(sDb) as oDb:
            for sTable in lTables:
                for (sValue,) in oDb.execute("SELECT wikidata FROM %s WHERE coalesce(wikidata, '') <> ''" % quoted(sTable)):
                    oMatch = reQid.search(str(sValue))
                    if oMatch: setAll.add(oMatch.group(0))
    lsDue = sorted(s for s in setAll if not isFresh(dCache.get(s, {})))
    log("ITEMS %d named, %d due to ask" % (len(setAll), len(lsDue)))
    if lsDue and not bOffline and nSeconds > 0:
        say("Images: asking Wikidata about %d items, up to %d seconds." % (len(lsDue), nSeconds))
        nStart, iAsked = time.time(), 0
        for iAt in range(0, len(lsDue), iBatch):
            if time.time() - nStart > nSeconds:
                say("Images: time is up; %d items wait for the next build." % (len(lsDue) - iAt)); break
            lsBatch = lsDue[iAt:iAt + iBatch]
            try:
                dFound = askWikidata(lsBatch)
            except Exception as oError:
                log("ASK failed for %d items starting %s: %s" % (len(lsBatch), lsBatch[0], oError))
                say("Images: Wikidata did not answer (%s); the rest wait for the next build." % str(oError)[:120])
                break
            sToday = datetime.date.today().isoformat()
            for sQid, sFile in dFound.items(): dCache[sQid] = {"file": sFile, "asked": sToday}
            iAsked += len(lsBatch)
            log("ASKED %d items, %d with a picture" % (len(lsBatch), sum(1 for s in dFound.values() if s)))
            if iAsked % 1000 < iBatch: say("  images: %d of %d items asked" % (iAsked, len(lsDue)))
            writeCache(dCache)
            time.sleep(1.0)
    # COMMONS' WORDS ABOUT EACH PICTURE, within the same time budget, for files not asked lately.
    dCommons = readJson(sCommonsCache)
    setFiles = set(d.get("file") for d in dCache.values() if d.get("file"))
    lsFilesDue = sorted(s for s in setFiles if not isFresh(dict(dCommons.get(s, {}), file="x")))
    log("FILES %d pictures known, %d due to ask Commons about" % (len(setFiles), len(lsFilesDue)))
    if lsFilesDue and not bOffline and nSeconds > 0:
        say("Images: asking Wikimedia Commons about %d pictures." % len(lsFilesDue))
        nStart, iAsked = time.time(), 0
        for iAt in range(0, len(lsFilesDue), iCommonsBatch):
            if time.time() - nStart > nSeconds:
                say("Images: time is up; %d pictures wait for the next build." % (len(lsFilesDue) - iAt)); break
            lsBatch = lsFilesDue[iAt:iAt + iCommonsBatch]
            try: dFound = askCommons(lsBatch)
            except Exception as oError:
                log("COMMONS failed for %d files starting %s: %s" % (len(lsBatch), lsBatch[0], oError))
                say("Images: Commons did not answer (%s); the rest wait for the next build." % str(oError)[:120])
                break
            sToday = datetime.date.today().isoformat()
            for sFile, dInfo in dFound.items(): dCommons[sFile] = dict(dInfo, asked=sToday)
            iAsked += len(lsBatch)
            log("COMMONS %d files, %d with a description" % (len(lsBatch), sum(1 for d in dFound.values() if d.get("description"))))
            if iAsked % 1000 < iCommonsBatch: say("  images: %d of %d pictures described" % (iAsked, len(lsFilesDue)))
            writeJson(sCommonsCache, dCommons)
            time.sleep(1.0)
    iCode = 0
    for sDb, lTables in dTargets.items():
        sName = os.path.basename(sDb)[:-3]
        try:
            oDb = sqlite3.connect(sDb)
            for sTable in lTables:
                if "image" not in [r[1] for r in oDb.execute("PRAGMA table_info(%s)" % quoted(sTable))]:
                    oDb.execute("ALTER TABLE %s ADD COLUMN image TEXTURL" % quoted(sTable))
                    log("COLUMN %s.%s: added image TEXTURL" % (sName, sTable))
                iFilled = 0
                for (iRow, sValue) in oDb.execute("SELECT rowid, wikidata FROM %s WHERE coalesce(image, '') = '' AND coalesce(wikidata, '') <> ''" % quoted(sTable)).fetchall():
                    oMatch = reQid.search(str(sValue))
                    sFile = dCache.get(oMatch.group(0), {}).get("file", "") if oMatch else ""
                    if sFile:
                        oDb.execute("UPDATE %s SET image = ? WHERE rowid = ?" % quoted(sTable), (imageUrl(sFile), iRow))
                        iFilled += 1
                lsColumns = [r[1] for r in oDb.execute("PRAGMA table_info(%s)" % quoted(sTable))]
                for sColumn, sType in (("image_summary", "TEXTLINE"), ("image_details", "TEXTINIX")):
                    if sColumn not in lsColumns:
                        oDb.execute("ALTER TABLE %s ADD COLUMN %s %s" % (quoted(sTable), sColumn, sType))
                        log("COLUMN %s.%s: added %s %s" % (sName, sTable, sColumn, sType))
                iWords = 0
                for (iRow, sImage) in oDb.execute("SELECT rowid, image FROM %s WHERE coalesce(image, '') <> '' AND coalesce(image_summary, '') = ''" % quoted(sTable)).fetchall():
                    sFile = commonsFile(sImage)
                    dInfo = dCommons.get(sFile, {}) if sFile else {}
                    sSummary = summaryOf(dInfo)
                    if not sSummary: continue
                    oDb.execute("UPDATE %s SET image_summary = ?, image_details = ? WHERE rowid = ?" % quoted(sTable), (sSummary, detailsOf(sFile, dInfo), iRow))
                    iWords += 1
                log("TABLE %s.%s: %d pictures given words this build" % (sName, sTable, iWords))
                iWith = oDb.execute("SELECT count(*) FROM %s WHERE coalesce(image, '') <> ''" % quoted(sTable)).fetchone()[0]
                iAll = oDb.execute("SELECT count(*) FROM %s" % quoted(sTable)).fetchone()[0]
                log("TABLE %s.%s: %d pictures added this build; %d of %d records have one" % (sName, sTable, iFilled, iWith, iAll))
                say("Images: %s %s, %d of %d with a picture." % (sName, sTable, iWith, iAll))
            oDb.commit()
            oDb.close()
        except Exception:
            log("ERROR %s: %s" % (sDb, traceback.format_exc()))
            say("Images: %s could not be changed; the log says why: %s" % (sName, sLogPath))
            iCode = 1
    say("Images: done. Log: %s" % sLogPath)
    return iCode


if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Exception:
        log("ERROR " + traceback.format_exc())
        print("addImages failed; the log says why: " + sLogPath)
        sys.exit(1)
