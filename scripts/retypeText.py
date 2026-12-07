r"""retypeText.py -- keeps Markdown for long or structured text in DbDo's template databases, and plain multiline text
(TEXTMEMO) for the rest.

WHY (1 December 2026). Browse HTML (Control+Shift+H) and Hear Text (Alt+Shift+H) work on a record's TEXTMARKDOWN
fields: with one field that has text they act at once, and with several they ask which. Jamal's guideline: avoid that
question where possible, so a short, unstructured multiline field -- a summary of a sentence or two -- is TEXTMEMO, and
Markdown is kept for text that is long or has structure (headings, lists, links). notes stays TEXTMARKDOWN by his
deliberate choice: it is usually empty, and an empty field is skipped, so it costs no question.

HOW. A declared type here only names a format: TEXTMEMO and TEXTMARKDOWN both have SQLite's TEXT affinity, so changing
one to the other changes no stored value. The change is made in the table's CREATE TABLE text through
PRAGMA writable_schema, which keeps every row, index, trigger and generated column as it is, and the database is then
checked with PRAGMA integrity_check. A template is changed only when it still declares a listed field TEXTMARKDOWN, so
the step does nothing on a later run, and it runs after every template maker, so a database a maker rebuilt is put
right again before it is installed.

THE GUIDELINE AS A CHECK. After the changes, every TEXTMARKDOWN field other than notes whose filled values are short
(an average under 500 characters) and seldom structured (under a tenth with a heading, a list or a link) is logged as a
WARN, so a new template that slips is noticed. A warning never fails the build: the guideline is weighed, not absolute.

MORE THAN TEXT (1 December 2026, Jamal: "if there are columns intended to be integer only, can they have a integer
column subtype ... Can the marked field be textlogical or numberbinary or something?"). The same step now gives other
fields the kit's more specific types, listed in lRules:
- marked, in every table, INTEGER to INTEGERBOOL: a yes or no, stored as 1 or 0. Both have INTEGER affinity, and the
  SQLite ODBC driver reports both to ADO as an integer, so nothing stored or read changes.
- Fields that hold a date alone, TEXTLINE to TEXTDATE: both TEXT, so nothing stored changes.
- The standard url field and every other field holding one web address (homepage, stream_url, transcript_url and the
  like), TEXTLINE to TEXTURL (4 December 2026): both TEXT, so nothing stored changes.
- RadioTrail's votes and clicks, TEXTLINE to INTEGER. They were stored as text, so sorting by clicks put 792 after
  1516. Here the affinity does change, so after the declaration each text value that is a whole number is made one,
  and an empty one empty (NULL). Both are fields the edited trigger leaves alone, so no record's edited time moves;
  were a field watched, its records' edited times are put back.
Ids are never retyped: only the exact name INTEGER makes INTEGER PRIMARY KEY the rowid. data\\defs.db, the shared
lists, is retyped with the templates.

DATES, TIMES AND THE TYPE A PATTERN IMITATED (7 December 2026, Jamal: "Make changes to all databases, personal and
public, shipped and optional"). TEXTTIME now means a time of day, as it does in SQL, HTML, .NET and Django, and the new
TEXTDATETIME is a date and time. So:
- added and edited, in every table, TEXTTIME to TEXTDATETIME; and any other TEXTTIME field holding a date, the same.
  A TEXTTIME field whose every value is a time alone stays TEXTTIME. All are TEXT, so nothing stored changes.
- A field whose defs pattern only imitated a type gets the type, and the pattern goes, since the type now says it:
  a web address to TEXTURL, a phone number to TEXTPHONE, an email address to TEXTEMAIL, and a date to TEXTDATE, or to
  TEXTDATETIME when a stored value has a time. A year pattern makes the field TEXTDATE and stays, since it narrows the
  type to a year. Only TEXT, TEXTLINE and an empty type are changed this way, so the affinity never changes; a text
  field whose pattern asks for a number is left as it is, since making it a number would change what is stored.
EVERY DATABASE, NOT ONLY THE TEMPLATES. Besides templates (every shipped, optional and personal database kept there)
and data\\defs.db: the working copies in %LOCALAPPDATA%\\DbDo\\data, and every
.db named in DbDo's settings, such as the recent files. A working copy DbDo seeded and you have not changed keeps that
standing: its .seed fingerprint is written afresh, so a newer template still replaces it. A database outside templates
that cannot be changed, say because it is open, is a warning, not a failure: DbDo reads an old TEXTTIME added or edited
as a date and time anyway.

USAGE
    retypeText             every template database under templates, and data\\defs.db
    retypeText --dry       say what would change, change nothing

Writes logs\DbDo-retypeText-<stamp>.log. Exit code 0, or 1 when a database could not be changed.
"""

import datetime, glob, os, platform, re, sqlite3, sys

# Fields that are short and unstructured, by template, table and field; "*" is every template. defs.descrip is the
# sentence Shift+F1 says for a field. Their text stays; only the declared type
# changes. Chosen from the 1 December 2026 audit of every TEXTMARKDOWN field's length and structure.
dPlain = {
    "*": {"defs": ["descrip"]},
    "BlindCreations": {"apps": ["summary"], "books": ["summary"], "creators": ["summary"], "presentations": ["summary"]},
    "BlindSkills": {"lessons": ["summary"]},
    "ContactTrail": {"groups": ["summary"]},
    "JobTrail": {"actions": ["details"], "stories": ["challenge", "action", "result", "takeaway"]},
    "MusicTrail": {"albums": ["summary", "awards"], "performers": ["summary"]},
    # history too (2 December 2026): profile, made from every field and history among them, is RadioTrail's one Markdown
    # page, so the question mark and Control+Shift+H open it without asking which field.
    "RadioTrail": {"stations": ["description", "history"]},
    "RecipeTrail": {"recipes": ["summary"]},
    "TalkingBookTopics": {"books": ["annotation"]},
    "TechTraining": {"presentations": ["summary"]},
    "WCAG": {"guidelines": ["text"]},
}
# Fields kept as Markdown though the template's own text is short: what a person adds there is long. A job posting is
# pages of headings and lists; JobTrail's samples are a line each.
dKeep = {"JobTrail": {"jobs": ["posting"]}}
# (template or *, table or *, field, from type, to type), each applied only where the field is still declared the
# from type, so a later run changes nothing.
lRules = [
    ("*", "*", "marked", "INTEGER", "INTEGERBOOL"),
    ("BookTrail", "books", "date_added", "TEXTLINE", "TEXTDATE"),
    ("BookTrail", "books", "date_read", "TEXTLINE", "TEXTDATE"),
    ("BookTrail", "books", "first_published", "TEXTLINE", "TEXTDATE"),
    ("ContactTrail", "contacts", "date_of_birth", "TEXTLINE", "TEXTDATE"),
    ("JobTrail", "actions", "action_date", "TEXTLINE", "TEXTDATE"),
    ("JobTrail", "contacts", "date_of_birth", "TEXTLINE", "TEXTDATE"),
    ("JobTrail", "jobs", "applied_date", "TEXTLINE", "TEXTDATE"),
    ("JobTrail", "jobs", "closing_date", "TEXTLINE", "TEXTDATE"),
    ("RadioTrail", "stations", "last_seen", "TEXTLINE", "TEXTDATE"),
    ("RadioTrail", "stations", "votes", "TEXTLINE", "INTEGER"),
    ("RadioTrail", "stations", "clicks", "TEXTLINE", "INTEGER"),
    # WEB ADDRESSES ARE TEXTURL (4 December 2026, Jamal: "If other urls use texturl, the url field of a standard DbDo table
    # should do the same"). The standard url field, in every table, and the other fields that hold one web address.
    # TEXTLINE, TEXT and TEXTURL all have TEXT affinity, so no stored value changes.
    # TEXTDATETIME (7 December 2026): added and edited are a date and time; TEXTTIME is now a time of day.
    ("*", "*", "added", "TEXTTIME", "TEXTDATETIME"),
    ("*", "*", "edited", "TEXTTIME", "TEXTDATETIME"),
    ("*", "*", "url", "TEXTLINE", "TEXTURL"),
    ("*", "*", "url", "TEXT", "TEXTURL"),
    ("*", "*", "homepage", "TEXTLINE", "TEXTURL"),
    ("*", "*", "playlist_url", "TEXTLINE", "TEXTURL"),
    ("*", "*", "source_url", "TEXTLINE", "TEXTURL"),
    ("*", "*", "stream_url", "TEXTLINE", "TEXTURL"),
    ("*", "*", "transcript_url", "TEXTLINE", "TEXTURL"),
]
iShortAverage = 500
nStructuredShare = 0.1

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sProject = os.path.dirname(sScriptDir)
sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
sLogPath = os.path.join(sProject, "logs", "DbDo-retypeText-" + sStamp + ".log")
reStructure = re.compile(r"(^|\n)\s*(#{1,6}\s|[-*+]\s|\d+[.)]\s)|\]\(", re.S)


def logLine(sText):
    os.makedirs(os.path.dirname(sLogPath), exist_ok=True)
    with open(sLogPath, "a", encoding="utf-8") as fLog: fLog.write(datetime.datetime.now().strftime("%H:%M:%S") + "  " + sText + "\n")
    return True


def sayLine(sText):
    print(sText, flush=True)
    return logLine("SAY " + sText)


def retypedSql(sSql, sField, sFrom="TEXTMARKDOWN", sTo="TEXTMEMO"):
    """The CREATE TABLE text with sField declared sTo instead of sFrom, or None when it is not declared sFrom. The
    type must end where the name does, so INTEGER never matches INTEGERBOOL, and a key's INTEGER PRIMARY KEY is
    never reached, since only the named field is looked at."""
    oPattern = re.compile(r'((?:^|[(,])\s*"?' + re.escape(sField) + r'"?\s+)' + re.escape(sFrom) + r'(?![A-Za-z0-9_])', re.I)
    sNew, iCount = oPattern.subn(lambda m: m.group(1) + sTo, sSql, count=1)
    return sNew if iCount == 1 else None


def affinityOf(sDeclared):
    """SQLite's affinity for a declared type, by its rules in their order."""
    s = (sDeclared or "").upper()
    if "INT" in s: return "INTEGER"
    if "CHAR" in s or "CLOB" in s or "TEXT" in s: return "TEXT"
    if "BLOB" in s or not s.strip(): return "BLOB"
    if "REAL" in s or "FLOA" in s or "DOUB" in s: return "REAL"
    return "NUMERIC"


def rulesFor(sTemplate, oConn):
    """{table: [(field, from, to)]} for one database, from lRules."""
    lsTables = [r[0] for r in oConn.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite%' AND coalesce(sql, '') NOT LIKE 'CREATE VIRTUAL%'")]
    dRules = {}
    for sRuleTemplate, sRuleTable, sField, sFrom, sTo in lRules:
        if sRuleTemplate not in ("*", sTemplate): continue
        for sTable in lsTables:
            if sRuleTable in ("*", sTable): dRules.setdefault(sTable, []).append((sField, sFrom, sTo))
    return dRules


def retypeByRules(sDb, sTemplate, bDry, dExtra=None):
    """Applies lRules, and dExtra ({table: [(field, from, to)]}), to one database: the declarations through
    writable_schema, then, where the affinity changed, the stored values. Returns the number of fields retyped."""
    oConn = sqlite3.connect(sDb)
    lDone, lTables = [], []
    try:
        dRules = rulesFor(sTemplate, oConn)
        for sTable, lRule in (dExtra or {}).items(): dRules.setdefault(sTable, []).extend(lRule)
        for sTable, lRule in sorted(dRules.items()):
            sOld = oConn.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?", (sTable,)).fetchone()[0]
            sSql = sOld
            for sField, sFrom, sTo in lRule:
                sNew = retypedSql(sSql, sField, sFrom, sTo)
                if sNew is None: continue
                sSql = sNew
                lDone.append((sTable, sField, sFrom, sTo))
            if sSql != sOld: lTables.append((sTable, sSql))
        for sTable, sField, sFrom, sTo in lDone: logLine("  %s.%s: %s to %s%s" % (sTable, sField, sFrom, sTo, " (dry run)" if bDry else ""))
        if bDry or not lTables: return len(lDone)
        iVersion = oConn.execute("PRAGMA schema_version").fetchone()[0]
        oConn.execute("PRAGMA writable_schema = ON")
        for sTable, sSql in lTables: oConn.execute("UPDATE sqlite_master SET sql = ? WHERE type = 'table' AND name = ?", (sSql, sTable))
        oConn.execute("PRAGMA schema_version = %d" % (iVersion + 1))
        oConn.execute("PRAGMA writable_schema = OFF")
        oConn.commit()
    finally:
        oConn.close()
    # The stored values, on a fresh connection that reads the new declarations.
    oConn = sqlite3.connect(sDb)
    try:
        # Counted for every field before any change: rewriting a row applies each column's new affinity to the whole
        # row, so converting votes also turns that row's clicks into a number.
        dCounts = {}
        for sTable, sField, sFrom, sTo in lDone:
            if affinityOf(sFrom) == affinityOf(sTo) or affinityOf(sTo) != "INTEGER": continue
            dCounts[(sTable, sField)] = oConn.execute('SELECT count(*) FROM "%s" WHERE typeof("%s") = \'text\' AND trim("%s") GLOB \'[0-9]*\' AND trim("%s") NOT GLOB \'*[^0-9]*\''
                                                      % (sTable, sField, sField, sField)).fetchone()[0]
        for sTable, sField, sFrom, sTo in lDone:
            if affinityOf(sFrom) == affinityOf(sTo): continue
            sTrigger = " ".join(r[0] or "" for r in oConn.execute("SELECT sql FROM sqlite_master WHERE type = 'trigger' AND tbl_name = ? AND name LIKE '%edited%'", (sTable,)))
            bWatched = re.search(r'\b"?' + re.escape(sField) + r'"?\b', sTrigger.split(" ON ")[0] if " ON " in sTrigger else "") is not None
            sKey = next((r[1] for r in oConn.execute('PRAGMA table_info("%s")' % sTable) if r[5]), "rowid")
            if bWatched: oConn.execute('CREATE TEMP TABLE keptEdited AS SELECT "%s" AS k, edited AS e FROM "%s"' % (sKey, sTable))
            if affinityOf(sTo) == "INTEGER":
                sEmpty = 'typeof("%s") = \'text\' AND trim("%s") = \'\'' % (sField, sField)
                sWhole = 'typeof("%s") = \'text\' AND trim("%s") GLOB \'[0-9]*\' AND trim("%s") NOT GLOB \'*[^0-9]*\'' % (sField, sField, sField)
                iEmpty = oConn.execute('SELECT count(*) FROM "%s" WHERE %s' % (sTable, sEmpty)).fetchone()[0]
                oConn.execute('UPDATE "%s" SET "%s" = NULL WHERE %s' % (sTable, sField, sEmpty))
                iMade = dCounts.get((sTable, sField), 0)
                oConn.execute('UPDATE "%s" SET "%s" = CAST(trim("%s") AS INTEGER) WHERE %s' % (sTable, sField, sField, sWhole))
                iLeft = oConn.execute('SELECT count(*) FROM "%s" WHERE typeof("%s") = \'text\'' % (sTable, sField)).fetchone()[0]
                logLine("  %s.%s: %d values made whole numbers, %d empty ones made NULL, %d left as text since they are not whole numbers" % (sTable, sField, iMade, iEmpty, iLeft))
            if bWatched:
                oConn.execute('UPDATE "%s" SET edited = (SELECT e FROM keptEdited WHERE k = "%s"."%s")' % (sTable, sTable, sKey))
                oConn.execute("DROP TABLE keptEdited")
                logLine("  %s.%s: the edited trigger watches it, so every record's edited time was put back" % (sTable, sField))
        oConn.commit()
        sResult = oConn.execute("PRAGMA integrity_check").fetchone()[0]
        logLine("  integrity_check: " + sResult)
        if sResult != "ok": raise RuntimeError("integrity_check said " + sResult)
    finally:
        oConn.close()
    return len(lDone)


def retypeDatabase(sDb, dTables, bDry):
    """Declares the listed fields TEXTMEMO. Returns the number changed."""
    oConn = sqlite3.connect(sDb)
    iChanged = 0
    try:
        lFields, lTables = [], []
        for sTable, lsFields in sorted(dTables.items()):
            oRow = oConn.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?", (sTable,)).fetchone()
            if not oRow:
                logLine("  %s: no table %s; nothing to change" % (os.path.basename(sDb), sTable)); continue
            sSql = oRow[0]
            for sField in lsFields:
                sNew = retypedSql(sSql, sField)
                if sNew is None:
                    logLine("  %s.%s: not TEXTMARKDOWN; nothing to change" % (sTable, sField)); continue
                sSql = sNew
                lFields.append((sTable, sField))
            if sSql != oRow[0]: lTables.append((sTable, sSql))
        for sTable, sField in lFields: logLine("  %s.%s: TEXTMARKDOWN to TEXTMEMO%s" % (sTable, sField, " (dry run)" if bDry else ""))
        if bDry or not lTables: return len(lFields)
        iVersion = oConn.execute("PRAGMA schema_version").fetchone()[0]
        oConn.execute("PRAGMA writable_schema = ON")
        for sTable, sSql in lTables:
            oConn.execute("UPDATE sqlite_master SET sql = ? WHERE type = 'table' AND name = ?", (sSql, sTable))
        oConn.execute("PRAGMA schema_version = %d" % (iVersion + 1))
        oConn.execute("PRAGMA writable_schema = OFF")
        oConn.commit()
        iChanged = len(lFields)
    finally:
        oConn.close()
    oCheck = sqlite3.connect(sDb)
    try:
        sResult = oCheck.execute("PRAGMA integrity_check").fetchone()[0]
        logLine("  integrity_check: " + sResult)
        if sResult != "ok": raise RuntimeError("integrity_check said " + sResult)
    finally:
        oCheck.close()
    return iChanged


def auditDatabase(sDb, sTemplate):
    """WARN lines for TEXTMARKDOWN fields besides notes that are short and seldom structured. Returns their number."""
    iWarned = 0
    oConn = sqlite3.connect("file:" + sDb + "?mode=ro", uri=True)
    try:
        for (sTable,) in oConn.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE '%fts%' AND name NOT LIKE 'sqlite%'").fetchall():
            for oCol in oConn.execute('PRAGMA table_info("%s")' % sTable).fetchall():
                sField, sType = oCol[1], (oCol[2] or "").upper()
                if sType != "TEXTMARKDOWN" or sField.lower() == "notes": continue
                if sField in dKeep.get(sTemplate, {}).get(sTable, []): continue
                lsValues = [r[0] for r in oConn.execute('SELECT "%s" FROM "%s" WHERE coalesce("%s", \'\') <> \'\'' % (sField, sTable, sField))]
                if not lsValues: continue
                nAverage = sum(len(s) for s in lsValues) / len(lsValues)
                nShare = sum(1 for s in lsValues if reStructure.search(s)) / len(lsValues)
                if nAverage < iShortAverage and nShare < nStructuredShare:
                    iWarned += 1
                    logLine("WARN %s.%s.%s is TEXTMARKDOWN but short and plain: %d filled, %d characters on average, %d%% structured"
                            % (os.path.basename(sDb), sTable, sField, len(lsValues), nAverage, round(100 * nShare)))
    finally:
        oConn.close()
    return iWarned


reTimeOnly = re.compile(r"^\s*[0-9]{1,2}:[0-9]{2}(:[0-9]{2}(\.[0-9]+)?)?\s*$")
reHasTime = re.compile(r"[ T][0-9]{1,2}:[0-9]{2}")
# Patterns that only imitate a type: (test on the pattern, the type it means, whether the pattern then goes).
lPatternTypes = [
    (lambda s: s in ("^$|^https?://\\S+$", "^https?://\\S+$"), "TEXTURL", True),
    (lambda s: "[0-9+()" in s and "{7,}" in s, "TEXTPHONE", True),
    (lambda s: "@[^@\\s]+\\." in s, "TEXTEMAIL", True),
    (lambda s: s.startswith("^$|^[0-9]{4}-[0-9]{2}-[0-9]{2}"), "date", True),
    (lambda s: s == "^$|^[0-9]{4}$", "TEXTDATE", False),
]


def columnsOf(oConn):
    """{table: {field: declared type}} for the ordinary tables of a database."""
    dOut = {}
    for (sTable,) in oConn.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite%' AND coalesce(sql, '') NOT LIKE 'CREATE VIRTUAL%'").fetchall():
        dOut[sTable] = {r[1]: (r[2] or "").upper() for r in oConn.execute('PRAGMA table_info("%s")' % sTable)}
    return dOut


def holdsTime(oConn, sTable, sField):
    """Whether any stored value of a field has a time after a date."""
    for (sValue,) in oConn.execute('SELECT "%s" FROM "%s" WHERE coalesce("%s", \'\') <> \'\'' % (sField, sTable, sField)):
        if reHasTime.search(str(sValue)): return True
    return False


def dateTimeRules(sDb, sTemplate):
    """({table: [(field, from, to)]}, [(def_id, table, field)] patterns to clear), worked out from the stored values and the
    defs patterns: every TEXTTIME field holding a date, and every field whose pattern only imitated a type."""
    dExtra, lClear = {}, []
    oConn = sqlite3.connect("file:" + sDb + "?mode=ro", uri=True)
    try:
        dColumns = columnsOf(oConn)
        for sTable, dTypes in dColumns.items():
            for sField, sType in dTypes.items():
                if sType != "TEXTTIME" or sField.lower() in ("added", "edited"): continue
                lsValues = [str(r[0]) for r in oConn.execute('SELECT "%s" FROM "%s" WHERE coalesce("%s", \'\') <> \'\' LIMIT 200' % (sField, sTable, sField))]
                if lsValues and all(reTimeOnly.match(v) for v in lsValues):
                    logLine("  %s.%s: TEXTTIME holding times alone, so it stays a time of day" % (sTable, sField)); continue
                dExtra.setdefault(sTable, []).append((sField, "TEXTTIME", "TEXTDATETIME"))
        if "defs" not in dColumns or "pattern" not in dColumns["defs"]: return dExtra, lClear
        for iId, sTbl, sFld, sPattern in oConn.execute("SELECT def_id, tbl, fld, pattern FROM defs WHERE coalesce(pattern, '') <> '' AND coalesce(val, '') = ''").fetchall():
            for fnTest, sMeant, bClear in lPatternTypes:
                if not fnTest(sPattern): continue
                lsTables = [t for t in dColumns if t != "defs" and (sTbl == "*" or t == sTbl) and sFld in dColumns[t]]
                bAll = bool(lsTables)
                for sTable in lsTables:
                    sType = dColumns[sTable][sFld]
                    sTo = sMeant
                    if sMeant == "date": sTo = "TEXTDATETIME" if holdsTime(oConn, sTable, sFld) else "TEXTDATE"
                    if sType == sTo: continue
                    if sType in ("", "TEXT", "TEXTLINE") or (sMeant == "date" and sType in ("TEXTDATE", "TEXTTIME")):
                        dExtra.setdefault(sTable, []).append((sFld, sType or "TEXT", sTo))
                    else:
                        bAll = False
                        logLine("  %s.%s: its pattern means %s, but it is %s, so it is left as it is" % (sTable, sFld, sTo, sType))
                if bClear and bAll: lClear.append((iId, sTbl, sFld))
                break
    finally:
        oConn.close()
    return dExtra, lClear


def clearPatterns(sDb, lClear, bDry):
    """Empties the defs patterns a type now says. The edited trigger stamps those defs rows, which is right: they changed."""
    if not lClear: return 0
    for iId, sTbl, sFld in lClear: logLine("  defs %d (%s.%s): pattern cleared, since the type says it%s" % (iId, sTbl, sFld, " (dry run)" if bDry else ""))
    if bDry: return len(lClear)
    oConn = sqlite3.connect(sDb)
    try:
        oConn.executemany("UPDATE defs SET pattern = NULL WHERE def_id = ?", [(i,) for i, _t, _f in lClear])
        oConn.commit()
    finally:
        oConn.close()
    return len(lClear)


def sha256Of(sPath):
    import hashlib
    oHash = hashlib.sha256()
    with open(sPath, "rb") as fIn:
        for abChunk in iter(lambda: fIn.read(1 << 20), b""): oHash.update(abChunk)
    return oHash.hexdigest()


def otherDatabases():
    """Every database outside templates that DbDo knows of: its working copies, the older templates folder, and each .db
    its settings name. Paths are unique, case ignored."""
    lsFound, setSeen = [], set()
    def add(sPath):
        sFull = os.path.abspath(sPath)
        if sFull.lower() in setSeen or not os.path.isfile(sFull) or os.path.getsize(sFull) == 0: return
        if sFull.lower().startswith(os.path.join(sProject, "templates").lower() + os.sep): return
        setSeen.add(sFull.lower()); lsFound.append(sFull)
    # Only the local tree (7 December 2026): a Homer app keeps its files under %LOCALAPPDATA%, and DbDo no longer opens
    # the folder it once used elsewhere; a database there that is still opened is in the recent files read below.
    sLocal = os.environ.get("LOCALAPPDATA", "")
    lsDataDirs = [os.path.join(sLocal, "DbDo", "data")] if sLocal else []
    for sDir in lsDataDirs:
        for sPath in glob.glob(os.path.join(sDir, "**", "*.db"), recursive=True): add(sPath)
    for sDir in ([os.path.join(sLocal, "DbDo")] if sLocal else []):
        for sInix in glob.glob(os.path.join(sDir, "*.inix")):
            try:
                with open(sInix, "r", encoding="utf-8-sig", errors="replace") as fIn:
                    for sPath in re.findall(r"[A-Za-z]:\\[^\r\n=|\"]*?\.db\b", fIn.read()): add(sPath)
            except OSError as oError: logLine("  could not read %s: %s" % (sInix, oError))
    return lsFound


def retypeOther(sDb, bDry):
    """Applies the general rules and the date, time and pattern rules to a database outside templates. Answers the number
    of fields retyped; an error is logged and said as a warning, since DbDo reads an old TEXTTIME added as a date and time."""
    sName = os.path.splitext(os.path.basename(sDb))[0]
    sSeed = sDb + ".seed"
    try:
        bUntouched = os.path.isfile(sSeed) and open(sSeed, "r", encoding="utf-8-sig").read().strip().lower() == sha256Of(sDb)
        dExtra, lClear = dateTimeRules(sDb, sName)
        iDone = retypeByRules(sDb, sName, bDry, dExtra)
        iDone += clearPatterns(sDb, lClear, bDry)
        if iDone and bUntouched and not bDry:
            with open(sSeed, "w", encoding="ascii") as fOut: fOut.write(sha256Of(sDb))
            logLine("  %s: still as seeded, so its .seed fingerprint was written afresh" % sDb)
        return iDone
    except Exception as oError:
        logLine("WARN %s could not be retyped: %s" % (sDb, oError))
        sayLine("Warning: %s could not be retyped (%s); DbDo still reads it." % (sDb, oError))
        return 0


def main(lsArgs):
    bDry = "--dry" in [s.lower() for s in lsArgs]
    logLine("retypeText: " + os.path.abspath(__file__))
    logLine("Python " + sys.version.split()[0] + ", SQLite " + sqlite3.sqlite_version + ", " + platform.platform())
    logLine("cwd " + os.getcwd() + "; arguments " + (" ".join(lsArgs) or "(none)"))
    iChanged = iWarned = iFailed = iRetyped = 0
    sShared = os.path.join(sProject, "data", "defs.db")
    if os.path.isfile(sShared) and os.path.getsize(sShared) > 0:
        logLine("data\\defs.db: " + sShared)
        try: iRetyped += retypeByRules(sShared, "data", bDry)
        except Exception as oError:
            iFailed += 1
            logLine("ERROR data\\defs.db: %s" % oError)
            sayLine("The fields of data\\defs.db could not be retyped: %s" % oError)
    for sDb in sorted(glob.glob(os.path.join(sProject, "templates", "*", "*.db")), key=str.lower):
        sTemplate = os.path.basename(os.path.dirname(sDb))
        if os.path.splitext(os.path.basename(sDb))[0] != sTemplate or os.path.getsize(sDb) == 0: continue
        logLine(sTemplate + ": " + sDb)
        try:
            dTables = {k: list(v) for k, v in dPlain.get("*", {}).items()}
            for sTable, lsFields in dPlain.get(sTemplate, {}).items(): dTables.setdefault(sTable, []).extend(lsFields)
            iChanged += retypeDatabase(sDb, dTables, bDry)
            dExtra, lClear = dateTimeRules(sDb, sTemplate)
            iRetyped += retypeByRules(sDb, sTemplate, bDry, dExtra)
            iRetyped += clearPatterns(sDb, lClear, bDry)
            iWarned += auditDatabase(sDb, sTemplate)
        except Exception as oError:
            iFailed += 1
            logLine("ERROR %s: %s" % (sTemplate, oError))
            sayLine("The text fields of %s could not be retyped: %s" % (sTemplate, oError))
    lsOther = otherDatabases()
    logLine("%d database%s outside templates" % (len(lsOther), "" if len(lsOther) == 1 else "s"))
    for sDb in lsOther:
        logLine("other: " + sDb)
        iRetyped += retypeOther(sDb, bDry)
    sayLine("Field types: %d made plain text, %d given a more specific type, %d guideline warning%s%s." % (iChanged, iRetyped, iWarned, "" if iWarned == 1 else "s",
            ", %d database%s failed" % (iFailed, "" if iFailed == 1 else "s") if iFailed else ""))
    sayLine("Log: " + sLogPath)
    return 1 if iFailed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
