"""checkTemplates.py -- checks every DbDo template the way the October 2026 audit did, and repairs what DbDo's own
conventions settle, so a template database and its companion files are proven to work together on every build.

WHY. An outside audit of the templates (12 October 2026) found the databases healthy and the workflows around them
broken: 13 of 22 SQL statements failed on the very databases they shipped with, because identity fields had been
renamed (unq and prm became prime, prime1 and prime2) and the queries had not. A build that checks only the databases
cannot see that. This script runs every statement on the database it ships beside, and the build stops when one fails.

WHAT IT CHECKS, for each templates\\<root>\\<root>.db:
  - SQLite's integrity and foreign-key checks.
  - Every map row resolves, at both ends, to exactly one record of the table it names.
  - Every relationship kind used in maps is a value in defs (tbl = maps, fld = kind), so the edit dialog offers it.
  - Every table with a prime has a unique index on it, so a map can never point at two records.
  - Every table of DbDo's shape is in the table's own order (24 November 2026): its id, added and edited; the main
    fields; then notes, tags, url, look, prime and marked.
  - Every look and prime joins its parts with char(31), the unit separator, as DbDo does (24 November 2026), so no
    table is rebuilt at a person's first open and a fresh copy keeps the fingerprint of its template.
  - No prime holds an id (24 November 2026): not the table's own, not a source's, not a link's -- with the two
    exceptions named in dIdPrimeKept, tables whose records are nothing but a pair of links.
  - Every edited trigger watches every content field: all but the id, added, edited, look, prime and marked, the same
    rule DbDo uses when it creates a table. Marking a row is deliberately not an edit.
  - Every SQL file in the folder: each statement runs, read-only, and returns at least one row.
  - <root>.inix: every SelectFields and OrderFields column exists in its table, and WhereFilter is valid SQL.
  - Report-<Name>.md: every report names its table, which exists; its filter, sort and group work on it; its tags balance; and every field
    the bands use is a column of it.
  - The views table inside the database: each table it describes exists, its columns exist and its filter runs.
  - Every .dbdo script, in either form: its table exists, and its filter and order run together.
  - No record has an empty prime or look, so every record can be pointed at and spoken.
  - No template is in WAL mode, and no -wal, -shm or -journal file sits beside a template database, since the
    installer copies the templates folder whole.
  - A template folder holds its database. RadioTrail's is built on this machine (it is not in git); the build makes it
    when it is missing.

WHAT --repair DOES, before checking, inside one transaction per database:
  - Rebuilds a table whose columns are in any other order into the table's own, keeping every row, index and trigger;
    the main fields keep their order, except where fetchStations.dMainOrders names one (defs, maps, stations).
  - Converts a look or prime joined with a vertical bar to char(31), by text, keeping its fields, and moves each map
    link to the new primes: the linked tables first, then defs and maps.
  - Runs ANALYZE when a table with an index and rows has no statistics, so SQLite picks the best index from the first
    open and DbDo's PRAGMA optimize at close leaves an untouched copy as it was.
  - Takes every id out of a prime, keeping the other fields in order, or using the fields dPrimeFields names. It refuses,
    changing nothing, when the records would then share a prime, so no record is ever lost to the rule.
  - Merges records that share a prime: the first keeps its id, takes any field it lacks from the others, and gains
    their notes and tags lines; the others go. Their links were already the first's, since a map names a prime.
  - Adds a missing unique prime index once no duplicates remain.
  - Rewrites an edited trigger that misses a content field, in DbDo's own form.
  - Adds each relationship kind used in maps but missing from defs, with a sentence saying which way it reads.
  - Adds any index of DbDo's standard set that is missing, by the same rule DbDo's open sweep uses (SQLite plan step
    2, 15 November 2026): maps (tbl1, prime1) and (tbl2, prime2), defs (tbl, fld, ordinal, val), and each declared
    foreign key or _id link. An index counts as present when an existing full index starts with those columns.
  - Removes only an index proven redundant, after reading its definition: a plain index on the INTEGER PRIMARY KEY,
    which is the rowid and already indexed, and a plain index on exactly the columns of a unique index. On the
    templates of 15 November 2026 that is RadioTrail's three key indexes and JobTrail's idx_jobs_prime. Unique
    indexes and the optional tags, added, edited, url and marked indexes are kept until a recorded decision.
Before that transaction, a template in WAL mode is switched to the ordinary journal mode the way SQLite intends: a
TRUNCATE checkpoint, then journal_mode=DELETE, then it is closed, reopened, and its row counts and integrity compared
with what they were. No side file is ever deleted by hand.
Repairs change only the templates in this development folder. A user's own copy is never touched.

WHAT --schema <root> DOES. RadioTrail's database is built on this machine and kept out of git, so a clean checkout
had no way to make one: fetchStations could only copy it. --schema writes templates\\<root>\\<root>.schema from the
database -- every table, index and trigger, and the rows of defs and views, but no records -- and fetchStations
builds a new RadioTrail.db from it when there is none to copy. The file is rewritten only when it would change.

USAGE
  scripts\\checkTemplates                 check every template; exit 1 when anything fails
  scripts\\checkTemplates --repair        repair, then check
  scripts\\checkTemplates --repair JobTrail RadioTrail    only these templates
  scripts\\checkTemplates --repair --schema RadioTrail     also write RadioTrail.schema, as the build does

Every run writes logs\\DbDo-checkTemplates-<date>-<time>.log with every check and its result.
"""

import datetime, glob, os, platform, re, sqlite3, sys, traceback

# ONE RULE, ONE REBUILD (24 November 2026). The prime helpers live in RadioTrail's fetchStations.py, because a listener's
# own RadioTrail copy needs them where DbDo is installed, with no scripts folder; this check imports them rather than
# keeping a second copy. No bytecode is written, since the installer ships the templates folder whole.
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates", "RadioTrail"))
import fetchStations as primeRule

dKindNotes = {
    "ContactTrail|in_group": "Subject contact belongs to the object group.",
    "MusicTrail|features": "Subject album features the object performer as a guest.",
    "MusicTrail|member_of": "Subject performer is or was a member of the object performer, a band or group.",
    "MusicTrail|recorded": "Subject performer recorded the object album.",
    "RecipeTrail|uses": "Subject recipe uses the object ingredient; the amount is in the map row's notes.",
}
lBandKeys = ["detail", "footer", "group_footer", "group_header", "header"]
# FIELDS A TEMPLATE LEAVES UNWATCHED ON PURPOSE (12 October 2026). "edited" means a person or a deliberate repair changed
# the record. RadioTrail's catalog refresh rewrites votes, clicks, trend and the check and seen dates of all 55,000
# stations, the probes stamp probed, and every play counts plays: watching those would make every station "edited"
# after each refresh or play. fetchStations keeps them out of its trigger, and this check honors that. The first run
# of this script did not, and rewrote RadioTrail's trigger to watch them; that was put right the same day.
dUnwatched = {"RadioTrail|stations": ["clicks", "last_check", "last_played", "last_seen", "plays", "probed", "trend", "votes"]}
lNotWatched = ["added", "edited", "look", "marked", "prime"]
lSchemaRows = ["defs"]  # the views table was retired on 4 November 2026
lSkipTables = ["sqlean_define", "views"]  # views is dropped by retireViewsTable when its .inix holds its values
# NO ID IN A PRIME (24 November 2026, Jamal's ruling). A prime tells whether a record is already in a table, across
# databases; an id cannot -- a table's own id or a source's id is different for every record, and a link's id is this
# database's number for another record. --repair drops the ids and keeps the other prime fields in order; these
# tables get fields of their own instead, because what remains would not say what the record is.
dPrimeFields = {
    # An order is known by its day and where it went; the day alone would make two orders of one day one.
    "northwind|orders": ["order_date", "ship_city", "ship_country"],
}
# The two tables whose records are only a pair of links -- an invoice line is a track on an invoice, an order line a
# product on an order -- have nothing but the two ids to be known by. They keep them, named here so the check passes
# them and no other; the way to free them is to give each line words of its own, which these sample databases lack.
dIdPrimeKept = {
    "chinook|invoice_items": "an invoice line is only a track on an invoice",
    "northwind|order_details": "an order line is only a product on an order",
}
sVersion = "2026-12-08 version 9: each template carries the views scripts\\templateViews.py defines"

lErrors = []
lRepairs = []
sLogPath = ""
sProject = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def log(sText):
    """Appends a timestamped line to the log."""
    if not sLogPath: return False
    with open(sLogPath, "a", encoding="utf-8-sig") as f: f.write(datetime.datetime.now().strftime("%H:%M:%S") + " " + sText + "\n")
    return True


def say(sText):
    """Prints a line for the listener and logs it."""
    print(sText, flush=True)
    log("SAY " + sText)
    return True


def fail(sRoot, sText):
    """Records a failed check."""
    lErrors.append(sRoot + ": " + sText)
    log("FAIL " + sRoot + ": " + sText)
    return False


def repaired(sRoot, sText):
    """Records a repair."""
    lRepairs.append(sRoot + ": " + sText)
    log("REPAIR " + sRoot + ": " + sText)
    return True


def plural(iCount, sOne, sMany=""):
    """1 table, 2 tables."""
    return "{:,}".format(iCount) + " " + (sOne if iCount == 1 else (sMany or sOne + "s"))


def quoted(sName):
    """A name quoted for SQL."""
    return '"' + sName.replace('"', '""') + '"'


# ---------------------------------------------------------------- reading .inix

def readInix(sPath):
    """[(section, {key: value})] from an .inix file: [section] lines, key = value, and values fenced with three double
    quotes or a backtick across several lines. Enough for the keys this script checks."""
    lSections, sSection, dKeys, sKey, sFence, lValue = [], "", {}, "", "", []
    with open(sPath, encoding="utf-8-sig") as f: lLines = f.read().splitlines()
    for sLine in lLines:
        if sFence:
            if sLine.strip() == sFence:
                dKeys[sKey] = "\n".join(lValue)
                sFence, lValue = "", []
            else:
                lValue.append(sLine)
            continue
        if sLine.lstrip().startswith(";") or sLine.lstrip().startswith("#") or not sLine.strip(): continue
        oMatch = re.match(r"^\s*\[(.+)\]\s*$", sLine)
        if oMatch:
            lSections.append((sSection, dKeys))
            sSection, dKeys = oMatch.group(1).strip(), {}
            continue
        if "=" not in sLine: continue
        sKey, sValue = [s.strip() for s in sLine.split("=", 1)]
        if sValue in ('"""', "`"):
            sFence = sValue
            continue
        dKeys[sKey] = sValue.strip('"') if sValue.startswith('"') and sValue.endswith('"') and len(sValue) > 1 else sValue
    lSections.append((sSection, dKeys))
    return lSections


# ---------------------------------------------------------------- schema helpers

def tables(oDb):
    """The ordinary tables of a database. A full-text index and its shadow tables (25 November 2026) are SQLite's
    bookkeeping, not records: BrailleForum's articles_fts, with articles_fts_config, _data, _docsize and _idx, has no
    id, prime or marked to check or repair, and DbDo leaves them out of its list of tables too."""
    lRows = oDb.execute("SELECT name, COALESCE(sql, '') FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()
    lVirtual = [sName for sName, sSql in lRows if sSql.lstrip().upper().startswith("CREATE VIRTUAL")]
    return [sName for sName, sSql in lRows if sName not in lVirtual and not any(sName.startswith(s + "_") for s in lVirtual)]


def columns(oDb, sTable):
    """[(name, pk, hidden)] for every column, generated ones included (hidden 2 or 3)."""
    return [(r[1], r[5], r[6]) for r in oDb.execute("PRAGMA table_xinfo(" + quoted(sTable) + ")")]


def columnNames(oDb, sTable):
    """Every column name of a table, lower-cased."""
    return [s.lower() for s, iPk, iHidden in columns(oDb, sTable)]


def primaryKey(oDb, sTable):
    """The table's integer primary key column, or ''."""
    return next((s for s, iPk, iHidden in columns(oDb, sTable) if iPk), "")


def contentColumns(oDb, sTable, sRoot=""):
    """The columns an edited trigger must watch: every stored column but the key, DbDo's bookkeeping ones, and any the
    template leaves unwatched on purpose."""
    lSkip = lNotWatched + dUnwatched.get(sRoot + "|" + sTable, [])
    return [s for s, iPk, iHidden in columns(oDb, sTable) if not iPk and iHidden == 0 and s.lower() not in lSkip]


def watchedColumns(oDb, sTable):
    """The columns the table's edited trigger watches, or None when it has none."""
    oRow = oDb.execute("SELECT sql FROM sqlite_master WHERE type = 'trigger' AND name = ?", ("trg_" + sTable + "_edited",)).fetchone()
    if not oRow: return None
    oMatch = re.search(r"AFTER UPDATE OF (.*?) ON ", oRow[0], re.S)
    return [s.strip().strip('"') for s in oMatch.group(1).split(",")] if oMatch else []


def editedTrigger(sTable, sPk, lCols):
    """The edited trigger in exactly the form DbDo writes when it creates a table."""
    return ("CREATE TRIGGER " + quoted("trg_" + sTable + "_edited") + " AFTER UPDATE OF " + ", ".join(quoted(s) for s in lCols)
            + " ON " + quoted(sTable) + " FOR EACH ROW WHEN " + " OR ".join("OLD." + quoted(s) + " IS NOT NEW." + quoted(s) for s in lCols)
            + " BEGIN UPDATE " + quoted(sTable) + " SET edited = CURRENT_TIMESTAMP WHERE " + quoted(sPk) + " = NEW." + quoted(sPk) + "; END")


def hasUniquePrime(oDb, sTable):
    """Whether a unique index covers exactly the prime column."""
    for oIndex in oDb.execute("PRAGMA index_list(" + quoted(sTable) + ")").fetchall():
        if oIndex[2] and [r[2] for r in oDb.execute("PRAGMA index_info(" + quoted(oIndex[1]) + ")")] == ["prime"]: return True
    return False


def primeTables(oDb):
    """Tables carrying a prime, other than DbDo's own metadata."""
    return [s for s in tables(oDb) if s not in lSkipTables and "prime" in columnNames(oDb, s)]


# ---------------------------------------------------------------- repairs

def mergeDuplicates(oDb, sRoot, sTable):
    """Merges records sharing a prime into the first of them (lowest id), through the shared rule in fetchStations."""
    lMerged = primeRule.mergeSamePrime(oDb, sTable, contentColumns(oDb, sTable))
    for sPrime, lIds in lMerged:
        repaired(sRoot, sTable + ": merged " + plural(len(lIds), "record") + " sharing the prime " + repr(sPrime) + " into id " + str(lIds[0]))
    return len(lMerged)


def idsInPrime(oDb, sTable):
    """The id columns a table's prime is built from."""
    return [s for s in primeRule.primeFieldsOf(oDb, sTable) if primeRule.isIdColumn(s)]


def primeWithoutIds(oDb, sRoot, sTable):
    """Rebuilds a prime that holds an id from the fields dPrimeFields names, or from its other fields in order. Changes
    nothing, and fails, when the records would then share a prime -- the rule never costs a record."""
    lIds = idsInPrime(oDb, sTable)
    if not lIds or (sRoot + "|" + sTable) in dIdPrimeKept: return 0
    lFields = primeRule.primeFieldsOf(oDb, sTable)
    lNew = dPrimeFields.get(sRoot + "|" + sTable) or [s for s in lFields if not primeRule.isIdColumn(s)]
    if not lNew:
        fail(sRoot, sTable + ": its prime is only " + ", ".join(lIds) + "; name its fields in dPrimeFields, or the reason it keeps them in dIdPrimeKept")
        return 0
    sKey = "||char(31)||".join("coalesce(CAST(" + quoted(s) + " AS TEXT),'')" for s in lNew)
    iRows, iDistinct = oDb.execute("SELECT count(*), count(DISTINCT " + sKey + ") FROM " + quoted(sTable)).fetchone()
    if iDistinct < iRows:
        fail(sRoot, sTable + ": a prime of " + ", ".join(lNew) + " would make " + plural(iRows - iDistinct, "record") + " share one, so the ids stay until the fields are chosen")
        return 0
    iChanged = primeRule.setPrimeFields(oDb, sTable, lNew)
    repaired(sRoot, sTable + ": the prime is now " + ", ".join(lNew) + ", without " + ", ".join(lIds) + "; " + plural(iChanged, "record") + " renamed, and their links followed")
    return 1


def seedKinds(oDb, sRoot):
    """Adds each relationship kind used in maps but missing from defs."""
    lHave = tables(oDb)
    if "maps" not in lHave or "defs" not in lHave: return 0
    lLookupCols = columnNames(oDb, "defs")
    if not all(s in lLookupCols for s in ("tbl", "fld", "val")): return 0
    lSeeded = [r[0] for r in oDb.execute("SELECT val FROM defs WHERE tbl = 'maps' AND fld = 'kind'")]
    iOrdinal = (oDb.execute("SELECT max(ordinal) FROM defs WHERE tbl = 'maps' AND fld = 'kind'").fetchone()[0] or 0) if "ordinal" in lLookupCols else 0
    iAdded = 0
    for sKind, sTbl1, sTbl2 in oDb.execute("SELECT kind, min(tbl1), min(tbl2) FROM maps WHERE kind IS NOT NULL AND kind <> '' GROUP BY kind ORDER BY kind").fetchall():
        if sKind in lSeeded: continue
        sNote = dKindNotes.get(sRoot + "|" + sKind, "")
        if not sNote:
            sNote = "Subject " + sTbl1.rstrip("s") + " " + sKind.replace("_", " ") + " the object " + sTbl2.rstrip("s") + "."
            log("No written description for " + sRoot + " kind " + sKind + "; using the generic one: " + sNote)
        iOrdinal += 1
        dRow = {"tbl": "maps", "fld": "kind", "val": sKind, "ordinal": iOrdinal, "src": sRoot, "descrip": sNote}
        lCols = [s for s in dRow if s in lLookupCols]
        oDb.execute("INSERT INTO defs (" + ", ".join(lCols) + ") VALUES (" + ", ".join("?" for s in lCols) + ")", [dRow[s] for s in lCols])
        repaired(sRoot, "added the relationship kind " + sKind + " to defs: " + sNote)
        iAdded += 1
    return iAdded


# ---------------------------------------------------------------- indexes (SQLite plan step 2, 15 November 2026)

def indexes(oDb, sTable):
    """[(name, unique, origin, partial, [columns])] for every index of a table."""
    lOut = []
    for oRow in oDb.execute("PRAGMA index_list(" + quoted(sTable) + ")").fetchall():
        lOut.append((oRow[1], oRow[2], oRow[3], oRow[4], [r[2] for r in oDb.execute("PRAGMA index_info(" + quoted(oRow[1]) + ")")]))
    return lOut


def rowidKey(oDb, sTable):
    """The INTEGER PRIMARY KEY column, which is the rowid itself, or ''."""
    lPk = [(s, sType) for iCid, s, sType, iNotNull, vDefault, iPk, iHidden in oDb.execute("PRAGMA table_xinfo(" + quoted(sTable) + ")") if iPk]
    oSql = oDb.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?", (sTable,)).fetchone()
    if len(lPk) != 1 or lPk[0][1].strip().upper() != "INTEGER" or (oSql and "WITHOUT ROWID" in (oSql[0] or "").upper()): return ""
    return lPk[0][0]


def indexTables(oDb):
    """Ordinary tables, without virtual tables and their shadow tables."""
    lVirtual = [r[0] for r in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND sql LIKE 'CREATE VIRTUAL%'")]
    return [s for s in tables(oDb) if s not in lVirtual and not any(s.startswith(v + "_") for v in lVirtual) and not s.startswith("sqlean_")]


def standardIndexes(oDb, sTable):
    """[(index name, [columns])] DbDo's standard set wants on a table; the same rule as DbDo.cs standardIndexColumns."""
    lCols = [r[1] for r in oDb.execute("PRAGMA table_xinfo(" + quoted(sTable) + ")")]
    lLower = [s.lower() for s in lCols]
    lPk = [r[1] for r in oDb.execute("PRAGMA table_xinfo(" + quoted(sTable) + ")") if r[5]]
    lWanted = []
    def add(sName, lList):
        if lList and [s.lower() for s in lList] not in [[x.lower() for x in t[1]] for t in lWanted]: lWanted.append((sName, lList))
    if sTable.lower() == "maps" and all(s in lLower for s in ["tbl1", "prime1", "tbl2", "prime2"]):
        add("idx_maps_record1", ["tbl1", "prime1"])
        add("idx_maps_record2", ["tbl2", "prime2"])
    if sTable.lower() == "defs" and all(s in lLower for s in ["tbl", "fld", "ordinal", "val"]):
        add("idx_defs_lookup", ["tbl", "fld", "ordinal", "val"])
    dKeys = {}
    for oRow in oDb.execute("PRAGMA foreign_key_list(" + quoted(sTable) + ")"): dKeys.setdefault(oRow[0], []).append((oRow[1], oRow[3]))
    for iId in sorted(dKeys):
        lList = [s for iSeq, s in sorted(dKeys[iId])]
        add("idx_" + sTable + "_" + "_".join(lList), lList)
    for s in lCols:
        if not s.lower().endswith("_id") or s.lower() == "id" or (len(lPk) == 1 and lPk[0].lower() == s.lower()) or s.lower() == (sTable + "_id").lower(): continue
        add("idx_" + sTable + "_" + s, [s])
    return lWanted


def covered(oDb, sTable, lWanted):
    """Whether a full index starts with these columns, or they are the rowid key."""
    if len(lWanted) == 1 and rowidKey(oDb, sTable).lower() == lWanted[0].lower(): return True
    for sName, iUnique, sOrigin, iPartial, lCols in indexes(oDb, sTable):
        if not iPartial and [s.lower() for s in lCols[:len(lWanted)]] == [s.lower() for s in lWanted]: return True
    return False


def redundantIndexes(oDb, sTable):
    """[(index name, reason)] for plain indexes proven redundant: one on the rowid key, or one on exactly the columns
    of a unique index. Unique, automatic and partial indexes are never listed."""
    lOut, lAll, sRowid = [], indexes(oDb, sTable), rowidKey(oDb, sTable)
    for sName, iUnique, sOrigin, iPartial, lCols in lAll:
        if iUnique or sOrigin != "c" or iPartial: continue
        lLower = [s.lower() for s in lCols]
        if sRowid and lLower == [sRowid.lower()]:
            lOut.append((sName, "it indexes " + sRowid + ", the INTEGER PRIMARY KEY, which is the rowid and already indexed"))
            continue
        lTwin = [t[0] for t in lAll if t[1] and not t[3] and [s.lower() for s in t[4]] == lLower]
        if lTwin: lOut.append((sName, "the unique index " + lTwin[0] + " has exactly the same columns"))
    return lOut


def repairIndexes(oDb, sRoot):
    """Adds the missing standard indexes and removes the proven-redundant ones, inside the caller's transaction."""
    lNames = [r[0].lower() for r in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'index'")]
    for sTable in indexTables(oDb):
        for sName, sReason in redundantIndexes(oDb, sTable):
            oSql = oDb.execute("SELECT sql FROM sqlite_master WHERE type = 'index' AND name = ?", (sName,)).fetchone()
            log(sRoot + ": dropping " + sName + ", defined as " + (oSql[0] if oSql else "(no SQL)"))
            oDb.execute("DROP INDEX " + quoted(sName))
            lNames.remove(sName.lower())
            repaired(sRoot, sTable + ": removed the redundant index " + sName + ", because " + sReason)
        for sName, lWanted in standardIndexes(oDb, sTable):
            if covered(oDb, sTable, lWanted): continue
            sBase, iSuffix = sName, 2
            while sName.lower() in lNames:
                sName = sBase + "_" + str(iSuffix)
                iSuffix += 1
            oDb.execute("CREATE INDEX " + quoted(sName) + " ON " + quoted(sTable) + " (" + ", ".join(quoted(s) for s in lWanted) + ")")
            lNames.append(sName.lower())
            repaired(sRoot, sTable + ": added the standard index " + sName + " on " + ", ".join(lWanted))
    return True


# ---------------------------------------------------------------- journal mode and side files

def rowCounts(oDb):
    """{table: rows} for every ordinary table."""
    return {s: oDb.execute("SELECT count(*) FROM " + quoted(s)).fetchone()[0] for s in tables(oDb)}


def sideFiles(sDb):
    """The -wal, -shm and -journal files beside a database."""
    return [sDb + s for s in ("-wal", "-shm", "-journal") if os.path.isfile(sDb + s)]


def leaveWal(sRoot, sDb):
    """Switches a WAL template to the ordinary (DELETE) journal mode as SQLite intends -- a TRUNCATE checkpoint, then
    journal_mode=DELETE -- then reopens it and proves nothing was lost: the same row counts, integrity ok, and no side
    file left. A template ships as one file, and the installer must never copy a -wal or -shm beside it."""
    oDb = sqlite3.connect(sDb, isolation_level=None)
    try:
        sMode = oDb.execute("PRAGMA journal_mode").fetchone()[0].lower()
        if sMode != "wal": return True
        dBefore = rowCounts(oDb)
        oBusy = oDb.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
        log(sRoot + ": wal_checkpoint(TRUNCATE) gave busy " + str(oBusy[0]) + ", " + str(oBusy[1]) + " frames in the log, " + str(oBusy[2]) + " checkpointed")
        if oBusy[0] != 0: return fail(sRoot, "the WAL checkpoint was blocked by another connection; close DbDo and build again")
        sNew = oDb.execute("PRAGMA journal_mode=DELETE").fetchone()[0].lower()
        if sNew != "delete": return fail(sRoot, "journal_mode=DELETE answered " + sNew + ", so the template is still in WAL mode")
    finally:
        oDb.close()
    oDb = sqlite3.connect(sDb, isolation_level=None)
    try:
        sMode = oDb.execute("PRAGMA journal_mode").fetchone()[0].lower()
        dAfter = rowCounts(oDb)
        sIntegrity = oDb.execute("PRAGMA integrity_check").fetchone()[0]
    finally:
        oDb.close()
    if sMode != "delete": return fail(sRoot, "after reopening, the journal mode is " + sMode + ", not delete")
    if dAfter != dBefore: return fail(sRoot, "the row counts changed while leaving WAL mode: " + ", ".join(s + " " + str(dBefore.get(s)) + " to " + str(dAfter.get(s)) for s in sorted(set(dBefore) | set(dAfter)) if dBefore.get(s) != dAfter.get(s)))
    if sIntegrity != "ok": return fail(sRoot, "integrity_check after leaving WAL mode: " + sIntegrity)
    if sideFiles(sDb): return fail(sRoot, "side files remain after leaving WAL mode: " + ", ".join(os.path.basename(s) for s in sideFiles(sDb)))
    repaired(sRoot, "switched from WAL to the ordinary journal mode; " + plural(sum(dAfter.values()), "row") + " in " + plural(len(dAfter), "table") + " unchanged, integrity ok, no side file")
    return True


def analyzeMissing(oDb, sRoot):
    """Runs ANALYZE when a table with an index has no statistics (24 November 2026, from the sqlite-utils documentation's
    --analyze and SQLite's advice). The statistics in sqlite_stat1 let SQLite choose the best index for a filter or a
    sort; DbDo now runs PRAGMA optimize as a database closes, which analyzes a table that lacks them, so a template that
    ships with them leaves a person's untouched copy as it was. Only missing statistics count, so a template already
    analyzed is not rewritten on every build."""
    lIndexed = sorted({r[0] for r in oDb.execute("SELECT tbl_name FROM sqlite_master WHERE type = 'index' AND tbl_name NOT LIKE 'sqlite_%'")})
    if not lIndexed: return
    bStats = oDb.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'sqlite_stat1'").fetchone() is not None
    lHave = {r[0] for r in oDb.execute("SELECT DISTINCT tbl FROM sqlite_stat1")} if bStats else set()
    lMissing = [s for s in lIndexed if s not in lHave and oDb.execute("SELECT 1 FROM " + quoted(s) + " LIMIT 1").fetchone()]
    if not lMissing: return
    oDb.execute("PRAGMA analysis_limit = 400")
    oDb.execute("ANALYZE")
    repaired(sRoot, "statistics made for " + ", ".join(lMissing) + ", so SQLite picks the best index from the first open")


# ---------------------------------------------------------------- full-text indexes, retired indexes, the views table

# THE HOMER INDEX ON EVERY FULL-TEXT TABLE (7 December 2026, Jamal: "analyze all dbs ... whether they should be fts or
# not, and if yes, whether it is implemented optimally"). homerFts.conform makes each index index the table's notes and
# tags, store its rank, use no prefix index and keep the three triggers; the weights a builder chose are kept. The audit
# of 7 December found eleven indexes to conform: four in JobTrail and RadioTrail's with no stored rank, and seven in
# LifeSkills, SpeechImpact and WCAG leaving out notes or tags.
# NEW INDEXES BY homerFts.recommend's RULE: a table with a long-text field of its own, or 500 records of real text. The
# audit found three without one; their columns are chosen here, the words a person looks a record up by.
dFtsAdd = {
    "BookTrail|books": ["title", "subtitle", "author", "narrator", "series", "genre", "summary", "notes", "tags"],
    "RecipeTrail|recipes": ["name", "summary", "steps", "course", "cuisine", "notes", "tags"],
    "TechTraining|presentations": ["title", "presenter", "series", "category", "summary", "resources", "notes", "tags"],
    # THE CREATORS OF WINNING WORKS (12 December 2026): the check found BookAwards' and FilmAwards' new tables, about a
    # thousand people each with a paragraph or two of notes, would gain an index; MusicAwards' is given one too, so the
    # three stay alike.
    "BookAwards|creators": ["name", "role", "description", "occupation", "awards", "notes", "tags"],
    "FilmAwards|creators": ["name", "role", "description", "occupation", "awards", "notes", "tags"],
    "MusicAwards|creators": ["name", "role", "description", "occupation", "awards", "notes", "tags"],
    # ALIKE WITHIN A DATABASE (20 December 2026, Jamal: "evaluate whether any db should be converted to a db with fts").
    # A fresh audit of every table found every table the rule wants already indexed, and every personal database's main
    # tables too. Two tables fall short of the rule only by count: BlindVibeCoding's guidelines (29, with guidance and why
    # of about 250 characters) and workflows (9, with steps of about 500). Their four sibling tables are indexed, so a
    # word search worked in four of the six and not the other two; they get one too, as MusicAwards' creators did.
    "BlindVibeCoding|guidelines": ["title", "area", "guidance", "why", "source", "notes", "tags"],
    "BlindVibeCoding|workflows": ["title", "level", "goal", "steps", "notes", "tags"],
}
# THE AUDITED INDEXES (17 December 2026, Jamal: "an audit of each and every template db ... whether FTS is appropriate
# or not, and if so, whether it is implemented optimally"). Each entry is the index a table should have: its columns in
# order, each with its bm25 weight. Where a template's index lacks a column the table has, or weighs them otherwise, the
# index is made again this way. Columns the table lacks are left out, so an older build is not failed for them.
#   The award winners (artists, journalists, scientists, athletes) and the creators: who they are -- description,
#   occupation, awards from Wikidata -- was in each record but not in the index, or in it at weight 1 like a note.
#   TechTraining and RadioTrail weighed every column but the title 1, so a presenter's or a call sign's match ranked no
#   higher than a word in a transcript or a station's history.
# ROLLBACK: empty dFtsWanted; the indexes stay as they are.
lsWhoTheyAre = [("description", 3.0), ("occupation", 2.0), ("awards", 1.0), ("notes", 1.0), ("tags", 2.0)]
dFtsWanted = {
    "ArtAwards|artists": [("name", 10.0), ("medium", 4.0)] + lsWhoTheyAre,
    "JournalismAwards|journalists": [("name", 10.0), ("kind", 4.0)] + lsWhoTheyAre,
    "ScienceAwards|scientists": [("name", 10.0), ("field", 4.0)] + lsWhoTheyAre,
    "SportsAwards|athletes": [("name", 10.0), ("sport", 4.0)] + lsWhoTheyAre,
    "BookAwards|creators": [("name", 10.0), ("role", 3.0)] + lsWhoTheyAre,
    "FilmAwards|creators": [("name", 10.0), ("role", 3.0)] + lsWhoTheyAre,
    "MusicAwards|creators": [("name", 10.0), ("role", 3.0)] + lsWhoTheyAre,
    "TechTraining|presentations": [("title", 10.0), ("presenter", 5.0), ("series", 3.0), ("category", 2.0), ("summary", 2.0),
                                   ("resources", 1.0), ("transcript", 1.0), ("notes", 1.0), ("tags", 2.0)],
    # BLINDSKILLS' TRANSCRIPTS (20 December 2026): makeBlindSkills makes this index with the transcript, as TechTraining's.
    "BlindSkills|lessons": [("title", 10.0), ("presenter", 5.0), ("skill", 4.0), ("series", 3.0), ("category", 2.0), ("summary", 2.0),
                            ("transcript", 1.0), ("notes", 1.0), ("tags", 2.0)],
    "RadioTrail|stations": [("name", 10.0), ("call_sign", 8.0), ("slogan", 3.0), ("genre", 3.0), ("format", 3.0), ("country", 1.0),
                            ("state", 2.0), ("city", 2.0), ("language", 1.0), ("owner", 2.0), ("description", 2.0), ("history", 1.0),
                            ("notes", 1.0), ("tags", 2.0)],
}


def wantedRank(lWanted):
    """bm25(...) from [(column, weight)], in that order."""
    return "bm25(%s)" % ", ".join("%.1f" % n for _, n in lWanted)


def conformWanted(oDb, sRoot, homerFts):
    """Makes each audited index (dFtsWanted) as it should be: its columns, then its weights; a no-op when it already is."""
    for sKey, lWanted in sorted(dFtsWanted.items()):
        sOwner, sTable = sKey.split("|")
        if sOwner != sRoot or sTable not in tables(oDb): continue
        sFts = sTable + "_fts"
        lsHave = [r[1] for r in oDb.execute("PRAGMA table_info(" + quoted(sTable) + ")")]
        lWanted = [(s, n) for s, n in lWanted if s in lsHave]
        if not lWanted: continue
        lsWanted = [s for s, _ in lWanted]
        sRank = wantedRank(lWanted)
        d = homerFts.describe(oDb, sFts)
        if d and d["columns"] == lsWanted:
            if homerFts.rankWeights(d["rank"], d["columns"]) == dict(lWanted): continue
            homerFts.setRank(oDb, sFts, sRank)
            repaired(sRoot, sFts + ": weighed as audited, " + sRank)
            continue
        homerFts.createIndex(oDb, sTable, primaryKey(oDb, sTable), lsWanted, sFts, homerFts.sDefaultTokenize, "")
        homerFts.setRank(oDb, sFts, sRank)
        homerFts.optimize(oDb, sFts)
        repaired(sRoot, sFts + ": made again on " + ", ".join(lsWanted) + ", weighed " + sRank)


# INDEXES RETIRED BY A RECORDED DECISION (7 December 2026). DbDo reads a table whole into its client-side cursor, so an
# index serves only a filter's WHERE or a saved query's ORDER BY, never the grid's paging. The old open sweep indexed
# marked, look, tags, url, added and edited on every table: tags is searched with LIKE '%word%', which no index serves;
# marked and the dates are filtered rarely, and a scan of even RadioTrail's 17,000 stations takes milliseconds; and
# each one is rewritten on every edit (edited), every mark (marked) and every catalog refresh. In RadioTrail they held
# 2.3 MB. stations_genre goes for the same reason as tags: genre holds a list, searched with LIKE. Kept: the unique
# prime indexes, the maps and defs lookups, every link (_id) index, and the domain indexes a saved query uses
# (stations_votes for Most-Voted, stations_geo for country order, DescribedFilms' year and service).
lsRetiredIndexColumns = ["added", "edited", "look", "marked", "tags", "url"]
dRetiredIndexes = {"RadioTrail|stations_genre": "genre holds a list of genres, searched with LIKE '%word%', which no index serves"}


def conformFullText(oDb, sRoot):
    """Every full-text index made the Homer index, and the recommended ones added."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import homerFts
    if not hasattr(homerFts, "conform"):
        log(sRoot + ": homerFts is older than kit 1.419.0, so full-text indexes are left as they are")
        return
    if not homerFts.available(oDb): return
    for (sFts,) in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND sql LIKE 'CREATE VIRTUAL TABLE%' AND lower(sql) LIKE '%fts5%'").fetchall():
        lsDone = homerFts.conform(oDb, sFts)
        if lsDone: repaired(sRoot, sFts + ": " + "; ".join(lsDone))
    conformWanted(oDb, sRoot, homerFts)
    for sKey, lsWanted in sorted(dFtsAdd.items()):
        sOwner, sTable = sKey.split("|")
        if sOwner != sRoot or sTable not in tables(oDb): continue
        if oDb.execute("SELECT 1 FROM sqlite_master WHERE name = ?", (sTable + "_fts",)).fetchone(): continue
        lsHave = [r[1] for r in oDb.execute("PRAGMA table_info(" + quoted(sTable) + ")")]
        lsColumns = [s for s in lsWanted if s in lsHave]
        if not lsColumns: continue
        sFts = homerFts.createIndex(oDb, sTable, primaryKey(oDb, sTable), lsColumns, "", homerFts.sDefaultTokenize, "")
        homerFts.setRank(oDb, sFts, homerFts.defaultRank(lsColumns))
        homerFts.optimize(oDb, sFts)
        repaired(sRoot, sTable + ": a full-text index, " + sFts + ", on " + ", ".join(lsColumns) + ", so Filter Records offers Full-text match")


def viewColumns(oDb, sSql):
    """The tables a view's SELECT names, each with its columns, for a log line that shows what to fix."""
    lsOut = []
    for sTable in tables(oDb):
        if re.search(r'(?i)(\bFROM|\bJOIN)\s+"?' + re.escape(sTable) + r'"?\b', sSql):
            lsOut.append(sTable + " (" + ", ".join(columnNames(oDb, sTable)) + ")")
    return "; ".join(lsOut) or "none of its tables is here"


def conformViews(oDb, sRoot):
    """THE VIEWS A TEMPLATE CARRIES (8 December 2026, Jamal: "iterate through all template databases, personal and private,
    and add one or more views"). scripts\\templateViews.py names each view, says what it shows and gives its SELECT. A view
    whose SELECT changed is replaced; a view_ view no longer named is dropped; each one's description goes into defs, where
    DbDo reads what a table or view is for. A view that does not compile, or finds no rows, is left out and logged with the
    columns of its tables -- never shipped broken, and never a failed build, so the next cycle's log shows what to fix."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import templateViews
    except Exception as oError:
        log(sRoot + ": templateViews could not be read, so views are left as they are: " + str(oError))
        return
    lWanted = templateViews.viewsFor(sRoot)
    # SQLite's names ignore case, so a view renamed only in case (view_criteria_needed_for_aa became ..._AA) is the same
    # view: it is found here by its lower-case name and replaced, not created beside itself.
    dHave = {}
    for sHaveName, sHaveSql in oDb.execute("SELECT name, coalesce(sql, '') FROM sqlite_master WHERE type = 'view'").fetchall(): dHave[sHaveName.lower()] = (sHaveName, sHaveSql)
    if not lWanted:
        log("VIEWS " + sRoot + ": none defined in templateViews; its tables, for writing some: "
            + "; ".join(t + " (" + ", ".join(columnNames(oDb, t)) + ")" for t in tables(oDb) if t not in ("defs", "maps")))
    bDefs = "defs" in tables(oDb) and "descrip" in columnNames(oDb, "defs")
    lsKept, lsLeftOut = [], []
    for sName, sDescription, sSelect in lWanted:
        sCreate = "CREATE VIEW " + quoted(sName) + " AS\n" + sSelect.strip()
        tHave = dHave.get(sName.lower())
        bChanged = tHave is None or tHave[1] != sCreate
        if bChanged:
            oDb.execute("SAVEPOINT view_try")
            try:
                if tHave: oDb.execute("DROP VIEW " + quoted(tHave[0]))
                oDb.execute(sCreate)
                iRows = oDb.execute("SELECT count(*) FROM " + quoted(sName)).fetchone()[0]
                if iRows == 0 and not templateViews.keepsEmpty(sRoot, sName): raise ValueError("it finds no rows")
                oDb.execute("RELEASE view_try")
                repaired(sRoot, ("replaced the view " if tHave else "added the view ") + sName + ", " + plural(iRows, "row") + ": " + sDescription)
            except Exception as oError:
                oDb.execute("ROLLBACK TO view_try")
                oDb.execute("RELEASE view_try")
                lsLeftOut.append(sName)
                log("VIEW LEFT OUT " + sRoot + "." + sName + ": " + str(oError) + ". Its tables: " + viewColumns(oDb, sSelect))
                if tHave:
                    oDb.execute("DROP VIEW " + quoted(tHave[0]))
                    repaired(sRoot, "dropped the view " + sName + ", which no longer works: " + str(oError))
                continue
        lsKept.append(sName)
        if bDefs:
            lHave = oDb.execute("SELECT def_id, coalesce(descrip, ''), coalesce(src, ''), tbl FROM defs WHERE tbl = ? COLLATE NOCASE AND coalesce(fld, '') = '' AND coalesce(val, '') = ''", (sName,)).fetchall()
            if not (len(lHave) == 1 and lHave[0][1] == sDescription and lHave[0][2] == "templateViews" and lHave[0][3] == sName):
                oDb.execute("DELETE FROM defs WHERE tbl = ? COLLATE NOCASE AND coalesce(fld, '') = '' AND coalesce(val, '') = ''", (sName,))
                oDb.execute("INSERT INTO defs (src, tbl, descrip) VALUES ('templateViews', ?, ?)", (sName, sDescription))
                repaired(sRoot, sName + ": its description is in defs, so DbDo says what the view shows")
    lsNamed = [t[0].lower() for t in lWanted]
    for sKey in sorted(dHave):
        sName = dHave[sKey][0]
        if sKey.startswith(templateViews.ViewPrefix) and sKey not in lsNamed:
            oDb.execute("DROP VIEW " + quoted(sName))
            if bDefs: oDb.execute("DELETE FROM defs WHERE tbl = ? AND src = 'templateViews'", (sName,))
            repaired(sRoot, "dropped the view " + sName + ", which templateViews no longer names")
    if lWanted:
        log("VIEWS " + sRoot + ": " + plural(len(lsKept), "view") + " in place" + ((", " + str(len(lsLeftOut)) + " left out: " + ", ".join(lsLeftOut)) if lsLeftOut else ""))


def objectSentence(sType, sName, sTable, sSql):
    """The sentence DbDo says for one of its standard indexes or triggers, from the name DbDo gives it and its SQL."""
    sLow = sName.lower()
    sTab = sTable or "the table"
    if sType == "index":
        oCols = re.search(r"\(([^)]*)\)\s*(?:WHERE.*)?$", sSql or "", re.S | re.I)
        lCols = [c.strip().strip('"[]`').split()[0] for c in oCols.group(1).split(",")] if oCols else []
        bUnique = bool(re.match(r"\s*CREATE\s+UNIQUE", sSql or "", re.I))
        if lCols == ["prime"] and bUnique:
            return "Keeps each record of %s unique by its prime, and finds a record by it quickly." % sTab
        if sTab == "maps" and lCols[:1] in (["tbl1"], ["tbl2"]):
            return "Finds quickly the links in maps that %s a record, so Enter lists its related records at once." % ("leave" if lCols[0] == "tbl1" else "reach")
        sCols = ", ".join(lCols) if lCols else "its columns"
        if bUnique: return "Keeps %s unique in %s, and finds a record by them quickly." % (sCols, sTab)
        return "Finds and sorts the records of %s by %s quickly." % (sTab, sCols)
    if sType == "trigger":
        if sLow.endswith("_edited"): return "Sets edited to the current time whenever a record of %s changes." % sTab
        if sLow.endswith("_maps_delete"): return "When a record of %s is deleted, deletes the links in maps that name it." % sTab
        if sLow.endswith("_maps"): return "When a record of %s changes its prime, changes the links in maps that name it to match." % sTab
        for sEnd, sWhen in (("_fts_insert", "is added"), ("_fts_update", "changes"), ("_fts_delete", "is deleted")):
            if sLow.endswith(sEnd): return "Keeps the full-text index of %s current when a record %s, so Keywords stays instant." % (sTab, sWhen)
        oWhen = re.search(r"\b(BEFORE|AFTER|INSTEAD\s+OF)\s+(INSERT|UPDATE|DELETE)", sSql or "", re.I)
        if oWhen: return "Runs %s %s on %s; its SQL says what it does." % (oWhen.group(1).lower(), oWhen.group(2).lower(), sTab)
        return "Runs when records of %s change; its SQL says what it does." % sTab
    return ""


def conformObjectDescriptions(oDb, sRoot):
    """EVERY COMPONENT SAYS WHAT IT IS FOR (13 December 2026, Jamal: "Make sure that every report, script, macro, view, table,
    field, index, etc. has a place in the db for a textline single-sentence summary or description of that component").
    The place for what lives in the schema is defs: a row with tbl the object's name and fld empty, as a table's and a
    view's description already were -- SQLite keeps tables, views, indexes and triggers in one namespace, so the name
    alone says which. Here each index and trigger with no description of its own gets DbDo's sentence for it, marked
    src = checkTemplates so a sentence written by hand is never replaced, and one whose object is gone is taken out.
    Tables, views and fields with no sentence, and carried files whose opening lines say nothing, are logged for writing,
    since a sentence about the data has to come from someone who knows it."""
    if "defs" not in tables(oDb) or "descrip" not in columnNames(oDb, "defs"): return
    bSrc = "src" in columnNames(oDb, "defs")
    lObjects = oDb.execute("SELECT type, name, tbl_name, coalesce(sql, '') FROM sqlite_master WHERE type IN ('index', 'trigger') "
                           "AND sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()
    setNames = set(t[1].lower() for t in lObjects)
    iWritten = 0
    for sType, sName, sTable, sSql in lObjects:
        sWant = objectSentence(sType, sName, sTable, sSql)
        if not sWant: continue
        lHave = oDb.execute("SELECT def_id, coalesce(descrip, ''), " + ("coalesce(src, '')" if bSrc else "''") + " FROM defs WHERE tbl = ? COLLATE NOCASE "
                            "AND coalesce(fld, '') = '' AND coalesce(val, '') = ''", (sName,)).fetchall()
        if any(r[2] != "checkTemplates" and r[1].strip() for r in lHave): continue
        if len(lHave) == 1 and lHave[0][1] == sWant: continue
        oDb.execute("DELETE FROM defs WHERE tbl = ? COLLATE NOCASE AND coalesce(fld, '') = '' AND coalesce(val, '') = ''", (sName,))
        if bSrc: oDb.execute("INSERT INTO defs (src, tbl, descrip) VALUES ('checkTemplates', ?, ?)", (sName, sWant))
        else: oDb.execute("INSERT INTO defs (tbl, descrip) VALUES (?, ?)", (sName, sWant))
        iWritten += 1
    if iWritten: repaired(sRoot, plural(iWritten, "index or trigger", "indexes and triggers") + " given a sentence in defs, so DbDo can say what each is for")
    if bSrc:
        for (sGone,) in oDb.execute("SELECT tbl FROM defs WHERE src = 'checkTemplates' AND coalesce(fld, '') = ''").fetchall():
            if sGone.lower() not in setNames:
                oDb.execute("DELETE FROM defs WHERE src = 'checkTemplates' AND tbl = ? AND coalesce(fld, '') = ''", (sGone,))
                repaired(sRoot, "took out the sentence for " + sGone + ", which is gone")
    lUnsaid = []
    for (sName,) in oDb.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' "
                                "AND coalesce(sql, '') NOT LIKE 'CREATE VIRTUAL%' AND name NOT LIKE '%\\_fts\\_%' ESCAPE '\\' ORDER BY name").fetchall():
        if not oDb.execute("SELECT 1 FROM defs WHERE tbl = ? COLLATE NOCASE AND coalesce(fld, '') = '' AND coalesce(val, '') = '' AND trim(coalesce(descrip, '')) <> ''", (sName,)).fetchone():
            lUnsaid.append(sName)
        if sName.lower().startswith("view_"): continue
        for sField in columnNames(oDb, sName):
            if sField.lower() in ("look", "prime", "added", "edited", "marked", "notes", "tags", "url") or sName in ("defs", "maps", "files"): continue
            if not oDb.execute("SELECT 1 FROM defs WHERE tbl = ? COLLATE NOCASE AND fld = ? COLLATE NOCASE AND coalesce(val, '') = '' AND trim(coalesce(descrip, '')) <> ''", (sName, sField)).fetchone():
                lUnsaid.append(sName + "." + sField)
    if lUnsaid: log("DESCRIPTIONS " + sRoot + ": " + plural(len(lUnsaid), "table, view or field", "tables, views and fields") + " with no sentence in defs: " + ", ".join(lUnsaid[:60]) + (" and more" if len(lUnsaid) > 60 else ""))
    if "files" in tables(oDb):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        lSilent = []
        for sFile, sContent in oDb.execute("SELECT name, coalesce(content, '') FROM files ORDER BY name").fetchall():
            if not fileSummary(sFile, sContent): lSilent.append(sFile)
        if lSilent: log("DESCRIPTIONS " + sRoot + ": " + plural(len(lSilent), "carried file") + " whose opening lines say nothing of what it is for: " + ", ".join(lSilent))


def fileSummary(sFileName, sText):
    """Util.summaryOf in the kit, in Python: a report's description, a Description line, or the first comment's sentence."""
    lLines = (sText or "").replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff").split("\n")
    iStart = 0
    if lLines and lLines[0].strip() == "---":
        for i in range(1, min(len(lLines), 60)):
            if lLines[i].strip() == "---": iStart = i + 1; break
            oFront = re.match(r"^\s*description\s*:\s*(.+?)\s*$", lLines[i], re.I)
            if oFront: return oFront.group(1)
    sMark = r"^\s*(?://+|--+|;+|#+|'+|rem\b|::|/\*+|<!--)\s?"
    for sLine in lLines[iStart:iStart + 40]:
        oNamed = re.match(r"^\s*(?:(?://+|--+|;+|#+|'+|rem\b|::|/\*+|<!--)\s*)?description\s*[:=]\s*(.+?)\s*$", sLine, re.I)
        if oNamed: return oNamed.group(1)
    for sLine in lLines[iStart:iStart + 25]:
        if not sLine.strip() or sLine.lstrip().startswith("#!"): continue
        oComment = re.match(sMark + r"(.*?)\s*(?:\*/|-->)?\s*$", sLine, re.I)
        if not oComment: return ""
        sBody = oComment.group(1).strip()
        if re.match(r"^[\W_]*$", sBody): continue
        for sPrefix in (sFileName, os.path.splitext(sFileName)[0]):
            if sPrefix and sBody.lower().startswith(sPrefix.lower()):
                oDash = re.match(r"^\s*(?:--|-|:|\u2014|\u2013)\s*(.*)$", sBody[len(sPrefix):])
                if oDash: sBody = oDash.group(1); break
        if sBody: return sBody
    return ""


def retireIndexes(oDb, sRoot):
    """Drops the indexes the decision above retired: plain, single-column, not unique, not partial."""
    for sTable in indexTables(oDb):
        for sName, iUnique, sOrigin, iPartial, lCols in indexes(oDb, sTable):
            if iUnique or sOrigin != "c" or iPartial or len(lCols) != 1: continue
            sWhy = dRetiredIndexes.get(sRoot + "|" + sName, "")
            if not sWhy and lCols[0].lower() in lsRetiredIndexColumns and sName.lower() == ("idx_" + sTable + "_" + lCols[0]).lower():
                sWhy = "DbDo reads the table whole, and an index on " + lCols[0] + " costs a write on every change for a filter that is rare"
            if not sWhy: continue
            oDb.execute("DROP INDEX " + quoted(sName))
            repaired(sRoot, sTable + ": removed the index " + sName + ", since " + sWhy)


def retireViewsTable(oDb, sRoot, sDb):
    """THE VIEWS TABLE GOES (7 December 2026). It was retired on 4 November 2026, and DbDo drops one at a database's
    first open, after giving its rows to the .inix -- so a template carrying one was rewritten at every person's first
    open. buildBlindCreations still made it. It is dropped here when the template's .inix already has every value it
    holds; otherwise the check says which are missing, and nothing is dropped."""
    if "views" not in tables(oDb): return
    sInix = os.path.join(os.path.dirname(sDb), sRoot + ".inix")
    sText = open(sInix, encoding="utf-8-sig").read() if os.path.isfile(sInix) else ""
    dHave, sSection = {}, ""
    for sLine in sText.splitlines():
        sLine = sLine.strip()
        if sLine.startswith("[") and sLine.endswith("]"): sSection = sLine[1:-1].strip().lower(); continue
        if "=" in sLine and not sLine.startswith(";"):
            sKey, sValue = sLine.split("=", 1)
            dHave[(sSection, sKey.strip().lower())] = sValue.strip()
    lsMissing = []
    for sTbl, sFld, sVal in oDb.execute("SELECT tbl, fld, coalesce(val, '') FROM views").fetchall():
        if sVal and not dHave.get(("table:" + sTbl.lower(), sFld.lower())): lsMissing.append(sTbl + "." + sFld)
    if lsMissing:
        fail(sRoot, "the retired views table holds values its .inix lacks, so it was kept: " + ", ".join(lsMissing))
        return
    oDb.execute("DROP TABLE views")
    repaired(sRoot, "dropped the retired views table; its .inix already holds every value it kept")


def retypeImage(sRoot, sDb):
    """An image field declared other than TEXTURL is declared TEXTURL (20 December 2026: RecipeTrail's recipes had image
    TEXTLINE). Both types have SQLite's TEXT affinity, so only the declared type in the table's definition changes; no
    value is touched. The definition is edited in place, as SQLite allows for a change that keeps the affinity."""
    oDb = sqlite3.connect(sDb, isolation_level=None)
    try:
        for (sTable, sSql) in oDb.execute("SELECT name, sql FROM sqlite_master WHERE type = 'table' AND sql IS NOT NULL").fetchall():
            sNew = re.sub(r'(?i)("?image"?\s+)(TEXT[A-Z]*)\b', lambda o: o.group(1) + ("TEXTURL" if o.group(2).upper() != "TEXTURL" else o.group(2)), sSql)
            if sNew == sSql: continue
            iVersion = oDb.execute("PRAGMA schema_version").fetchone()[0]
            oDb.execute("PRAGMA writable_schema = ON")
            oDb.execute("UPDATE sqlite_master SET sql = ? WHERE type = 'table' AND name = ?", (sNew, sTable))
            oDb.execute("PRAGMA schema_version = %d" % (iVersion + 1))
            oDb.execute("PRAGMA writable_schema = OFF")
            if oDb.execute("PRAGMA integrity_check").fetchone()[0] != "ok": raise ValueError(sTable + ": the retyped definition failed the integrity check")
            repaired(sRoot, sTable + ".image is now declared TEXTURL, a picture's address")
    finally:
        oDb.close()


def repair(sRoot, sDb):
    """Every repair DbDo's conventions settle, in one transaction."""
    retypeImage(sRoot, sDb)
    oDb = sqlite3.connect(sDb, isolation_level=None)
    iBefore = len(lRepairs)
    try:
        oDb.execute("BEGIN")
        # SQLEAN_DEFINE IS LEFT ALONE (12 October 2026). Dropping the empty table was churn, not repair: the build's
        # search self-test opens RadioTrail with the SQLean bundle loaded, SQLean makes the table again, and the next
        # check dropped it again -- three times in one release cycle, each rewriting a 67 MB file. DbDo never lists it.
        for sTable in tables(oDb):
            if sTable in lSkipTables: continue
            if primeRule.putInOrder(oDb, sTable, primeRule.dMainOrders.get(sTable)):
                repaired(sRoot, sTable + ": columns put in the table's own order: " + ", ".join(r[1] for r in oDb.execute("PRAGMA table_xinfo(" + quoted(sTable) + ")")))
        for sTable in [s for s in tables(oDb) if s not in ("maps", "defs")] + [s for s in ("defs", "maps") if s in tables(oDb)]:
            if primeRule.useUnitSeparator(oDb, sTable):
                repaired(sRoot, sTable + ": look and prime now join their parts with char(31), as DbDo does, so DbDo need not rebuild it at the first open")
        for sTable in primeTables(oDb):
            primeWithoutIds(oDb, sRoot, sTable)
            mergeDuplicates(oDb, sRoot, sTable)
            if not hasUniquePrime(oDb, sTable):
                oDb.execute("CREATE UNIQUE INDEX " + quoted("idx_" + sTable + "_prime") + " ON " + quoted(sTable) + " (prime)")
                repaired(sRoot, sTable + ": added the unique prime index")
        for sTable in tables(oDb):
            lWatched = watchedColumns(oDb, sTable)
            if lWatched is None: continue
            lWanted = contentColumns(oDb, sTable, sRoot)
            lMissing = [s for s in lWanted if s not in lWatched]
            # A FIELD WATCHED THAT SHOULD NOT BE (12 October 2026): this script's first version rewrote RadioTrail's
            # trigger to watch votes, last_seen and plays, and DbDo 1.0.259 shipped that. It is undone here.
            lExtra = [s for s in lWatched if s.lower() in dUnwatched.get(sRoot + "|" + sTable, [])]
            if lMissing or lExtra:
                oDb.execute("DROP TRIGGER " + quoted("trg_" + sTable + "_edited"))
                oDb.execute(editedTrigger(sTable, primaryKey(oDb, sTable), [s for s in lWanted] + [s for s in lWatched if s not in lWanted and s not in lExtra]))
                repaired(sRoot, sTable + ": the edited trigger" + (" now also watches " + ", ".join(lMissing) if lMissing else "") + (" no longer watches " + ", ".join(lExtra) if lExtra else ""))
        seedKinds(oDb, sRoot)
        retireViewsTable(oDb, sRoot, sDb)
        retireIndexes(oDb, sRoot)
        repairIndexes(oDb, sRoot)
        conformFullText(oDb, sRoot)
        conformViews(oDb, sRoot)
        conformObjectDescriptions(oDb, sRoot)
        analyzeMissing(oDb, sRoot)
        if len(lRepairs) == iBefore:
            oDb.execute("ROLLBACK")   # nothing to repair: the file is left byte for byte as it was, so git sees no change
            return True
        oDb.execute("COMMIT")
        oDb.execute("VACUUM")
    except Exception:
        oDb.execute("ROLLBACK")
        fail(sRoot, "repair rolled back: " + traceback.format_exc().strip().splitlines()[-1])
        log(traceback.format_exc())
    finally:
        oDb.close()
    return True


# ---------------------------------------------------------------- the schema of a database kept out of git

def literal(vValue):
    """A value written as an SQL literal."""
    if vValue is None: return "NULL"
    if isinstance(vValue, (int, float)): return repr(vValue)
    if isinstance(vValue, bytes): return "X'" + vValue.hex() + "'"
    return "'" + str(vValue).replace("'", "''") + "'"


def saveSchema(sRoot, sFolder):
    """Writes <root>.schema: tables, then the rows of defs and views, then indexes and triggers (after the rows, so
    no trigger fires while they go in). Deterministic, so it changes only when the database's design does."""
    sDb = os.path.join(sFolder, sRoot + ".db")
    if not os.path.isfile(sDb): return fail(sRoot, "--schema asked for, but there is no " + sRoot + ".db to read it from")
    oDb = sqlite3.connect("file:" + sDb.replace("\\", "/") + "?mode=ro", uri=True)
    try:
        lOut = ["-- " + sRoot + ".schema -- the design of " + sRoot + ".db, written by scripts\\checkTemplates --schema.",
                "-- The database itself is built on the development machine and kept out of git. When there is none,",
                "-- fetchStations builds a new one from this file and then fetches the stations. Do not edit by hand: the",
                "-- build rewrites it from the database whenever the design changes.", ""]
        lItems = oDb.execute("SELECT type, name, tbl_name, sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY rowid").fetchall()
        # A FULL-TEXT INDEX IS ONE STATEMENT (1 December 2026, RadioTrail's stations_fts): its virtual table makes its own
        # shadow tables (_config, _content, _data, _docsize, _idx), so writing them too would make a replay fail with
        # "table already exists".
        lsVirtual = [t[1] for t in lItems if t[0] == "table" and (t[3] or "").upper().startswith("CREATE VIRTUAL TABLE")]
        lsShadow = set(v + s for v in lsVirtual for s in ("_config", "_content", "_data", "_docsize", "_idx"))
        lItems = [t for t in lItems if t[1] not in lsShadow]
        lTables = [t for t in lItems if t[0] == "table"]
        for t in lTables: lOut.append(t[3].strip() + ";")
        for sTable in [t[1] for t in lTables if t[1] in lSchemaRows]:
            lCols = [s for s, iPk, iHidden in columns(oDb, sTable) if iHidden == 0]
            for oRow in oDb.execute("SELECT " + ", ".join(quoted(c) for c in lCols) + " FROM " + quoted(sTable) + " ORDER BY rowid"):
                lOut.append("INSERT INTO " + quoted(sTable) + " (" + ", ".join(quoted(c) for c in lCols) + ") VALUES (" + ", ".join(literal(v) for v in oRow) + ");")
        for t in lItems:
            if t[0] in ("index", "view", "trigger"): lOut.append(t[3].strip() + ";")
    finally:
        oDb.close()
    sText = "\n".join(lOut) + "\n"
    sPath = os.path.join(sFolder, sRoot + ".schema")
    sOld = open(sPath, encoding="utf-8-sig").read().replace("\r\n", "\n") if os.path.isfile(sPath) else ""
    if sOld == sText:
        log(sRoot + ".schema is current")
        return True
    with open(sPath, "wb") as f: f.write(b"\xef\xbb\xbf" + sText.replace("\n", "\r\n").encode("utf-8"))
    say("Wrote " + sRoot + ".schema, the design a clean checkout builds " + sRoot + ".db from.")
    return True


# ---------------------------------------------------------------- checks

def checkDatabase(sRoot, oDb):
    """Integrity, foreign keys, maps, kinds, prime indexes and edited triggers."""
    sIntegrity = oDb.execute("PRAGMA integrity_check").fetchone()[0]
    if sIntegrity != "ok": fail(sRoot, "integrity check: " + sIntegrity)
    lForeign = oDb.execute("PRAGMA foreign_key_check").fetchall()
    if lForeign: fail(sRoot, plural(len(lForeign), "foreign-key violation") + ", first " + repr(lForeign[0]))
    lTables = tables(oDb)
    for sTable in tables(oDb):
        if sTable in lSkipTables or "marked" not in columnNames(oDb, sTable) or not primaryKey(oDb, sTable): continue
        lHave = [s for s, iPk, iHidden in columns(oDb, sTable)]
        lWant = primeRule.standardOrder(oDb, sTable, primeRule.dMainOrders.get(sTable))
        if lHave != lWant: fail(sRoot, sTable + ": the columns are not in the table's own order; --repair puts them as " + ", ".join(lWant))
    # THE OPTIONAL IMAGE FIELD (20 December 2026, Jamal: "Clearly distinguish ... the optional, image field, and the
    # standard, url field"). A picture's address is a field named image, declared TEXTURL; url stays the page about the
    # record. A picture field under another name would hide it from what DbDo does with image.
    for sTable in tables(oDb):
        for r in oDb.execute("PRAGMA table_info(" + quoted(sTable) + ")").fetchall():
            if r[1].lower() == "image" and (r[2] or "").upper() != "TEXTURL":
                fail(sRoot, sTable + ".image is declared " + (r[2] or "with no type") + "; a picture's address is TEXTURL")
            elif r[1].lower() in ("cover_url", "cover", "picture", "photo", "logo", "thumbnail", "image_url"):
                fail(sRoot, sTable + "." + r[1] + " looks like a picture's address; DbDo's name for that field is image, TEXTURL")
        # ITS TWO OPTIONAL COMPANIONS (21 December 2026): the words about the picture sit beside it, never inside it --
        # image_summary TEXTLINE, the alt text, and image_details TEXTINIX, the long description and credit as inix keys.
        dTypes = dict((r[1].lower(), (r[2] or "").upper()) for r in oDb.execute("PRAGMA table_info(" + quoted(sTable) + ")").fetchall())
        for sCompanion, sType in (("image_summary", "TEXTLINE"), ("image_details", "TEXTINIX")):
            if sCompanion not in dTypes: continue
            if "image" not in dTypes: fail(sRoot, sTable + "." + sCompanion + " has no image field to describe")
            elif dTypes[sCompanion] != sType: fail(sRoot, sTable + "." + sCompanion + " is declared " + (dTypes[sCompanion] or "with no type") + "; it should be " + sType)
    for sTable in tables(oDb):
        if primeRule.barSeparated(oDb, sTable):
            fail(sRoot, sTable + ": look or prime joins its parts with a vertical bar, so DbDo would rebuild it at the first open; --repair makes it char(31)")
    for sTable in primeTables(oDb):
        lIds = idsInPrime(oDb, sTable)
        if lIds and (sRoot + "|" + sTable) not in dIdPrimeKept:
            fail(sRoot, sTable + ": the prime holds " + ", ".join(lIds) + ", so it cannot tell whether a record is already here; --repair takes it out")
        if not hasUniquePrime(oDb, sTable): fail(sRoot, sTable + " has no unique index on prime, so a map could point at two records")
        lDup = oDb.execute("SELECT prime, count(*) FROM " + quoted(sTable) + " GROUP BY prime HAVING count(*) > 1 LIMIT 3").fetchall()
        if lDup: fail(sRoot, sTable + " has records sharing a prime, such as " + repr(lDup[0][0]))
    for sTable in lTables:
        lWatched = watchedColumns(oDb, sTable)
        if lWatched is None: continue
        lMissing = [s for s in contentColumns(oDb, sTable, sRoot) if s not in lWatched]
        if lMissing: fail(sRoot, sTable + ": editing " + ", ".join(lMissing) + " does not update edited")
        lExtra = [s for s in lWatched if s.lower() in dUnwatched.get(sRoot + "|" + sTable, [])]
        if lExtra: fail(sRoot, sTable + ": the edited trigger watches " + ", ".join(lExtra) + ", which a refresh or a play changes on every station")
    if "maps" in lTables:
        iMaps = oDb.execute("SELECT count(*) FROM maps").fetchone()[0]
        for sSide in ("1", "2"):
            for sTable, iRows in oDb.execute("SELECT tbl" + sSide + ", count(*) FROM maps GROUP BY tbl" + sSide).fetchall():
                if sTable not in lTables or "prime" not in columnNames(oDb, sTable):
                    fail(sRoot, plural(iRows, "map row") + " name the table " + repr(sTable) + ", which has no prime")
                    continue
                iBad = oDb.execute("SELECT count(*) FROM maps m WHERE m.tbl" + sSide + " = ? AND (SELECT count(*) FROM " + quoted(sTable) + " t WHERE t.prime = m.prime" + sSide + ") <> 1", (sTable,)).fetchone()[0]
                if iBad: fail(sRoot, plural(iBad, "map row") + " point" + ("s" if iBad == 1 else "") + " at no single " + sTable + " record on side " + sSide)
        if "defs" in lTables:
            lMissing = [r[0] for r in oDb.execute("SELECT DISTINCT kind FROM maps WHERE kind IS NOT NULL AND kind <> '' AND kind NOT IN (SELECT val FROM defs WHERE tbl = 'maps' AND fld = 'kind') ORDER BY kind")]
            if lMissing: fail(sRoot, "relationship kinds used but not offered in defs: " + ", ".join(lMissing))
        log(sRoot + ": " + plural(iMaps, "map row") + " checked")
    return True


def statements(sText):
    """The complete SQL statements in a file, in order, comments kept."""
    lOut, sPending = [], ""
    for sLine in sText.splitlines(True):
        sPending += sLine
        if sqlite3.complete_statement(sPending):
            if re.sub(r"--[^\n]*", "", sPending).strip(): lOut.append(sPending.strip())
            sPending = ""
    if re.sub(r"--[^\n]*", "", sPending).strip(): lOut.append(sPending.strip())
    return lOut


def checkSqlFiles(sRoot, sFolder, oDb):
    """Runs every statement of every SQL file, read-only, and expects rows from each."""
    iRun = 0
    for sFile in sorted(glob.glob(os.path.join(sFolder, "*.sql"))):
        sName = os.path.basename(sFile)
        with open(sFile, encoding="utf-8-sig") as f: lStatements = statements(f.read())
        for iIndex, sSql in enumerate(lStatements, 1):
            sWhich = sName + (" statement " + str(iIndex) if len(lStatements) > 1 else "")
            try:
                lRows = oDb.execute(sSql).fetchall()
            except Exception as oError:
                fail(sRoot, sWhich + " does not run: " + str(oError))
                continue
            iRun += 1
            log(sRoot + ": " + sWhich + " gave " + plural(len(lRows), "row"))
            if not lRows: fail(sRoot, sWhich + " runs but gives no rows on the shipped data, so a broken join could hide there")
            # A COUNT IN WORDS IS CHECKED (29 November 2026, from MyPages' post, which keeps every number a page states
            # true to its data). A search's opening comment that says how many rows it gives -- "55 rows." -- is
            # compared with what it gave; a difference is said, not failed, since shipped data can grow on purpose.
            if len(lStatements) == 1:
                sComments = " ".join(l.strip()[2:] for l in sSql.splitlines() if l.strip().startswith("--"))
                oStated = re.search(r"(?i)\b(\d[\d,]*) rows?\b", sComments)
                if oStated and int(oStated.group(1).replace(",", "")) != len(lRows):
                    say("Note: " + sRoot + "'s " + sName + " says " + oStated.group(1) + " rows in its comment but gave " + str(len(lRows)) + "; its comment needs the new number.")
    return iRun


def checkSettings(sRoot, sFolder, oDb):
    """<root>.inix: the columns each table is shown and sorted by exist, and its filter is valid."""
    sPath = os.path.join(sFolder, sRoot + ".inix")
    if not os.path.isfile(sPath): return 0
    lTables = tables(oDb)
    # ONE SECTION TO A TABLE (17 December 2026, the template audit): the retired views table's move wrote its values in
    # new sections under old headings, so BlindCreations had two [Table:apps] sections and the second's columns hid the
    # 13 October choice the first one's notes explained. A heading that comes twice is a fault to mend in the file.
    lsHeadings = [s for s, _ in readInix(sPath)]
    for sTwice in sorted({s for s in lsHeadings if lsHeadings.count(s) > 1}):
        fail(sRoot, sRoot + ".inix has the section [" + sTwice + "] " + str(lsHeadings.count(sTwice)) + " times; keep one")
    for sSection, dKeys in readInix(sPath):
        if sSection.startswith("Table:"):
            lsShown = [s for s in dKeys.get("SelectFields", "").split(",") if s.strip()]
            # Four fields is a heard row's ceiling (homer-db, "A row is heard, not seen"); more is noted, not failed.
            if len(lsShown) > 4: log(sRoot + ": " + sSection[6:].strip() + " shows " + str(len(lsShown)) + " fields, above the ceiling of 4")
        if sSection == "Database":
            sInitial = dKeys.get("InitialTable", "")
            if sInitial and sInitial not in lTables: fail(sRoot, "InitialTable " + sInitial + " is not a table")
            continue
        if not sSection.startswith("Table:"): continue
        sTable = sSection[6:].strip()
        if sTable not in lTables:
            fail(sRoot, sRoot + ".inix describes the table " + sTable + ", which is not in the database")
            continue
        lCols = columnNames(oDb, sTable)
        for sKey in ("SelectFields", "OrderFields"):
            for sItem in [s.strip() for s in dKeys.get(sKey, "").split(",") if s.strip()]:
                sCol = re.sub(r"\s+(asc|desc)$", "", sItem, flags=re.I).strip().strip('"[]').lower()
                if sCol not in lCols: fail(sRoot, sRoot + ".inix " + sTable + " " + sKey + " names " + sCol + ", which is not a column")
        sWhere = dKeys.get("WhereFilter", "").strip()
        if sWhere:
            try:
                oDb.execute("SELECT count(*) FROM " + quoted(sTable) + " WHERE " + sWhere).fetchone()
            except Exception as oError:
                fail(sRoot, sRoot + ".inix " + sTable + " WhereFilter does not run: " + str(oError))
    return 1


def checkReports(sRoot, sFolder, oDb):
    """REPORTS ARE MARKDOWN WITH HANDLEBARS TAGS (11 December 2026). Each Report-<Name>.md names a table it can run on, its
    filter, sort and group work there, its block tags are balanced, and every field it names is a column of that table.
    A report.inix still beside a template is a failure: describeFields turns them into Report files when it packs."""
    for sName in sorted(os.listdir(sFolder), key=str.lower):
        if sName.lower() == "report.inix" or sName.lower().endswith((".report.inix", ".reports.inix")):
            fail(sRoot, sName + " is still here; describeFields turns it into Report-<Name>.md files when it packs the template")
    lsFiles = sorted([n for n in os.listdir(sFolder) if n.lower().startswith("report-") and n.lower().endswith(".md")], key=str.lower)
    if not lsFiles: return 0
    # A REPORT MAY READ A VIEW (8 December 2026): a view as a document, such as WCAG's criteria by version and level.
    lTables, iReports = tables(oDb) + [r[0] for r in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'view'")], 0
    setWords = {"each", "if", "unless", "else", "with", "key", "count", "records", "groups", "today", "table", "this", "plural", "sum", "avg", "min", "max", "js", "lookup", "log",
                "eachSorted", "anchor", "headingId"}  # kit 1.467.0's appendix and heading-id helpers
    for sFile in lsFiles:
        iReports += 1
        sText = open(os.path.join(sFolder, sFile), encoding="utf-8-sig").read().replace("\r\n", "\n")
        dKeys, sBody = {}, sText
        oFront = re.match(r"---\n(.*?)\n---\n", sText, re.S)
        if oFront:
            sBody = sText[oFront.end():]
            for sLine in oFront.group(1).split("\n"):
                if ":" in sLine and not sLine.strip().startswith("#"): dKeys[sLine.split(":", 1)[0].strip().lower()] = sLine.split(":", 1)[1].strip()
        sTable = dKeys.get("table", "")
        if not sTable:
            fail(sRoot, "report " + sFile + " names no table in its front matter, so it runs on whatever table happens to be open")
            continue
        if sTable not in lTables:
            fail(sRoot, "report " + sFile + " is for the table " + sTable + ", which is not in the database")
            continue
        lCols = columnNames(oDb, sTable)
        sSql = "SELECT * FROM " + quoted(sTable)
        if dKeys.get("filter"): sSql += " WHERE " + dKeys["filter"]
        if dKeys.get("sort"): sSql += " ORDER BY " + dKeys["sort"]
        try:
            iRows = len(oDb.execute(sSql).fetchall())
            log(sRoot + ": report " + sFile + " reads " + plural(iRows, "row") + " of " + sTable)
        except Exception as oError:
            fail(sRoot, "report " + sFile + " filter or sort does not run: " + str(oError))
        sGroup = dKeys.get("group", "").lower()
        if sGroup and sGroup not in lCols: fail(sRoot, "report " + sFile + " groups by " + sGroup + ", which is not a column of " + sTable)
        sTags = re.sub(r"\{\{!--.*?--\}\}|\{\{!.*?\}\}", "", sBody, flags=re.S)
        lsOpen = []
        for oTag in re.finditer(r"\{\{([#/])([A-Za-z]+)", sTags):
            if oTag.group(1) == "#": lsOpen.append(oTag.group(2))
            elif not lsOpen or lsOpen.pop() != oTag.group(2): fail(sRoot, "report " + sFile + " closes {{/" + oTag.group(2) + "}} where it was not opened"); break
        if lsOpen: fail(sRoot, "report " + sFile + " leaves {{#" + lsOpen[-1] + "}} open")
        for oTag in re.finditer(r"\{\{(?:#if |#unless |else if )?\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}", sTags):
            sField = oTag.group(1).lower()
            if sField in setWords: continue
            if sField not in lCols: fail(sRoot, "report " + sFile + " uses {{" + oTag.group(1) + "}}, which is not a column of " + sTable)
        # The field an appendix is sorted by, and the field a heading id is made from, are columns too (13 December 2026).
        for oTag in re.finditer(r"\{\{#eachSorted\s+records\s+\"([A-Za-z_][A-Za-z0-9_]*)\"", sTags):
            if oTag.group(1).lower() not in lCols: fail(sRoot, "report " + sFile + " sorts an appendix by " + oTag.group(1) + ", which is not a column of " + sTable)
        for oTag in re.finditer(r"\{\{(?:anchor|headingId)\s+\"[^\"]*\"\s+([A-Za-z_][A-Za-z0-9_]*)\s*\}\}", sTags):
            if oTag.group(1).lower() not in lCols and oTag.group(1).lower() not in setWords: fail(sRoot, "report " + sFile + " makes a heading id from " + oTag.group(1) + ", which is not a column of " + sTable)
        for oTag in re.finditer(r"\{\{(?:plural|sum|avg|min|max) (?:records )?\"([A-Za-z_][A-Za-z0-9_]*)\"", sTags):
            if oTag.group(0).startswith("{{plural"): continue
            if oTag.group(1).lower() not in lCols: fail(sRoot, "report " + sFile + " totals " + oTag.group(1) + ", which is not a column of " + sTable)
    return iReports


def checkStoredViews(sRoot, oDb):
    """The views table: each table it describes exists, the columns it shows and sorts by exist, and its filter runs.
    These are the settings a database carries inside itself, the same ones <root>.inix holds, and were not checked
    (14 October 2026, from an audit by another AI)."""
    lTables = tables(oDb)
    if "views" not in lTables: return 0
    iRows = 0
    for sTable, sField, sValue in oDb.execute("SELECT tbl, fld, coalesce(val, '') FROM views").fetchall():
        iRows += 1
        if sTable not in lTables:
            fail(sRoot, "views describes the table " + str(sTable) + ", which is not in the database")
            continue
        if sField in ("SelectFields", "OrderFields"):
            lCols = columnNames(oDb, sTable)
            for sItem in [s.strip() for s in sValue.split(",") if s.strip()]:
                sCol = re.sub(r"\s+(asc|desc)$", "", sItem, flags=re.I).strip().strip('"[]').lower()
                if sCol not in lCols: fail(sRoot, "views " + sTable + " " + sField + " names " + sCol + ", which is not a column")
        elif sField == "WhereFilter" and sValue.strip():
            try:
                oDb.execute("SELECT count(*) FROM " + quoted(sTable) + " WHERE " + sValue).fetchone()
            except Exception as oError:
                fail(sRoot, "views " + sTable + " WhereFilter does not run: " + str(oError))
    return iRows


def readScript(sPath):
    """The table, filter and order of a .dbdo script, in either of its forms: settings (table = jobs, where = ...,
    order = ...) or dot-prompt commands (table orders, filter ..., sort ...). Comment lines and ? lines are skipped."""
    dScript = {}
    for sLine in open(sPath, encoding="utf-8-sig").read().splitlines():
        sText = sLine.strip()
        if not sText or sText[0] in ";#?": continue
        oMatch = re.match(r"(table|where|order)\s*=\s*(.*)$", sText, re.I)
        if oMatch:
            dScript[oMatch.group(1).lower()] = oMatch.group(2).strip()
            continue
        oMatch = re.match(r"(table|filter|sort)\s+(.*)$", sText, re.I)
        if oMatch: dScript[{"table": "table", "filter": "where", "sort": "order"}[oMatch.group(1).lower()]] = oMatch.group(2).strip()
    return dScript


def checkScripts(sRoot, sFolder, oDb):
    """Every .dbdo script beside the database: it names a table that exists, and its filter and order run together on
    it, as Invoke Script would run them (14 October 2026, from an audit by another AI). And every statistics or graphics
    example (8 December 2026): the table frm.showTable opens exists, and each column frm.statistics or frm.graphics
    names is a column of it, so the example runs as written."""
    iScripts = 0
    lsAll = tables(oDb) + [r[0] for r in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'view'")]
    for sPath in sorted(glob.glob(os.path.join(sFolder, "*.js"))):
        sText = open(sPath, encoding="utf-8-sig", errors="replace").read()
        oShow = re.search(r'frm\.showTable\("([^"]+)"\)', sText)
        lCalls = re.findall(r'frm\.(statistics|graphics)\("([^"]*)",\s*"([^"]*)"\)', sText)
        if not oShow or not lCalls: continue
        iScripts += 1
        sTable, sName = oShow.group(1), os.path.basename(sPath)
        if sTable not in lsAll:
            fail(sRoot, sName + " opens the table " + sTable + ", which is not in the database")
            continue
        lCols = columnNames(oDb, sTable)
        for sCall, sKind, sColumns in lCalls:
            for sColumn in [c.strip() for c in sColumns.split(",") if c.strip()]:
                if sColumn.lower() not in lCols: fail(sRoot, sName + " asks for " + sKind + " of " + sColumn + ", which is not a column of " + sTable)
        log(sRoot + ": " + sName + " checked: " + ", ".join(c[0] + " " + c[1] + " of " + c[2] for c in lCalls) + " in " + sTable)
    for sPath in sorted(glob.glob(os.path.join(sFolder, "*.dbdo"))):
        iScripts += 1
        sName = os.path.basename(sPath)
        dScript = readScript(sPath)
        sTable = dScript.get("table", "")
        if not sTable:
            fail(sRoot, sName + " names no table")
            continue
        if sTable not in tables(oDb):
            fail(sRoot, sName + " names the table " + sTable + ", which is not in the database")
            continue
        sSql = "SELECT count(*) FROM " + quoted(sTable)
        if dScript.get("where"): sSql += " WHERE " + dScript["where"]
        if dScript.get("order"): sSql += " ORDER BY " + dScript["order"]
        try:
            oDb.execute(sSql).fetchone()
        except Exception as oError:
            fail(sRoot, sName + " does not run: " + str(oError))
    return iScripts


def checkRecordNames(sRoot, oDb):
    """No record has an empty prime or look. A prime names a record, so maps point at it by its prime; a look is what
    a row says. An empty one is a record nothing can point at and nothing speaks (14 October 2026, from an audit by
    another AI)."""
    for sTable in tables(oDb):
        lCols = columnNames(oDb, sTable)
        for sCol in ("prime", "look"):
            if sCol not in lCols: continue
            iEmpty = oDb.execute("SELECT count(*) FROM " + quoted(sTable) + " WHERE " + sCol + " IS NULL OR trim(" + sCol + ") = ''").fetchone()[0]
            if iEmpty: fail(sRoot, sTable + " has " + plural(iEmpty, "record") + " with no " + sCol)


def checkTemplate(sFolder, bRepair):
    """Repairs (when asked) and checks one template folder."""
    sRoot = os.path.basename(sFolder)
    sDb = os.path.join(sFolder, sRoot + ".db")
    if not os.path.isfile(sDb):
        return fail(sRoot, "the folder holds no " + sRoot + ".db, so the installer would ship this template without its database")
    log("Template " + sRoot + ": " + sDb + ", " + "{:,}".format(os.path.getsize(sDb)) + " bytes")
    if bRepair:
        leaveWal(sRoot, sDb)
        repair(sRoot, sDb)
    lBefore = sideFiles(sDb)
    if lBefore: fail(sRoot, "a side file sits beside the database and the installer would ship it: " + ", ".join(os.path.basename(x) for x in lBefore))
    oDb = sqlite3.connect("file:" + sDb.replace("\\", "/") + "?mode=ro", uri=True)
    try:
        checkDatabase(sRoot, oDb)
        iSql = checkSqlFiles(sRoot, sFolder, oDb)
        checkSettings(sRoot, sFolder, oDb)
        iReports = checkReports(sRoot, sFolder, oDb)
        iViews = checkStoredViews(sRoot, oDb)
        iScripts = checkScripts(sRoot, sFolder, oDb)
        checkRecordNames(sRoot, oDb)
        sMode = oDb.execute("PRAGMA journal_mode").fetchone()[0].lower()
        if sMode == "wal": fail(sRoot, "the database is in WAL mode, so opening it makes side files; --repair switches it to the ordinary journal")
        for sTable in indexTables(oDb):
            for sName, lWanted in standardIndexes(oDb, sTable):
                if not covered(oDb, sTable, lWanted): fail(sRoot, sTable + ": the standard index on " + ", ".join(lWanted) + " is missing; --repair adds it")
            for sName, sReason in redundantIndexes(oDb, sTable): fail(sRoot, sTable + ": " + sName + " is redundant, because " + sReason + "; --repair removes it")
        log(sRoot + ": " + plural(iSql, "SQL statement") + " ran, " + plural(iReports, "report") + ", " + plural(iViews, "stored view setting")
            + " and " + plural(iScripts, "script") + " checked")
    finally:
        oDb.close()
    return True


def conform(sRoot, sDb, fLog):
    """A database a build script has just made, given every repair DbDo's conventions settle, before it takes its
    template's place. Returns the repairs made, each also sent to fLog, the calling script's own log function.
    WHY (1 December 2026). The 15:00 and 15:10 builds each logged the same 15 repairs to BlindCreations and BlindSkills:
    buildBlindCreations and makeBlindSkills make their databases afresh at every build, in an older column order and
    without the newer indexes, and this check then mended them. A repair that comes back every build hides a real one,
    and says nothing about whether the scripts are right. Each script now calls this as its last step, so the check
    after it finds nothing, and a REPAIR line in its log once more means something drifted."""
    global sLogPath
    iBefore = len(lRepairs)
    iErrorsBefore = len(lErrors)
    sOldLog = sLogPath
    sLogPath = ""
    try:
        repair(sRoot, sDb)
    finally:
        sLogPath = sOldLog
    lNew = lRepairs[iBefore:]
    for s in lNew: fLog("conformed to DbDo's conventions: " + s)
    for s in lErrors[iErrorsBefore:]: fLog("could not conform: " + s)
    if not lNew: fLog(sRoot + ": already in DbDo's conventions, nothing to repair")
    return lNew


def repairShared():
    """DbDo's shared lists, data\\defs.db, brought to the conventions the templates follow.
    WHY (1 December 2026). The checkDb pass of the 14:28 build found data\\defs.db, the state and country choices every
    table's fields share, still in its 4 November form: url before notes and tags, where the order of 24 November puts
    notes, tags, url; no unique index on prime, only the older constraint on its four parts; and no edited trigger, so
    editing a choice in DbDo left edited unchanged. The templates had all three fixed by repair(); this file is not in
    a template folder, so nothing reached it. It goes through the same repair(), then gains the trigger DbDo writes."""
    sDb = os.path.join(sProject, "data", "defs.db")
    if not os.path.isfile(sDb):
        log("data\\defs.db: not there, so nothing to repair")
        return True
    sRoot = "data\\defs.db"
    log(sRoot + ": " + sDb + ", " + "{:,}".format(os.path.getsize(sDb)) + " bytes")
    leaveWal(sRoot, sDb)
    repair(sRoot, sDb)
    oDb = sqlite3.connect(sDb, isolation_level=None)
    try:
        if "defs" in tables(oDb) and "edited" in columnNames(oDb, "defs") and watchedColumns(oDb, "defs") is None:
            oDb.execute("BEGIN")
            oDb.execute(editedTrigger("defs", primaryKey(oDb, "defs"), contentColumns(oDb, "defs", sRoot)))
            oDb.execute("COMMIT")
            repaired(sRoot, "defs: added the edited trigger, watching " + ", ".join(contentColumns(oDb, "defs", sRoot)))
    except Exception:
        try: oDb.execute("ROLLBACK")
        except Exception: pass
        fail(sRoot, "the edited trigger could not be added: " + traceback.format_exc().strip().splitlines()[-1])
        log(traceback.format_exc())
    finally:
        oDb.close()
    return True


def main():
    global sLogPath
    os.makedirs(os.path.join(sProject, "logs"), exist_ok=True)
    sLogPath = os.path.join(sProject, "logs", "DbDo-checkTemplates-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".log")
    log("checkTemplates.py started; " + sVersion + "; script " + os.path.abspath(__file__))
    log("Python " + sys.version.split()[0] + " at " + sys.executable + "; SQLite " + sqlite3.sqlite_version + "; " + platform.platform() + "; cwd " + os.getcwd() + "; command line " + " ".join(sys.argv))
    lArgs = sys.argv[1:]
    lUnknown = [s for s in lArgs if s.startswith("--") and s not in ("--repair", "--schema")]
    if lUnknown:
        say("Unknown option " + lUnknown[0] + ". The options are --repair and --schema <template>.")
        return 2
    bRepair = "--repair" in lArgs
    lSchema = [lArgs[i + 1] for i, s in enumerate(lArgs[:-1]) if s == "--schema"]
    if "--schema" in lArgs and not lSchema:
        say("--schema needs a template name after it, such as RadioTrail.")
        return 2
    lNames = [s for i, s in enumerate(lArgs) if not s.startswith("--") and not (i > 0 and lArgs[i - 1] == "--schema")]
    sTemplates = os.path.join(sProject, "templates")
    lFolders = sorted((s for s in glob.glob(os.path.join(sTemplates, "*")) if os.path.isdir(s)), key=lambda s: os.path.basename(s).lower())
    if lNames: lFolders = [s for s in lFolders if os.path.basename(s).lower() in [n.lower() for n in lNames]]
    log("Settings: repair=" + str(bRepair) + "; schema for " + (", ".join(lSchema) or "none") + "; templates " + ", ".join(os.path.basename(s) for s in lFolders))
    try:
        for sFolder in lFolders:
            checkTemplate(sFolder, bRepair)
            if os.path.basename(sFolder).lower() in [s.lower() for s in lSchema]: saveSchema(os.path.basename(sFolder), sFolder)
        if bRepair and not lNames: repairShared()
        # NO SIDE FILE SHIPS (15 November 2026): the installer copies templates\\* whole, and an empty RadioTrail.db-wal
        # did ship. Whatever the templates named on the command line, nothing beside any template database may remain.
        for sSide in sorted(glob.glob(os.path.join(sTemplates, "**", "*.db-*"), recursive=True)):
            if sSide.endswith(("-wal", "-shm", "-journal")): fail(os.path.basename(os.path.dirname(sSide)), "a side file would ship with the installer: " + os.path.relpath(sSide, sProject))
    except Exception as oError:
        log("CRASH: " + traceback.format_exc())
        say("checkTemplates hit an error: " + str(oError).splitlines()[0][:200] + ". Log: " + sLogPath)
        return 4
    if lRepairs: say("Template repairs: " + plural(len(lRepairs), "change") + " made; the log lists each.")
    if lErrors:
        say("Template check: " + plural(len(lErrors), "problem") + " in " + plural(len({s.split(":")[0] for s in lErrors}), "template") + ":")
        for s in lErrors[:30]: say("  " + s)
        if len(lErrors) > 30: say("  and " + str(len(lErrors) - 30) + " more in the log.")
        say("Log: " + sLogPath)
        return 1
    say("Template check: " + plural(len(lFolders), "template") + " passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
