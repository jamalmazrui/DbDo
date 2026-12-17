r"""templateExtras.py -- gives every template database a report, a script, a statistics example and a graphics example.

WHY (8 December 2026, Jamal: "similar to ... at least one view for each db, I want each to also have at least one
report, one script, one statistics example, and one graphics example ... In this way, each db is a single file package
that illustrates each important feature of DbDo"). Views come from templateViews.py. This script writes the other four
beside each template's database, where scripts\describeFields packs them into its files table, so the .db alone
carries them:

    report.inix                     a report for Run Report (Alt+Shift+R), when the template has none of its own
    <Name>.sql                      a saved question for Invoke Script (Alt+V), when the template has no script at all
    Statistics-<what>.js            Generate Statistics run with its choices made: frm.statistics(kind, columns)
    Graphics-<what>.js              Generate Graphics run the same way: frm.graphics(kind, columns)

HOW EACH IS CHOSEN. dChoices below names the table and column for the databases whose best example is known. Any other
database -- a personal one built only on Jamal's computer, or one added later -- gets its examples from its own data:
its largest table; for counting, a short text column whose values repeat (a category, a status, a genre: 2 to 60
different values, filled in most records, not a list); for measuring, a number column with many values (a year, a
length, a count). Statistics measure the number column when there is one (Summary), else count the category
(Frequency); Graphics draw the category (Bar chart), else how the number spreads (Histogram). So each database shows a
different side of each feature where its data allows.

NEVER OVER A PERSON'S FILE. A file this script wrote starts with a line naming it, and only such a file is rewritten when
the choice changes; a report.inix or script made by hand is left as it is, and a template that has its own is not
given another. Delete that first line from a file to keep your own changes to it.

    scripts\templateExtras [template ...] [--dry]

Logs to logs\DbDo-templateExtras-<stamp>.log. Exit code 0, or 1 when a database could not be read.
"""

import datetime, glob, os, platform, re, sqlite3, sys, traceback

sVersion = "1.0.0 (8 December 2026)"
sHere = os.path.dirname(os.path.abspath(__file__))
sProject = os.path.dirname(sHere)
sMarker = "Written by scripts\\templateExtras.py"
sLogPath = ""

# The examples whose table and columns are known to make the most of each database. "category" is counted and drawn,
# "number" is measured. A key left out is chosen from the data.
dChoices = {
    "ACBResolutions": {"table": "resolutions", "category": "action", "number": "words"},
    "AccessICT": {"table": "pubs", "number": "words"},
    "OpenGov": {"table": "pubs", "category": "kind", "number": "words"},
    "AliMazrui": {"table": "pubs", "category": "kind", "number": "words"},
    "AppHelpGuides": {"table": "articles", "category": "category", "number": "words"},
    "ArtAwards": {"table": "artists", "category": "country"},
    "AudioVault": {"table": "titles", "category": "kind", "number": "minutes"},
    "Beatles": {"table": "events", "category": "category"},
    "BlindCreations": {"table": "apps", "category": "platform"},
    "BlindVibeCoding": {"table": "prompts", "category": "task", "number": "words"},
    "BlindSkills": {"table": "lessons", "category": "skill", "number": "minutes"},
    "BestBooks2026": {"table": "books", "category": "genre", "number": "year"},
    "BookAwards": {"table": "books", "category": "genre", "number": "year"},
    "BookTrail": {"table": "books", "category": "status"},
    "ContactTrail": {"table": "contacts", "category": "state"},
    "AmericanPlaces": {"table": "places", "category": "kind", "number": "population"},
    "DescribedFilms": {"table": "films", "category": "rating"},
    "DescribedTours": {"table": "tours", "category": "category", "number": "minutes"},
    "DisabilityEmployment": {"table": "pubs", "number": "words"},
    "FilmAwards": {"table": "films", "category": "country", "number": "year"},
    "JobTrail": {"table": "jobs", "category": "status"},
    "JournalismAwards": {"table": "journalists", "category": "country", "number": "born"},
    "LifeSkills": {"table": "resources", "category": "format", "number": "seconds"},
    "MichaelJackson": {"table": "events", "category": "category"},
    "RollingStones": {"table": "albums", "category": "kind", "number": "track_count"},
    "Eagles": {"table": "albums", "category": "kind", "number": "track_count"},
    "Doors": {"table": "albums", "category": "kind", "number": "track_count"},
    "Tupac": {"table": "albums", "category": "kind", "number": "track_count"},
    "VanMorrison": {"table": "albums", "category": "kind", "number": "track_count"},
    "Queen": {"table": "events", "category": "category"},
    "LedZeppelin": {"table": "events", "category": "category"},
    "MusicAwards": {"table": "recordings", "category": "genre", "number": "year"},
    "MusicTrail": {"table": "albums", "category": "genre", "number": "year"},
    "NFBResolutions": {"table": "resolutions", "category": "action", "number": "words"},
    "OpenKnowledge": {"table": "collections", "category": "terms"},
    "PodcastDirectories": {"table": "episodes", "number": "minutes"},
    "RadioTrail": {"table": "stations", "category": "codec", "number": "votes"},
    "RecipeTrail": {"table": "recipes", "category": "cuisine", "number": "cook_minutes"},
    "ScienceAwards": {"table": "scientists", "category": "field", "number": "born"},
    "SpeechImpact": {"table": "speeches", "category": "impact_type"},
    "SportsAwards": {"table": "athletes", "category": "sport", "number": "born"},
    "TechTraining": {"table": "presentations", "category": "category", "number": "minutes"},
    "WCAG": {"table": "criteria", "category": "level", "number": "words"},
    "chinook": {"table": "tracks", "number": "milliseconds"},
    "northwind": {"table": "products", "number": "unit_price"},
}

lsSystemTables = ["defs", "maps", "files", "views"]
lsNotCategories = ["added", "edited", "id", "look", "marked", "name", "notes", "prime", "summary", "tags", "title", "url"]
lsLabelColumns = ["name", "title", "term", "number", "code", "rule", "first_name", "last_name", "company", "employer"]


def log(sText):
    if not sLogPath: return True
    with open(sLogPath, "a", encoding="utf-8-sig") as f: f.write(datetime.datetime.now().strftime("%H:%M:%S") + " " + sText + "\n")
    return True


def say(sText):
    print(sText, flush=True)
    return log("SAY " + sText)


def quoted(sName):
    return '"' + sName.replace('"', '""') + '"'


def userTables(oDb):
    """The person's tables, largest first: no DbDo table, no full-text index or its shadow tables, no view."""
    lRows = oDb.execute("SELECT name, coalesce(sql, '') FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'").fetchall()
    lsVirtual = [s for s, sSql in lRows if sSql.lstrip().upper().startswith("CREATE VIRTUAL")]
    lsOut = [s for s, sSql in lRows if s.lower() not in lsSystemTables and s not in lsVirtual and not any(s.startswith(v + "_") for v in lsVirtual)]
    return sorted(lsOut, key=lambda s: -oDb.execute("SELECT count(*) FROM " + quoted(s)).fetchone()[0])


def columns(oDb, sTable):
    """(name, declared type) of a table's stored columns."""
    return [(r[1], (r[2] or "").upper()) for r in oDb.execute("PRAGMA table_xinfo(" + quoted(sTable) + ")") if r[6] == 0]


def categoryScore(oDb, sTable, sColumn, sType, iRows):
    """How well a column serves as a category to count, 0 when it does not."""
    if iRows == 0 or sColumn.lower() in lsNotCategories or sColumn.lower().endswith("_id"): return 0
    if not any(s in sType for s in ("LINE", "TEXT", "CHAR")) or any(s in sType for s in ("MEMO", "MARKDOWN", "URL", "EMAIL", "PHONE", "PATH", "DATE", "TIME")): return 0
    iFilled, iDistinct, iLists = oDb.execute("SELECT count(" + quoted(sColumn) + "), count(DISTINCT " + quoted(sColumn) + "), sum(" + quoted(sColumn) + " LIKE '%, %') FROM " + quoted(sTable)).fetchone()
    if iDistinct < 2 or iDistinct > 60 or iFilled < iRows * 0.3 or (iLists or 0) > iFilled * 0.3: return 0
    return iFilled / iRows * (2.0 if 3 <= iDistinct <= 25 else 1.0)


def numberScore(oDb, sTable, sColumn, sType, iRows):
    """How well a column serves as a number to measure, 0 when it does not."""
    if iRows == 0 or sColumn.lower() in ("id", "marked", "position", "seq", "ordinal") or sColumn.lower().endswith("_id"): return 0
    if not any(s in sType for s in ("INT", "REAL", "NUM", "FLOA", "DOUB", "DEC")): return 0
    iFilled, iDistinct = oDb.execute("SELECT count(" + quoted(sColumn) + "), count(DISTINCT " + quoted(sColumn) + ") FROM " + quoted(sTable)).fetchone()
    if iDistinct < 5 or iFilled < iRows * 0.3: return 0
    return iFilled / iRows


def choose(oDb, sRoot):
    """The table, category and number column of a database's examples, from dChoices or its data. Any may be ""."""
    dGiven = dChoices.get(sRoot, {})
    lsTables = userTables(oDb)
    if not lsTables: return {"table": "", "category": "", "number": "", "label": ""}
    sTable = dGiven.get("table") if dGiven.get("table") in lsTables else lsTables[0]
    iRows = oDb.execute("SELECT count(*) FROM " + quoted(sTable)).fetchone()[0]
    lCols = columns(oDb, sTable)
    lsNames = [c for c, t in lCols]
    sCategory = dGiven.get("category", "")
    if sCategory not in lsNames:
        lScored = sorted(((categoryScore(oDb, sTable, c, t, iRows), c) for c, t in lCols), reverse=True)
        sCategory = lScored[0][1] if lScored and lScored[0][0] > 0 else ""
    sNumber = dGiven.get("number", "")
    if sNumber not in lsNames:
        lScored = sorted(((numberScore(oDb, sTable, c, t, iRows), c) for c, t in lCols), reverse=True)
        sNumber = lScored[0][1] if lScored and lScored[0][0] > 0 else ""
    # A person's table is named by surname, not by an honorific in its title column.
    sLabel = "last_name" if "last_name" in lsNames else next((c for c in lsLabelColumns if c in lsNames), next((c for c, t in lCols if "LINE" in t and c.lower() not in lsNotCategories), lsNames[0] if lsNames else ""))
    return {"table": sTable, "category": sCategory, "number": sNumber, "label": sLabel}


def titleWords(sName):
    """A column or table name as words for a file name: cook_minutes becomes Cook-Minutes."""
    return "-".join(s.capitalize() for s in re.split(r"[_\s]+", sName) if s)


def jsText(sFile, sSentence, sTable, sCall, sKind, sColumn, sRoot):
    return ("// %s -- %s\r\n//\r\n"
            "// Run it with Invoke Script, Alt+V, with %s open. It opens the %s table and runs %s with its choices made:\r\n"
            "// %s of %s, from every record. Change the kind or the column below to try another; the kinds are the ones the\r\n"
            "// dialog offers.\r\n// %s; delete this line to keep your own changes.\r\n\r\n"
            "var sResult = \"This script needs DbDo's window.\";\r\n"
            "if (frm != null) {\r\n"
            "  if (frm.showTable(\"%s\")) sResult = frm.%s(\"%s\", \"%s\");\r\n"
            "  else sResult = \"The %s table is not in this database.\";\r\n"
            "}\r\n"
            "sResult;\r\n") % (sFile, sSentence, sRoot, sTable, "Generate Statistics" if sCall == "statistics" else "Generate Graphics",
                               sKind, sColumn, sMarker, sTable, sCall, sKind, sColumn, sTable)


def reportText(oDb, sRoot, dChoice):
    """A report for a template with none: the first of its count views as a document, else its main table grouped."""
    # THE VIEWS TEMPLATEVIEWS DEFINES, run here: this script runs before the template check makes them, so a view is
    # chosen only when its SELECT runs now and finds two rows or more, as the check needs to keep it.
    sys.path.insert(0, sHere)
    import templateViews
    lCandidates = []
    for sName, sDescription, sSelect in templateViews.viewsFor(sRoot):
        try:
            oCursor = oDb.execute(sSelect)
            iCount = len(oCursor.fetchall())
            if iCount >= 2: lCandidates.append((iCount, sName, sDescription, [d[0] for d in oCursor.description]))
        except sqlite3.Error:
            continue
    sHead = "; Report definitions for %s. Run them with Run Report (Alt+Shift+R); DbDo opens the report's table itself.\r\n; %s; delete this line to keep your own changes.\r\n\r\nFileTask = report\r\n\r\n" % (sRoot, sMarker)
    if lCandidates:
        # The smallest view reads best as a document: a dashboard, not a listing.
        iCount, sView, sDescription, lsCols = sorted(lCandidates)[0]
        dDescrip = (sDescription,)
        sShown = sView[len("view_"):].replace("_", " ")
        sDetail = "\r\n".join("- %s: $%s" % (c.replace("_", " "), c) for c in lsCols[1:])
        return sHead + ("; A view as a document: %s.\r\n[%s]\r\n@table = %s\r\nheader = \"\"\"\r\n# %s, %s\r\n\r\n%s\r\n\r\nPrepared {{ new Date().toISOString().substring(0,10) }}.\r\n\"\"\"\r\n"
                        "detail = \"\"\"\r\n## $%s\r\n\r\n%s\r\n\"\"\"\r\n"
                        "footer = \"\"\"\r\n**$count {{ $count == 1 ? \"row\" : \"rows\" }}.**\r\n\"\"\"\r\n") % (
            sShown, sView[len("view_"):], sView, sRoot, sShown, (dDescrip[0] if dDescrip and dDescrip[0] else ""), lsCols[0], sDetail)
    sTable, sGroup, sLabel = dChoice["table"], dChoice["category"], dChoice["label"]
    if not sTable: return ""
    return sHead + ("; Every %s record%s.\r\n[%s_list]\r\n@table = %s\r\n%s@sort = %s\r\nheader = \"\"\"\r\n# %s: %s\r\n\"\"\"\r\n%s"
                    "detail = \"\"\"\r\n- $%s\r\n\"\"\"\r\nfooter = \"\"\"\r\n**$count {{ $count == 1 ? \"record\" : \"records\" }}.**\r\n\"\"\"\r\n") % (
        sTable, (", grouped by " + sGroup) if sGroup else "", sTable, sTable, ("@group = %s\r\n" % sGroup) if sGroup else "",
        ", ".join(s for s in (sGroup, sLabel) if s), sRoot, sTable, ("group_header = \"\"\"\r\n## $%s\r\n\"\"\"\r\n" % sGroup) if sGroup else "", sLabel)


def sqlText(sFile, dChoice, sRoot):
    sTable, sGroup, sNumber = dChoice["table"], dChoice["category"], dChoice["number"]
    if sGroup:
        return ("-- %s -- how many %s records hold each %s, most first. Run it with Invoke Script, Alt+V.\r\n-- %s; delete this line to keep your own changes.\r\n\r\n"
                "SELECT %s, count(*) AS records FROM %s GROUP BY %s ORDER BY records DESC;\r\n") % (sFile, sTable, sGroup, sMarker, quoted(sGroup), quoted(sTable), quoted(sGroup))
    if sNumber:
        return ("-- %s -- the ten %s records with the highest %s. Run it with Invoke Script, Alt+V.\r\n-- %s; delete this line to keep your own changes.\r\n\r\n"
                "SELECT * FROM %s ORDER BY %s DESC LIMIT 10;\r\n") % (sFile, sTable, sNumber, sMarker, quoted(sTable), quoted(sNumber))
    return ("-- %s -- how many records each table holds. Run it with Invoke Script, Alt+V.\r\n-- %s; delete this line to keep your own changes.\r\n\r\n"
            "SELECT count(*) AS records FROM %s;\r\n") % (sFile, sMarker, quoted(sTable))


def writeExampleReports(sFolder, sReport, lsOld, bDry, sRoot):
    """THE EXAMPLE AS REPORT FILES, WRITTEN ONLY WHEN THEY CHANGE (11 December 2026). The example is made as a report.inix
    and turned into Report-<Name>.md files here, with convertReports, in a scratch folder; the template's files are
    touched only when the turned files differ from the example files already there. The first build after the report
    language wrote a report.inix every time, which describeFields then turned again: 13 removed and rewritten per build."""
    import shutil, tempfile
    sys.path.insert(0, sHere)
    import convertReports
    sScratch = tempfile.mkdtemp(prefix="DbDo-templateExtras-")
    try:
        with open(os.path.join(sScratch, "report.inix"), "wb") as f: f.write(b"\xef\xbb\xbf" + sReport.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
        convertReports.convertFolder(sScratch)
        dNew = {n: open(os.path.join(sScratch, n), encoding="utf-8-sig").read() for n in os.listdir(sScratch) if n.lower().startswith("report-")}
        dOld = {os.path.basename(p): open(p, encoding="utf-8-sig", errors="replace").read() for p in lsOld if os.path.basename(p).lower() != "report.inix"}
        if dNew == dOld and not any(os.path.basename(p).lower() == "report.inix" for p in lsOld): return 0
        if bDry:
            log("%s: would write the example reports %s" % (sRoot, ", ".join(sorted(dNew))))
            return len(dNew)
        for sPath in lsOld:
            if os.path.basename(sPath) not in dNew: os.remove(sPath); log("%s: removed the earlier example %s" % (sRoot, os.path.basename(sPath)))
        for sName in sorted(dNew):
            if dOld.get(sName) != dNew[sName]:
                shutil.copyfile(os.path.join(sScratch, sName), os.path.join(sFolder, sName))
                log("%s: wrote the example report %s" % (sRoot, sName))
        return len(dNew)
    finally:
        shutil.rmtree(sScratch, ignore_errors=True)


def writeFile(sFolder, sName, sText, bDry, sRoot):
    """Writes a file this script owns: a new one, or one that still carries the marker and differs. Says what it did."""
    sPath = os.path.join(sFolder, sName)
    if os.path.isfile(sPath):
        sOld = open(sPath, encoding="utf-8-sig", errors="replace").read().replace("\r\n", "\n")
        if sMarker not in sOld:
            log("%s: %s is a file of its own, left as it is" % (sRoot, sName))
            return False
        if sOld == sText.replace("\r\n", "\n"): return False
    if bDry:
        log("%s: would write %s" % (sRoot, sName))
        return True
    with open(sPath, "wb") as f: f.write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    log("%s: wrote %s" % (sRoot, sName))
    return True


def retireOld(sFolder, sPrefix, sKeep, bDry, sRoot):
    """A Statistics- or Graphics- file this script wrote for an earlier choice goes when the choice changes."""
    for sPath in glob.glob(os.path.join(sFolder, sPrefix + "*.js")):
        if os.path.basename(sPath).lower() == sKeep.lower(): continue
        if sMarker in open(sPath, encoding="utf-8-sig", errors="replace").read() and not bDry:
            os.remove(sPath)
            log("%s: removed %s, an earlier example" % (sRoot, os.path.basename(sPath)))


def extras(sFolder, bDry):
    """The four kinds of example for one template folder. Returns the number of files written."""
    sRoot = os.path.basename(sFolder)
    sDb = os.path.join(sFolder, sRoot + ".db")
    if not os.path.isfile(sDb): return 0
    oDb = sqlite3.connect("file:" + sDb.replace("\\", "/") + "?mode=ro", uri=True)
    try:
        dChoice = choose(oDb, sRoot)
        log("%s: table %s, category %s, number %s, label %s" % (sRoot, dChoice["table"] or "(none)", dChoice["category"] or "(none)", dChoice["number"] or "(none)", dChoice["label"] or "(none)"))
        if not dChoice["table"]: return 0
        iWritten = 0
        sTable = dChoice["table"]
        # Statistics: measure the number when there is one, else count the category, else profile the table.
        if dChoice["number"]: sKind, sColumn, sWhat = "Summary", dChoice["number"], "the range, middle and spread of " + dChoice["number"] + " in " + sTable
        elif dChoice["category"]: sKind, sColumn, sWhat = "Frequency", dChoice["category"], "how many " + sTable + " records hold each " + dChoice["category"]
        else: sKind, sColumn, sWhat = "Profile", "", "the shape of every shown column of " + sTable
        sFile = "Statistics-%s-%s.js" % (titleWords(sColumn or sTable), sKind)
        retireOld(sFolder, "Statistics-", sFile, bDry, sRoot)
        iWritten += writeFile(sFolder, sFile, jsText(sFile, "a statistics example: " + sWhat + ".", sTable, "statistics", sKind, sColumn, sRoot), bDry, sRoot)
        # Graphics: draw the category when there is one, else how the number spreads.
        if dChoice["category"]: sKind, sColumn, sWhat = "Bar chart", dChoice["category"], "a bar for each " + dChoice["category"] + " of " + sTable + ", as tall as its count"
        elif dChoice["number"]: sKind, sColumn, sWhat = "Histogram", dChoice["number"], "how " + dChoice["number"] + " spreads across " + sTable
        else: sKind = ""
        if sKind:
            sFile = "Graphics-%s-%s.js" % (titleWords(sColumn), sKind.replace(" ", "-").title())
            retireOld(sFolder, "Graphics-", sFile, bDry, sRoot)
            iWritten += writeFile(sFolder, sFile, jsText(sFile, "a graphics example: " + sWhat + ".", sTable, "graphics", sKind, sColumn, sRoot), bDry, sRoot)
        else:
            log("%s: no column suits a chart, so no graphics example" % sRoot)
        # A report and a script, only for a template that has none of its own.
        # REPORT FILES COUNT AS REPORTS (11 December 2026): a report is now a Report-<Name>.md file, turned from a
        # report.inix by describeFields when it packs the template, so a template's own reports are those files, or a
        # report.inix, without this script's marker. The example is still written as a report.inix, and turned like
        # any other; the example files it made before are removed first, so a renamed example leaves none behind.
        lsReports = glob.glob(os.path.join(sFolder, "Report-*.md")) + [os.path.join(sFolder, "report.inix")]
        lsOwnReports = [s for s in lsReports if os.path.isfile(s) and sMarker not in open(s, encoding="utf-8-sig", errors="replace").read()]
        if not lsOwnReports:
            sReport = reportText(oDb, sRoot, dChoice)
            if sReport: iWritten += writeExampleReports(sFolder, sReport, [s for s in lsReports if os.path.isfile(s)], bDry, sRoot)
        lsScripts = [s for s in glob.glob(os.path.join(sFolder, "*")) if s.lower().endswith((".sql", ".dbdo")) or (s.lower().endswith(".js") and not os.path.basename(s).startswith(("Statistics-", "Graphics-")))]
        lsOwn = [s for s in lsScripts if sMarker not in open(s, encoding="utf-8-sig", errors="replace").read()]
        if not lsOwn:
            sFile = "%s-%s.sql" % (titleWords(sTable), titleWords(dChoice["category"]) + "-Counts" if dChoice["category"] else ("Top-" + titleWords(dChoice["number"]) if dChoice["number"] else "Count"))
            iWritten += writeFile(sFolder, sFile, sqlText(sFile, dChoice, sRoot), bDry, sRoot)
        return iWritten
    finally:
        oDb.close()


def main():
    global sLogPath
    os.makedirs(os.path.join(sProject, "logs"), exist_ok=True)
    sLogPath = os.path.join(sProject, "logs", "DbDo-templateExtras-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".log")
    log("templateExtras.py started; " + sVersion + "; script " + os.path.abspath(__file__))
    log("Python " + sys.version.split()[0] + "; SQLite " + sqlite3.sqlite_version + "; " + platform.platform() + "; cwd " + os.getcwd() + "; command line " + " ".join(sys.argv))
    lsArgs = sys.argv[1:]
    bDry = "--dry" in lsArgs
    lsNames = [s.lower() for s in lsArgs if not s.startswith("--")]
    lsFolders = sorted((s for s in glob.glob(os.path.join(sProject, "templates", "*")) if os.path.isdir(s)), key=lambda s: os.path.basename(s).lower())
    if lsNames: lsFolders = [s for s in lsFolders if os.path.basename(s).lower() in lsNames]
    log("Settings: dry=%s; templates %s" % (bDry, ", ".join(os.path.basename(s) for s in lsFolders)))
    iWritten, iFailed = 0, 0
    for sFolder in lsFolders:
        try:
            iWritten += extras(sFolder, bDry)
        except Exception as oError:
            iFailed += 1
            log("FAIL %s: %s\n%s" % (os.path.basename(sFolder), oError, traceback.format_exc()))
    say("Template examples: %d %s written%s. Log: %s" % (iWritten, "file" if iWritten == 1 else "files", (", %d %s could not be read" % (iFailed, "template" if iFailed == 1 else "templates")) if iFailed else "", sLogPath))
    return 1 if iFailed else 0


if __name__ == "__main__":
    sys.exit(main())
