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
sEndpoint = "https://query.wikidata.org/sparql"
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
