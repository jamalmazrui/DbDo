# fetchStations.py -- fill a RadioTrail database from the Radio Browser community
# catalog and the SomaFM channel list, keeping everything the listener has written.
#
# WHAT RADIO BROWSER IS. A public, volunteer-kept directory of Internet radio
# stations, around sixty thousand of them, with a free JSON interface and no
# account. It is the backbone that Quill Radio built its catalog on, and the
# lessons from that work are applied here:
#
#   - Page the stations endpoint. Asked for everything at once it answers
#     1,000 rows and says nothing about the rest; 10,000 a page with a short
#     pause between pages brings the whole catalog in a few requests.
#   - Ask only for stations whose stream worked at the last check
#     (hidebroken=true), so the listener is not the one to find the dead ones.
#   - Key each station by its uuid, never by its stream address: thousands of
#     addresses are shared by more than one real station -- relays, network
#     feeds -- and merging on the address would fold real stations together.
#   - Identify yourself. The service asks every client for a User-Agent that
#     names the program, and may refuse one that does not.
#
# WHAT THIS SCRIPT NEVER TOUCHES: status, rating, notes and tags are the
# listener's, and a refresh leaves them exactly as they were. Everything the
# catalog knows is rewritten; everything the person wrote is kept.
#
# ONE COMMAND DOES THE WHOLE JOB. fetchStations with no arguments:
#
#   1. A clean copy from the template -- when there is none, when the copy is
#      not this template's shape, or when it holds nothing of yours yet (no
#      status set, no rating, no notes, no tags). A copy you have marked up is
#      kept and refreshed; --fresh forces a clean one. There is no migration of
#      an older copy: the structure going forward is the template's.
#   2. The catalog: every working Radio Browser station, and SomaFM's channels.
#   3. What each station says about itself: its stream's headers and its home
#      page, forty stations at a time. Every station, which takes an hour or
#      two for sixty thousand; stop it at any time, and the next run carries
#      on where it stopped, because each station is marked when it has been
#      asked.
#   4. What the record says: for a station with a broadcast call sign in its
#      name -- KIRO, WNYC, CBC -- the Wikipedia article's infobox, which is
#      kept from the licence: call sign, frequency, city of licence, owner,
#      format, first air date, and the article's opening paragraph. Only
#      taken when the article's own call sign appears in the station's name,
#      so a near miss is left empty rather than filled wrong.
#
# WHERE EACH THING GOES. A fact most stations have is a column: call sign,
# frequency, city, owner, format, wikipedia. Words that vary a lot -- the
# catalog's tags, a stream's genre words, a page's keywords, the article's
# format -- go to tags, one per line, so Filter Records and Keywords find any
# of them. Prose -- what the station or its article says in sentences -- goes
# to description, and the article's History section to history (1 December 2026;
# it went to notes before). Neither tags nor description is ever emptied: lines
# are added, and a line you wrote stays. notes, status and rating are yours alone.
#
#   fetchStations                       everything the check finds wanting, then the networks:
#                                       the best catalog, the one DbDo's installer ships
#   fetchStations --country "United States"   the catalog for one country only
#   fetchStations --limit 2000          the 2,000 most voted, for a taste
#   fetchStations --catalog-only        steps 1 and 2, no asking
#   fetchStations --enrich-only         step 3 only, on what is there
#   fetchStations --official-only       step 4 only, on what is there
#   fetchStations --sources-only        iHeartRadio's United States stations only (also monthly in the usual run)
#   fetchStations --world               BlindRadio's networks, IPRD and Wikidata streams for English-speaking
#                                       countries, now (also monthly in the usual run; see World sources below)
#   fetchStations --world-due           the same, when the last reading is over thirty days old (the build runs this)
#   fetchStations --english-only        take out every station not in English (the build runs this on the template;
#                                       see English only in the shipped template below)
#   fetchStations --restore-due         once, in the template: put back the English stations the first sweep took out,
#                                       from the template at commit e3fb786 in git history (the build runs this)
#   fetchStations --clean               repairs alone: wrong article matches, leaked markup, duplicate
#                                       rows; for the shipped template, nobody's own stations or plays
#   fetchStations --affiliations        the networks each matched article names
#                                       (Seahawks Radio Network, ESPN Radio), as tags, and the
#                                       name it uses on the air (Seattle Sports 710)
#   fetchStations --brands-due          the same, with each station's on-air branding, when last read over thirty
#                                       days ago (the build runs this)
#   fetchStations --no-official         skip step 4
#   fetchStations --twins               merge a dead stream into its live twin: same name, same home page
#   fetchStations --twins-due           the same, when the last check is over thirty days old (the build runs this)
#   fetchStations --history             each station's history from Wikipedia and Wikidata, until every article is kept
#   fetchStations --history-due         the same, for at most five minutes of asking (the build runs this)
#   fetchStations --report              the quality report alone, nothing fetched
#   fetchStations --force               every step, whatever the check says
#   fetchStations --import              add the stations in every playlist -- .m3u,
#                                       .m3u8 or .pls -- in Downloads, Documents and
#                                       Desktop, as your own, source "mine", to YOUR
#                                       copy, never the shipped template; a station
#                                       already there is left alone
#   fetchStations --import list.m3u     the same, from one playlist
#   fetchStations --import C:\Folder    the same, from every playlist in a folder
#
# STATIONS THE CATALOG HAS DROPPED. After a full catalog fetch, a Radio Browser
# station that was not in it any more -- its stream failed the directory's
# checks, or it was removed -- is marked dead, unless you had already set its
# status yourself. It stays in the table, so a favorite that went quiet is
# still yours to see and to try; Filter Records on status shows the dead ones.
#
# THE CHECK COMES FIRST. Before anything is fetched, the copy is measured
# against what it is for -- comprehensive: the whole catalog, fetched within a
# week; consistent: every row playable, no litter in genre, no duplicates
# hiding; coherent: the parts of a record agreeing; and how many stations have
# been asked and looked up -- and the report is said. Then only what is
# missing is fetched. A complete copy is left alone.
#   fetchStations --again               ask again the stations already asked
#   fetchStations --fresh               a clean copy even if yours holds notes
#   fetchStations path\to\other.db      another database instead of the copy
#   fetchStations --source somafm       only SomaFM in step 2
#
# WHAT A STATION SAYS ABOUT ITSELF. The catalog knows a station's name, its
# tags and where it is, and that is all: "Official home of the Seattle
# Seahawks" is in no catalog field. It is in two places the station itself
# publishes. A stream's first reply carries ICY headers -- icy-name,
# icy-description, icy-genre, icy-url -- and that description is usually the
# station's slogan. And the station's home page has a title and a meta
# description. --enrich reads both, twenty stations at a time, three seconds
# each, and files what it finds: the slogan into slogan, the rest into
# description, any new genre words into genre. Then Keywords finds "Seahawks".
# Each station is probed once; probed holds the date, and --enrich --again
# repeats the ones already done.
#
# WHERE THE SERVERS COME FROM. Radio Browser publishes its mirrors through DNS:
# all.api.radio-browser.info resolves to every mirror's address, and each
# address resolves back to a real host name, which TLS needs. The script asks
# DNS, shuffles what it gets so no one mirror carries everyone, and falls
# over to the next on an error -- the project's own documented recipe, and
# the one Quill Radio follows. A short list of known mirrors is the fallback
# when DNS gives nothing.
#
# SOMAFM is forty-six listener-supported channels with a published channel
# list at somafm.com/channels.json. Each channel offers playlists by format
# and quality; the best mp3 is taken, and its .pls resolved to the stream it
# names, as Quill Radio does. SomaFM channels carry no Radio Browser uuid and
# are keyed as somafm:<channel id>, so the two sources never collide.
#
# The log is %LOCALAPPDATA%\DbDo\logs\RadioTrail-fetch-<date>-<time>.log, where
# DbDo's own logs go: everything it did, every request, every count.
import datetime, html, json, os, random, re, socket, sqlite3, sys, threading, time, urllib.error, urllib.parse, urllib.request

sAgent = "RadioTrail/1.0 (DbDo; https://github.com/JamalMazrui/DbDo)"
lsCatalogServers = ["https://de1.api.radio-browser.info", "https://fi1.api.radio-browser.info",
               "https://nl1.api.radio-browser.info", "https://at1.api.radio-browser.info"]
sAllHosts = "all.api.radio-browser.info"
sSomaChannels = "https://somafm.com/channels.json"
lsSomaFormats = ["mp3", "aac", "aacp"]
lsSomaQuality = ["highest", "high", "low"]
iProbeThreads = 40
iProbeSeconds = 4
sWikiApi = "https://en.wikipedia.org/w/api.php"
# ONE REQUEST A SECOND, ONE THREAD. Wikipedia asks exactly that of a script,
# and refuses one that does more: on 5 October 2026 six threads were answered
# for the first thousand stations and silently refused for the next six
# thousand, which read as "no safe match" when it was "go away". A refusal is
# now told apart from a miss, waited out, and the station left for next time.
iWikiThreads = 1
dWikiPause = 1.0
lsCallSignCountries = ("US", "CA")
reCallSign = re.compile(r"\b([KWC][A-Z]{2,3})(?:[- ]?(AM|FM))?\b")


# THE TRAIL CONVENTIONS, KEPT BY EVERY RUN (9 October 2026). The kit's checkDb found RadioTrail without the triggers
# every other Trail has: editing or deleting a station left its map links pointing at nothing, and "edited" changed
# only when DbDo itself made the edit. This adds whatever is missing -- the unique prime indexes of defs and maps,
# an edited trigger for each table, and the map-link triggers of stations and defs -- in the form BookTrail uses,
# and changes nothing that is already there, so a listener's own copy gains them at its next refresh.
lsAutomatic = ["votes", "clicks", "trend", "last_check", "last_seen", "probed", "plays", "last_played"]


def quotedName(s): return '"' + s.replace('"', '""') + '"'


def tableItems(c, sTable):
    """The column definitions and table constraints of a table's CREATE statement, split at the top level."""
    sCreate = c.execute("select sql from sqlite_master where type='table' and name=?", (sTable,)).fetchone()[0]
    iOpen, iClose = sCreate.index("("), sCreate.rindex(")")
    lsItems, sItem, iDepth, cQuote = [], "", 0, ""
    for sChar in sCreate[iOpen + 1:iClose]:
        if cQuote:
            if sChar == cQuote: cQuote = ""
        elif sChar in "'\"": cQuote = sChar
        elif sChar == "(": iDepth += 1
        elif sChar == ")": iDepth -= 1
        if sChar == "," and iDepth == 0 and not cQuote: lsItems.append(sItem.strip()); sItem = ""
        else: sItem += sChar
    if sItem.strip(): lsItems.append(sItem.strip())
    return lsItems


def columnOfItem(s): return s.split()[0].strip('"[]`') if s.split() else ""


def rebuildTable(c, sTable, lsItems, lsSkipSql=()):
    """Remakes a table from new column definitions: its rows copied by column name (stored columns only; generated ones
    compute themselves), its indexes and triggers made again, except any whose SQL is in lsSkipSql. Inside the caller's
    transaction when one is open, else in its own, so a failure leaves the database as it was."""
    lInfo = list(c.execute("pragma table_xinfo(%s)" % quotedName(sTable)))
    lsNewColumns = [columnOfItem(s) for s in lsItems]
    lsCopy = [r[1] for r in lInfo if r[6] == 0 and r[1] in lsNewColumns]
    # KEPT THROUGH A REBUILD (24 November 2026, from the sqlite-utils documentation: its transform once lost a table's
    # STRICT mode and renumbered a rowid table). The words after the column list -- STRICT, WITHOUT ROWID -- are kept,
    # and a table with no INTEGER PRIMARY KEY of its own keeps each row's rowid, which a map or a person may know it by.
    sOldSql = c.execute("select sql from sqlite_master where type='table' and name=?", (sTable,)).fetchone()[0] or ""
    sOptions = sOldSql[sOldSql.rfind(")") + 1:].strip() if ")" in sOldSql else ""
    lPk = [r for r in lInfo if r[5]]
    bRowid = "without rowid" not in sOptions.lower() and not (len(lPk) == 1 and (lPk[0][2] or "").strip().upper() == "INTEGER")
    lsKeep = [r[0] for r in c.execute("select sql from sqlite_master where tbl_name=? and type in ('index', 'trigger') and sql is not null", (sTable,))
              if r[0] not in lsSkipSql]
    sTemp = sTable + "__rebuilt"
    sList = ", ".join(quotedName(s) for s in lsCopy)
    sInto = ("rowid, " if bRowid else "") + sList
    sFrom = ("rowid, " if bRowid else "") + sList
    bOwn = not c.in_transaction
    # LEGACY RENAME FOR THE SWAP: another table's trigger may name this one, which does not exist between the drop and
    # the rename, and a modern rename would refuse a schema with such a reference. The legacy rename leaves triggers
    # and views alone, as SQLite's own twelve-step procedure for remaking a table advises.
    iLegacy = c.execute("pragma legacy_alter_table").fetchone()[0]
    c.execute("pragma legacy_alter_table = on")
    if bOwn: c.execute("begin")
    try:
        c.execute("create table %s (%s)%s" % (quotedName(sTemp), ", ".join(lsItems), (" " + sOptions) if sOptions else ""))
        c.execute("insert into %s (%s) select %s from %s" % (quotedName(sTemp), sInto, sFrom, quotedName(sTable)))
        iBefore = c.execute("select count(*) from %s" % quotedName(sTable)).fetchone()[0]
        iAfter = c.execute("select count(*) from %s" % quotedName(sTemp)).fetchone()[0]
        if iBefore != iAfter: raise RuntimeError("copied %d of %d rows of %s" % (iAfter, iBefore, sTable))
        c.execute("drop table %s" % quotedName(sTable))
        c.execute("alter table %s rename to %s" % (quotedName(sTemp), quotedName(sTable)))
        for sSql in lsKeep: c.execute(sSql)
        if bOwn: c.execute("commit")
    except Exception:
        if bOwn: c.execute("rollback")
        raise
    finally:
        c.execute("pragma legacy_alter_table = %d" % (1 if iLegacy else 0))


# THE TABLE'S OWN ORDER (24 November 2026, Jamal's ruling). Every table of a template is built in one physical order:
# the own id, added and edited; the main fields in the order a person enters them; then notes, tags, url, look, prime
# and marked. DbDo lists columns in that order -- Show Columns, Order Records, Filter Records, record forms -- so a
# list reads the way the table is built. A table that grew a field later had it at the end, after marked; this puts it
# back among the main fields.
lsStandardLead = ["added", "edited", "observed", "method"]
lsStandardTrail = ["notes", "tags", "url", "look", "prime", "marked"]
# The stations' main fields in the order a listener enters or reads them: who the station is, where, how to hear it,
# the listener's own judgment, then what the catalogs and probes keep up to date.
lsStationOrder = ["name", "call_sign", "frequency", "slogan", "genre", "format", "country", "state", "city", "countrycode",
                  "language", "languagecode", "owner", "stream_url", "playlist_url", "homepage", "wikipedia", "codec", "bitrate", "hls",
                  "status", "rating", "description", "history", "profile", "source", "source_id", "votes", "clicks", "trend", "last_check",
                  "last_seen", "probed", "plays", "last_played"]


# Main-field orders by table name, for the tables every template shares and for RadioTrail's own: a pick-list row reads
# table, field, value, its place in the list and what it means; a link reads as a sentence, record one, kind, record two.
dMainOrders = {
    "defs": ["tbl", "fld", "val", "ordinal", "descrip", "pattern", "src"],
    "maps": ["tbl1", "prime1", "kind", "tbl2", "prime2"],
    "stations": lsStationOrder,
}


def standardOrder(c, sTable, lsMainOrder=None):
    """The column order a table should have: its key, then lsStandardLead, then the main fields -- in lsMainOrder where it
    names them, the rest after in their present order -- then lsStandardTrail."""
    lInfo = list(c.execute("pragma table_xinfo(%s)" % quotedName(sTable)))
    lsNames = [r[1] for r in lInfo]
    lsKey = [r[1] for r in lInfo if r[5]]
    lsLead = [s for s in lsStandardLead if s in lsNames]
    lsTrail = [s for s in lsStandardTrail if s in lsNames]
    lsMain = [s for s in lsNames if s not in lsKey and s not in lsLead and s not in lsTrail]
    if lsMainOrder:
        lsMain = [s for s in lsMainOrder if s in lsMain] + [s for s in lsMain if s not in lsMainOrder]
    return lsKey + lsLead + lsMain + lsTrail


def putInOrder(c, sTable, lsMainOrder=None):
    """Rebuilds a table in standardOrder when its columns are in any other; 1 when it did, 0 when the order was right.
    Only a table of DbDo's shape -- an integer key and a marked column -- is touched."""
    lsNames = [r[1] for r in c.execute("pragma table_xinfo(%s)" % quotedName(sTable))]
    if "marked" not in lsNames or not any(r[5] for r in c.execute("pragma table_info(%s)" % quotedName(sTable))): return 0
    lsWant = standardOrder(c, sTable, lsMainOrder)
    if lsWant == lsNames: return 0
    lsItems = tableItems(c, sTable)
    dItem = {columnOfItem(s): s for s in lsItems if columnOfItem(s) in lsNames}
    lsConstraints = [s for s in lsItems if columnOfItem(s) not in lsNames]
    rebuildTable(c, sTable, [dItem[s] for s in lsWant] + lsConstraints)
    return 1


# markedLast, which put marked last in stations (10 October 2026), is now part of putInOrder above.


# ---------------------------------------------------------------- NO ID IN A PRIME
# NO ID IN A PRIME (24 November 2026, Jamal's ruling). A record's prime is what tells whether it is already in a table:
# Merge Database, Update and the map links all match records by it, across databases. An id is no help there -- the
# table's own id, or a source's id such as Radio Browser's station uuid, is different for every record, so a prime
# holding one is always unique and never finds the record already here; and a link's id is this database's number for
# another record, which another database numbers differently. RadioTrail's stations were primed on name, stream_url
# and source_id, so the same station listed by Radio Browser and by iHeartRadio was two records. The prime is now name
# and stream_url. These helpers are shared: scripts\checkTemplates imports them for the other templates, so one rule
# and one rebuild serve every template and every listener's copy.

def isIdColumn(sName):
    """An id column: id itself, or a name ending in _id."""
    s = (sName or "").lower()
    return s == "id" or s.endswith("_id")


def primeItem(c, sTable):
    """The prime column's definition in the table's CREATE statement, or ''."""
    for s in tableItems(c, sTable):
        if columnOfItem(s).lower() == "prime": return s
    return ""


def primeFieldsOf(c, sTable):
    """The fields a table's generated prime is built from, in order."""
    sItem = primeItem(c, sTable)
    return [m.group(1) or m.group(2) for m in re.finditer(r'CAST\(\s*(?:"([^"]+)"|([A-Za-z_][A-Za-z0-9_]*))\s+AS\s+TEXT\s*\)', sItem, re.I)]


def primeIndexSql(c, sTable):
    """The SQL of every index on exactly the prime column."""
    lsOut = []
    for oIndex in c.execute("pragma index_list(%s)" % quotedName(sTable)).fetchall():
        if [r[2] for r in c.execute("pragma index_info(%s)" % quotedName(oIndex[1]))] == ["prime"]:
            oSql = c.execute("select sql from sqlite_master where type='index' and name=?", (oIndex[1],)).fetchone()
            if oSql and oSql[0]: lsOut.append(oSql[0])
    return lsOut


def setPrimeFields(c, sTable, lsFields):
    """Rebuilds a table with its prime made of lsFields, in the separator its prime already used, and moves every map
    link from a record's old prime to its new one. Any index on prime is left off, since records may now share a prime:
    the caller merges them (mergeSamePrime) and then makes the unique index. Returns how many records' primes changed."""
    sItem = primeItem(c, sTable)
    if not sItem: return 0
    sSep = "||char(31)||" if "char(31)" in sItem.replace(" ", "").lower() else "||'|'||"
    sExpr = sSep.join("coalesce(CAST(%s AS TEXT),'')" % quotedName(s) for s in lsFields)
    sNewItem = '"prime" TEXT GENERATED ALWAYS AS (%s) STORED' % sExpr
    sPk = next((r[1] for r in c.execute("pragma table_info(%s)" % quotedName(sTable)) if r[5]), "")
    if not sPk: raise RuntimeError(sTable + " has no integer key, so its links cannot follow a new prime")
    dOld = dict(c.execute("select %s, prime from %s" % (quotedName(sPk), quotedName(sTable))))
    lsItems = [sNewItem if s == sItem else s for s in tableItems(c, sTable)]
    rebuildTable(c, sTable, lsItems, primeIndexSql(c, sTable))
    return followLinks(c, sTable, sPk, dOld)


def followLinks(c, sTable, sPk, dOld):
    """Moves every map link from a record's old prime (dOld, by integer key) to its prime now. Returns how many records'
    primes changed."""
    lPairs = [(dOld.get(iId), sNew) for iId, sNew in c.execute("select %s, prime from %s" % (quotedName(sPk), quotedName(sTable)))
              if dOld.get(iId) is not None and dOld.get(iId) != sNew]
    if lPairs and sTable != "maps" and c.execute("select 1 from sqlite_master where type='table' and name='maps'").fetchone():
        c.execute("create temp table if not exists prime_moves (old_prime text primary key, new_prime text)")
        c.execute("delete from prime_moves")
        c.executemany("insert or replace into prime_moves values (?, ?)", lPairs)
        for sSide in ("1", "2"):
            # OR IGNORE: two old primes may now be one, and a link already there is not made twice; the leftover row
            # still names the old prime and goes below.
            c.execute("update or ignore maps set prime%s = (select new_prime from prime_moves where old_prime = maps.prime%s) "
                      "where tbl%s = ? and prime%s in (select old_prime from prime_moves)" % (sSide, sSide, sSide, sSide), (sTable,))
            c.execute("delete from maps where tbl%s = ? and prime%s in (select old_prime from prime_moves) "
                      "and prime%s not in (select prime from %s)" % (sSide, sSide, sSide, quotedName(sTable)), (sTable,))
        c.execute("drop table prime_moves")
    return len(lPairs)


# THE UNIT SEPARATOR AT BUILD TIME (24 November 2026). DbDo joins the parts of look and prime with char(31), the unit
# separator, and converts a table still joined with a vertical bar the first time it opens one (migratePartSeparator).
# A template built with bars was therefore rebuilt on a person's machine at its first open: RadioTrail's 52,440 stations
# took two seconds, and the copy no longer matched the fingerprint of the template it was seeded from, so a later
# template could never replace it as untouched. The same conversion is made here, once, at build time. It changes only
# the separator, by text, so a table's own fields -- a contact pattern's prime included -- are kept exactly.
reBarInPrime = re.compile(r"\|\|\s*'\|'\s*\|\|")
reBarInLook = re.compile(r"' \| '")


def barSeparated(c, sTable):
    """Whether a table's look or prime still joins its parts with a vertical bar."""
    for s in tableItems(c, sTable):
        sName = columnOfItem(s).lower()
        if sName == "prime" and reBarInPrime.search(s): return True
        if sName == "look" and reBarInLook.search(s): return True
    return False


def useUnitSeparator(c, sTable):
    """Rebuilds a table whose look or prime is joined with a vertical bar so both use char(31), as DbDo does, and moves
    every map link to the new primes. maps and defs are converted last by the caller, since links name other tables'
    primes. Returns 1 when the table was converted, else 0."""
    if not barSeparated(c, sTable): return 0
    lsItems = []
    for s in tableItems(c, sTable):
        sName = columnOfItem(s).lower()
        if sName == "prime": s = reBarInPrime.sub("||char(31)||", s)
        elif sName == "look": s = reBarInLook.sub("char(31)", s)
        lsItems.append(s)
    sPk = next((r[1] for r in c.execute("pragma table_info(%s)" % quotedName(sTable)) if r[5]), "")
    dOld = dict(c.execute("select %s, prime from %s" % (quotedName(sPk), quotedName(sTable)))) if sPk and primeItem(c, sTable) else {}
    rebuildTable(c, sTable, lsItems)
    if dOld: followLinks(c, sTable, sPk, dOld)
    return 1


def unitSeparatorEverywhere(c):
    """useUnitSeparator on every table, the linked tables first and maps and defs last. Returns how many were converted."""
    lsTables = [r[0] for r in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite%' order by name")]
    lsTables = [s for s in lsTables if s not in ("maps", "defs")] + [s for s in ("defs", "maps") if s in lsTables]
    return sum(useUnitSeparator(c, s) for s in lsTables)
    return len(lPairs)


def mergeSamePrime(c, sTable, lsColumns):
    """Merges the records that share a prime into the first of them (lowest id): it takes any field it lacks from the
    others and gains their notes and tags lines; the others go. Their links are the first's already, since a map names a
    prime. Returns [(prime, [ids])] for each group merged."""
    sPk = next((r[1] for r in c.execute("pragma table_info(%s)" % quotedName(sTable)) if r[5]), "")
    if not sPk: return []
    lGroups = c.execute("select prime, group_concat(%s) from %s where prime is not null group by prime having count(*) > 1"
                        % (quotedName(sPk), quotedName(sTable))).fetchall()
    if not lGroups: return []
    lsCols = [s for s in lsColumns if s != sPk]
    sSelect = "select %s from %s where %s = ?" % (", ".join(quotedName(s) for s in lsCols), quotedName(sTable), quotedName(sPk))
    oDelete = c.execute("select name, sql from sqlite_master where type='trigger' and name=?", ("trg_" + sTable + "_maps_delete",)).fetchone()
    if oDelete: c.execute("drop trigger %s" % quotedName(oDelete[0]))   # deleting a duplicate must not delete the links the keeper shares
    lMerged = []
    try:
        for sPrime, sIds in lGroups:
            lIds = sorted(int(s) for s in str(sIds).split(","))
            dKeep = dict(zip(lsCols, c.execute(sSelect, (lIds[0],)).fetchone()))
            for iOther in lIds[1:]:
                dOther = dict(zip(lsCols, c.execute(sSelect, (iOther,)).fetchone()))
                for sCol in lsCols:
                    vKeep, vOther = dKeep[sCol], dOther[sCol]
                    if vOther in (None, ""): continue
                    if sCol.lower() in ("notes", "tags") and vKeep not in (None, ""):
                        lsLines = str(vKeep).splitlines()
                        dKeep[sCol] = "\n".join(lsLines + [s for s in str(vOther).splitlines() if s not in lsLines])
                    elif vKeep in (None, ""):
                        dKeep[sCol] = vOther
                c.execute("delete from %s where %s = ?" % (quotedName(sTable), quotedName(sPk)), (iOther,))
            c.execute("update %s set %s where %s = ?" % (quotedName(sTable), ", ".join(quotedName(s) + " = ?" for s in lsCols), quotedName(sPk)),
                      [dKeep[s] for s in lsCols] + [lIds[0]])
            lMerged.append((sPrime, lIds))
    finally:
        if oDelete: c.execute(oDelete[1])
    return lMerged


def storedColumns(c, sTable):
    """Every stored column of a table: the ones a merge carries, generated ones left out."""
    return [r[1] for r in c.execute("pragma table_xinfo(%s)" % quotedName(sTable)) if r[6] == 0]


def primeWithoutIds(c, sTable="stations"):
    """Takes every id out of a table's prime, merges the records that then share one, and makes the unique prime index.
    A listener's own copy is backed up first, beside it, since records may merge. Returns how many changes were made."""
    lsFields = primeFieldsOf(c, sTable)
    lsKeep = [s for s in lsFields if not isIdColumn(s)]
    if not lsFields or lsKeep == lsFields or not lsKeep: return 0
    if c.in_transaction: c.commit()
    sDb = c.execute("pragma database_list").fetchone()[2]
    if sDb and os.path.normcase(os.path.abspath(sDb)) != os.path.normcase(os.path.abspath(templatePath())):
        import shutil
        sBackup = os.path.join(os.path.dirname(sDb), "RadioTrail-before-prime-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".db")
        c.commit()
        try: c.execute("pragma wal_checkpoint(TRUNCATE)")
        except Exception: pass
        shutil.copy2(sDb, sBackup)
        print("Your copy was saved as " + os.path.basename(sBackup) + " before its stations were matched by name and stream address alone.")
    c.execute("begin")
    try:
        iChanged = setPrimeFields(c, sTable, lsKeep)
        lMerged = mergeSamePrime(c, sTable, storedColumns(c, sTable))
        c.execute("create unique index if not exists %s on %s (prime)" % (quotedName("idx_" + sTable + "_prime"), quotedName(sTable)))
        c.execute("commit")
    except Exception:
        c.execute("rollback")
        raise
    iRecords = sum(len(l) - 1 for _, l in lMerged)
    print("The %s prime is now %s, without %s; %d %s matched as one, the first of each keeping the others' details."
          % (sTable, ", ".join(lsKeep), ", ".join(s for s in lsFields if isIdColumn(s)), iRecords, "record was" if iRecords == 1 else "records were"))
    return 1 + len(lMerged)


dUsStates = {"AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
    "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii",
    "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
    "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey",
    "NM": "New Mexico", "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma",
    "OR": "Oregon", "PA": "Pennsylvania", "PR": "Puerto Rico", "RI": "Rhode Island", "SC": "South Carolina",
    "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia",
    "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming"}


def usState(sState):
    """A United States station's state field as (state, city): the state's full name, and any town written before it.
    "WA" gives Washington; "Tacoma WA" gives Washington and Tacoma; "Seattle, Washington" gives Washington and Seattle.
    A value with no state in it comes back as it was, with no town."""
    sState = (sState or "").strip()
    dNames = {v.lower(): v for v in dUsStates.values()}
    if sState.upper() in dUsStates: return dUsStates[sState.upper()], ""
    if sState.lower() in dNames: return dNames[sState.lower()], ""
    lsWords = re.split(r"[\s,]+", sState.strip(" ,."))
    for iTake in (3, 2, 1):
        if len(lsWords) <= iTake: continue
        sTail = " ".join(lsWords[-iTake:])
        sFound = dNames.get(sTail.lower()) or (dUsStates.get(sTail.upper()) if iTake == 1 else None)
        if sFound: return sFound, " ".join(lsWords[:-iTake]).strip(" ,.")
    return sState, ""


def normalizeUsStates(c):
    """US STATES SPELLED ONE WAY (27 November 2026, from a tester's report). A tester could not list Seattle's stations
    with the Fields filter: Radio Browser's state field held WA, Washington, Tacoma WA and Seattle Washington for the same
    state. A United States station's state is now the full name, and a town written in it moves to city when city is
    empty, so state Washington, or city Seattle, finds them. Run on every build by --conventions; it changes a row once."""
    if not c.execute("select 1 from sqlite_master where type='table' and name='stations'").fetchone(): return 0
    lsCols = [r[1] for r in c.execute("pragma table_info(stations)")]
    if not all(x in lsCols for x in ("state", "city", "countrycode")): return 0
    iChanged = 0
    for iId, sState, sCity in c.execute("select rowid, state, city from stations where countrycode = 'US' and coalesce(state, '') <> ''").fetchall():
        sNew, sTown = usState(sState)
        sNewCity = sCity if (sCity or "").strip() else sTown
        if sNew != sState or (sNewCity or "") != (sCity or ""):
            c.execute("update stations set state = ?, city = ? where rowid = ?", (sNew, sNewCity or "", iId))
            iChanged += 1
    c.commit()
    return iChanged


# GARBLED TEXT (1 December 2026). A stream's ICY headers are usually UTF-8, but Python reads every HTTP header as
# Latin-1, so a Russian description arrived as "Ð¾Ð½Ð»Ð°Ð¹Ð½" instead of "онлайн" -- 998 values in the catalog. A value is
# turned back only when its Latin-1 bytes are valid UTF-8 and the result has fewer of the telltale characters, so text
# that really is Latin-1, such as "Café", is left alone.
reGarbled = re.compile("[\u00c2-\u00f4][\u0080-\u00bf]")

def repairedRun(sRun):
    """One stretch of characters with UTF-8 read as Latin-1 (or Windows-1252) turned back, or unchanged."""
    if not reGarbled.search(sRun): return sRun
    for sCodec in ("latin-1", "cp1252"):
        try: sFixed = sRun.encode(sCodec).decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError): continue
        if len(reGarbled.findall(sFixed)) < len(reGarbled.findall(sRun)): return sFixed
    return sRun

def repairedText(sValue):
    """sValue with its garbled stretches turned back. A value can hold a garbled paragraph from a stream's headers beside
    a sound one from the station's page, so each stretch of Latin-1-range characters is mended on its own."""
    if not sValue or not reGarbled.search(sValue): return sValue
    return re.sub("[\\u0000-\\u00ff\\u0152\\u0153\\u0160\\u0161\\u0178\\u017d\\u017e\\u0192\\u02c6\\u02dc\\u2013-\\u203a\\u20ac\\u2122]+", lambda m: repairedRun(m.group(0)), sValue)

lsRepairedFields = ["name", "slogan", "genre", "description", "notes", "tags", "city", "owner", "format"]
# The full-text index on stations (1 December 2026): what a station is called, says, plays and where it is, plus the
# listener's notes and tags; not addresses, codecs or counts.
lsFtsFields = ["name", "call_sign", "slogan", "genre", "format", "country", "state", "city", "language", "owner", "description", "history", "notes", "tags"]

dDatabaseFacts = {
    "license": "Public domain (Radio Browser), CC0 (Wikidata), MIT (BlindRadio network list, IPRD); the MIT notices are in credits.md",
    "source": "Radio Browser, SomaFM, iHeartRadio, BlindRadio's network list, IPRD and Wikidata",
    "sourceUrl": "https://www.radio-browser.info/",
}

def profileFact(sLabel, sField):
    """One line of profile's fact list, or nothing when the field is blank."""
    return "coalesce('- %s: ' || nullif(trim(CAST(\"%s\" AS TEXT)), '') || char(10), '')" % (sLabel, sField)

sProfileExpr = (
    "'# ' || coalesce(nullif(trim(CAST(\"name\" AS TEXT)), ''), 'Station') || char(10) || char(10) || "
    "coalesce(nullif(nullif(trim(CAST(\"slogan\" AS TEXT)), ''), trim(CAST(\"name\" AS TEXT))) || char(10) || char(10), '') || "
    "coalesce(nullif(" + " || ".join(profileFact(sLabel, sField) for sLabel, sField in (
        ("Genre", "genre"), ("Format", "format"), ("Call sign", "call_sign"), ("Frequency", "frequency"), ("City", "city"),
        ("State", "state"), ("Country", "country"), ("Language", "language"), ("Owner", "owner"), ("Home page", "homepage"))) +
    ", '') || char(10), '') || "
    "coalesce('## What the station says' || char(10) || char(10) || nullif(trim(CAST(\"description\" AS TEXT)), '') || char(10) || char(10), '') || "
    "coalesce('## History' || char(10) || char(10) || nullif(trim(CAST(\"history\" AS TEXT)), '') || char(10), '')")

def textConventions(c, logLine=None):
    """RadioTrail's text, put right once and kept right (1 December 2026). Returns how many changes were made.
      description  the field descrip is renamed (Jamal: a real word, not an abbreviation)
      garbled      text read in the wrong character set is turned back (repairedText)
      notes        a paragraph of notes that description already holds word for word is taken out of notes, which
                   are the listener's; the catalog put a station's page description in both
      full text    stations_fts, the kit's homerFts index, made when missing or not sound
    """
    def note(s):
        if logLine: logLine(s)
    lsCols = [r[1] for r in c.execute("pragma table_info(stations)")]
    if not lsCols: return 0
    iChanged = 0
    if "descrip" in lsCols and "description" not in lsCols:
        oFtsOld = homerFtsModule()
        if oFtsOld: oFtsOld.dropIndex(c, "stations_fts")
        c.execute('ALTER TABLE stations RENAME COLUMN descrip TO description')
        lsCols = [r[1] for r in c.execute("pragma table_info(stations)")]
        note("text: stations.descrip renamed description"); iChanged += 1
    # THE FIELD'S OWN DESCRIPTION FOLLOWS THE RENAME (1 December 2026). The 14:28 build's checkDb warned "1 values for
    # stations.descrip, but stations has no field descrip": renaming the column left its defs row behind, and
    # describeFields wrote a new row for description beside it. The old row is given the new name when there is no
    # row for description yet, and deleted when there is, so Shift+F1 and the field list see one description.
    try:
        lsDefsCols = [r[1] for r in c.execute("pragma table_info(defs)")]
        if "description" in lsCols and "fld" in lsDefsCols:
            iNew = c.execute("select count(*) from defs where tbl = 'stations' and fld = 'description'").fetchone()[0]
            iOld = c.execute("select count(*) from defs where tbl = 'stations' and fld = 'descrip'").fetchone()[0]
            if iOld and iNew:
                c.execute("delete from defs where tbl = 'stations' and fld = 'descrip'")
                note("text: %d defs row%s for stations.descrip deleted, since description has its own" % (iOld, "" if iOld == 1 else "s")); iChanged += 1
            elif iOld:
                c.execute("update defs set fld = 'description' where tbl = 'stations' and fld = 'descrip'")
                note("text: %d defs row%s for stations.descrip now name description" % (iOld, "" if iOld == 1 else "s")); iChanged += 1
    except Exception as oError:
        note("text: the defs rows for stations.descrip could not be settled: %s" % oError)
    if "history" not in lsCols:
        # HISTORY (1 December 2026): a station's story from its Wikipedia article's History section, with Wikidata's
        # dated facts, as Markdown -- the long text Browse HTML and Say What Content are for. fetchStations --history fills it.
        c.execute("ALTER TABLE stations ADD COLUMN history TEXTMEMO")
        lsCols = [r[1] for r in c.execute("pragma table_info(stations)")]
        note("text: stations.history added"); iChanged += 1
    # THE DATABASE'S OWN FACTS (2 December 2026). The library reads a database's license and source from its defs rows
    # with no table (tbl empty), which publishLibrary wrote once from Library.inix and never again; they still named
    # Radio Browser alone after BlindRadio's networks, IPRD and Wikidata came in. They are kept to dDatabaseFacts here.
    try:
        if c.execute("select 1 from sqlite_master where type = 'table' and name = 'defs'").fetchone():
            for sFld, sVal in dDatabaseFacts.items():
                oRow = c.execute("select def_id, val from defs where coalesce(tbl, '') = '' and fld = ?", (sFld,)).fetchone()
                if oRow and oRow[1] != sVal:
                    c.execute("update defs set val = ? where def_id = ?", (sVal, oRow[0])); note("text: the database's %s now says %s" % (sFld, sVal)); iChanged += 1
                elif not oRow:
                    c.execute("insert into defs (tbl, fld, val, src) values (NULL, ?, ?, 'RadioTrail')", (sFld, sVal)); note("text: the database's %s added" % sFld); iChanged += 1
    except Exception as oError:
        note("text: the database's license and source could not be set: %s" % oError)
    # PROFILE, A PAGE FOR EVERY STATION (2 December 2026). Jamal pressed the question mark (Say What Content) and
    # Control+Shift+H (Browse HTML) on a station and heard "Every Markdown field of this record is empty": history comes
    # from a Wikipedia article, and only about one station in five has one. profile is a page every station has, made by
    # SQLite from the station's own fields whenever it is read -- its name as a heading, its slogan, its facts as a list,
    # what it says about itself, and its history when there is one -- so it takes no room in the file and is never out of
    # date. It is the one Markdown field the catalog fills, so the question mark and Control+Shift+H open it at once
    # (DbDo asks which field only when more than one has words); history and description are plain text (TEXTMEMO), set
    # by scripts\retypeText, and still found by Full-text match and shown by Inspect.
    # table_info leaves computed columns out; table_xinfo lists them, so a second run finds profile already there. A
    # profile made from an older recipe (its CREATE TABLE text lacks today's sProfileExpr) is dropped and made again: a
    # computed column holds no data, so nothing is lost (2 December 2026: a slogan that only repeats the name is left out).
    sTableSql = (c.execute("select sql from sqlite_master where type = 'table' and name = 'stations'").fetchone() or [""])[0] or ""
    if "profile" in [r[1] for r in c.execute("pragma table_xinfo(stations)")] and sProfileExpr not in sTableSql:
        try:
            c.execute("ALTER TABLE stations DROP COLUMN profile")
            note("text: stations.profile dropped, to be made from the current recipe"); iChanged += 1
        except Exception as oError:
            note("text: the older profile could not be dropped: %s" % oError)
    if "profile" not in [r[1] for r in c.execute("pragma table_xinfo(stations)")]:
        c.execute("ALTER TABLE stations ADD COLUMN profile TEXTMARKDOWN GENERATED ALWAYS AS (" + sProfileExpr + ") VIRTUAL")
        lsCols = [r[1] for r in c.execute("pragma table_info(stations)")]
        note("text: stations.profile added"); iChanged += 1
    # LANGUAGE CODES (2 December 2026, Jamal: DbDo should be able to hold stations in any language, so a multilingual
    # listener can import more, and each station should carry its language as a standard code). languagecode holds
    # ISO 639 codes, lower case, comma-separated, most stations one: "en", "hi", "en,hi". It sits beside countrycode,
    # which already holds ISO 3166 codes; language keeps the words as the source wrote them. Radio Browser's own codes
    # fill it on a catalog refresh; until then, and for any station whose codes are blank, the language words are read
    # as codes where a word is a language's name (languageCodesFrom), and a word that is not is left out, not guessed.
    if "languagecode" not in lsCols:
        c.execute("ALTER TABLE stations ADD COLUMN languagecode TEXTLINE")
        lsCols = [r[1] for r in c.execute("pragma table_info(stations)")]
        # The edited-time trigger names the fields it watches; it is dropped so ensureConventions makes it again with
        # languagecode among them, after the table is put in order.
        c.execute('DROP TRIGGER IF EXISTS "trg_stations_edited"')
        note("text: stations.languagecode added"); iChanged += 1
    # HLS IS "yes" (2 December 2026): its pattern allows "yes" or blank, and iHeartRadio's step had written "1".
    if "hls" in lsCols:
        iHls = c.execute("update stations set hls = 'yes' where hls = '1'").rowcount
        if iHls: note("text: %d %s hls 1 made yes" % (iHls, "station's" if iHls == 1 else "stations'")); iChanged += 1
    if "language" in lsCols:
        iCoded = 0
        for iId, sLanguage in c.execute("select station_id, language from stations where coalesce(languagecode, '') = '' and coalesce(language, '') <> ''").fetchall():
            sCodes = languageCodesFrom(sLanguage)
            if sCodes:
                c.execute("update stations set languagecode = ? where station_id = ?", (sCodes, iId)); iCoded += 1
        if iCoded:
            note("text: %d %s given language codes from their language words" % (iCoded, "station" if iCoded == 1 else "stations")); iChanged += 1
    lsFix = [s for s in lsRepairedFields if s in lsCols]
    iRepaired = iNotes = 0
    for oRow in c.execute("select station_id, %s from stations" % ", ".join(quotedName(s) for s in lsFix)).fetchall():
        dSet = {}
        for sField, sValue in zip(lsFix, oRow[1:]):
            sNew = repairedText(sValue)
            if sNew != sValue: dSet[sField] = sNew
        sDescription = dSet.get("description", oRow[1 + lsFix.index("description")] if "description" in lsFix else "") or ""
        sNotes = dSet.get("notes", oRow[1 + lsFix.index("notes")] if "notes" in lsFix else "") or ""
        if sNotes and sDescription:
            lsKept = [p for p in re.split(r"\n\s*\n", sNotes) if p.strip() and p.strip().lower() not in sDescription.lower()]
            sNotesNew = "\n\n".join(p.strip() for p in lsKept)
            if sNotesNew != sNotes.strip():
                dSet["notes"] = sNotesNew or None; iNotes += 1
        if [k for k in dSet if k != "notes"]: iRepaired += 1
        if dSet:
            c.execute("update stations set %s where station_id = ?" % ", ".join(quotedName(k) + " = ?" for k in dSet), list(dSet.values()) + [oRow[0]])
    if iRepaired: note("text: %d stations had garbled text turned back" % iRepaired)
    if iNotes: note("text: %d stations had notes that repeated description taken out" % iNotes)
    iChanged += iRepaired + iNotes
    oFts = homerFtsModule()
    if oFts and oFts.available(c):
        lsIndexed = [s for s in lsFtsFields if s in lsCols]
        oSql = c.execute("select sql from sqlite_master where name = 'stations_fts'").fetchone()
        # NO PREFIX INDEXES (measured 1 December 2026): the index adds 10 MB to the 60 MB file, prefix indexes 14 MB
        # more; a search ending in * still works, only less fast, and at 52,000 stations it is still at once.
        sWant = oFts.indexDdl("stations", "station_id", lsIndexed, "stations_fts", sPrefix="")[0]
        if not oSql or oSql[0] != sWant or oFts.integrityProblem(c, "stations_fts"):
            iPages = c.execute("pragma page_count").fetchone()[0]
            oFts.createIndex(c, "stations", "station_id", lsIndexed, "stations_fts", sPrefix="")
            oFts.optimize(c, "stations_fts")
            note("text: full-text index stations_fts made on %s; %d pages before" % (", ".join(lsIndexed), iPages))
            iChanged += 1
    else:
        note("text: no full-text index; the kit's homerFts or SQLite's FTS5 is not available")
    c.commit()
    if iChanged:
        # The notes taken out and the index remade leave free pages; VACUUM gives them back, so the shipped file is small.
        iBefore = c.execute("pragma page_count").fetchone()[0] * c.execute("pragma page_size").fetchone()[0]
        c.execute("vacuum")
        iAfter = c.execute("pragma page_count").fetchone()[0] * c.execute("pragma page_size").fetchone()[0]
        note("text: vacuumed, %d MB to %d MB" % (iBefore // 1048576, iAfter // 1048576))
    return iChanged

# STATION HISTORIES (1 December 2026, Jamal: "Might one of the fields provide a history of the radio station? ... I am
# willing to wait for a python script to populate such a field"). For each station whose Wikipedia article is known --
# from the call-sign lookup, or found now through Wikidata by matching the station's home page to an article's official
# website, which reaches stations in Britain, Australia and everywhere call signs are not used -- history gets the
# article's History section as Markdown, cut at a paragraph near 6,000 characters, after Wikidata's founding year and
# owner, and before a line naming the article and its license. Every request goes through the kit's homerFetch cache in
# data\RadioTrail\wiki, one a second, so an article is asked for once: a run stops when its time is up and the next
# carries on. The build gives it five minutes a build (--history-due); fetchStations --history runs until done.
iHistoryMax = 6000
# NO TIME LIMIT (1 December 2026, afternoon, Jamal: "Try to finish populating radio station records in the next run").
# Five minutes a build left about 1,900 articles for six more builds; the build now fetches what is left in one go, about
# half an hour, saying how long at the start and how far every ten seconds. Once every article is kept, a build reads
# them all from the cache in seconds and asks nothing. 0 means no limit.
iHistoryBuildSeconds = 0

def sparqlKept(oCache, oWiki, sQuery, iDays=30):
    """A Wikidata query's rows, asked again only when the kept answer is older than iDays: the kit's homerWiki.sparqlKept
    since kit 1.383.0, which the award databases share."""
    # A KIT OLDER THAN 1.383.0 (4 December 2026): DbDo's build copies the kit's homerWiki over its own, so a computer whose
    # kit is older has no sparqlKept, and the history step stopped on it. That kit's sparqlRows serves, asking every time.
    if hasattr(oWiki, "sparqlKept"): return oWiki.sparqlKept(oCache, sQuery, iDays)
    return oWiki.sparqlRows(oCache, sQuery)

def wikidataStations(oCache, oWiki, logLine, say):
    """Radio stations on Wikidata that have an English Wikipedia article: {article title: facts}, and
    {hostKey of official website: set of titles}."""
    lsClasses = [d.get("c", "").rsplit("/", 1)[-1] for d in sparqlKept(oCache, oWiki, "SELECT ?c WHERE { ?c wdt:P279* wd:Q14350 }")]
    lsClasses = [s for s in lsClasses if re.match(r"^Q\d+$", s)] or ["Q14350"]
    logLine("history: %d Wikidata classes of radio station" % len(lsClasses))
    dFacts, dByHost = {}, {}
    for iAt in range(0, len(lsClasses), 40):
        sValues = " ".join("wd:" + s for s in lsClasses[iAt:iAt + 40])
        sQuery = ("SELECT ?item ?article ?site ?inception ?ownerLabel WHERE { VALUES ?c { %s } ?item wdt:P31 ?c . "
                  "?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . "
                  "OPTIONAL { ?item wdt:P856 ?site } OPTIONAL { ?item wdt:P571 ?inception } OPTIONAL { ?item wdt:P127 ?owner } "
                  "SERVICE wikibase:label { bd:serviceParam wikibase:language \"en\" . } }" % sValues)
        lRows = sparqlKept(oCache, oWiki, sQuery)
        logLine("history: classes %d to %d gave %d rows" % (iAt + 1, min(iAt + 40, len(lsClasses)), len(lRows)))
        for d in lRows:
            sTitle = oWiki.titleFromUrl(d.get("article", ""))
            if not sTitle: continue
            dOne = dFacts.setdefault(sTitle, {"item": d.get("item", ""), "inception": "", "owners": []})
            if d.get("inception") and not dOne["inception"]: dOne["inception"] = d["inception"][:4]
            sOwner = d.get("ownerLabel", "")
            if sOwner and not re.match(r"^Q\d+$", sOwner) and sOwner not in dOne["owners"]: dOne["owners"].append(sOwner)
            sKey = oWiki.hostKey(d.get("site", ""))
            if sKey: dByHost.setdefault(sKey, set()).add(sTitle)
    say("Wikidata knows %d radio stations with an English Wikipedia article." % len(dFacts))
    return dFacts, dByHost

def historyText(oWiki, sTitle, sPlain, dFacts):
    """A station's history as Markdown: Wikidata's facts, the article's History section, and where it came from; ""
    when there is neither."""
    lsFacts = []
    if dFacts.get("inception"): lsFacts.append("Founded %s." % dFacts["inception"])
    if dFacts.get("owners"): lsFacts.append("Owned by %s." % " and ".join(dFacts["owners"][:3]))
    sSection = oWiki.trimmed(oWiki.sectionMarkdown(sPlain, "History"), iHistoryMax)
    lsParts = []
    if lsFacts: lsParts.append(" ".join(lsFacts))
    if sSection:
        lsParts.append(sSection)
        lsParts.append("From the Wikipedia article [%s](%s), under the Creative Commons Attribution-ShareAlike 4.0 license." % (sTitle, oWiki.articleUrl(sTitle)))
    return "\n\n".join(lsParts) if sSection or lsFacts else ""

def histories(sDb, nBudget, bAgain, logLine, say):
    """Fills stations.history, as the notes above describe. nBudget is seconds of fetching, 0 for no limit."""
    oWiki, oFetch = kitModule("homerWiki"), kitModule("homerFetch")
    if not oWiki or not oFetch:
        say("Station histories need the kit's homerWiki and homerFetch in DbDo's scripts folder; DbDo's build copies them there."); return 0
    sProject = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    oCache = oFetch.Cache(os.path.join(sProject, "data", "RadioTrail", "wiki"), fLog=logLine, nDelay=1.0, iTimeout=60, iRetries=2,
                          sUserAgent=oWiki.userAgent("DbDo"))
    oCache.bTrustKept = not bAgain
    # TIDY'S LEFTOVERS (1 December 2026): before data\RadioTrail was named in LocalFiles.txt, tidy moved the cache to
    # notes\other as strays -- bodies named by their hash, sixteen hex digits and .php, and the manifest. Without the
    # manifest they cannot be matched to their articles again, so they are removed; the articles are asked for anew.
    sOther = os.path.join(sProject, "notes", "other")
    if os.path.isdir(sOther):
        iGone = 0
        for sName in os.listdir(sOther):
            sPath = os.path.join(sOther, sName)
            bBody = re.match(r"^[0-9a-f]{16}\.php$", sName) is not None
            bManifest = re.match(r"^manifest.*\.inix$", sName, re.I) is not None and "homerFetch" in open(sPath, encoding="utf-8-sig", errors="replace").read(400)
            if bBody or bManifest:
                try: os.remove(sPath); iGone += 1
                except Exception as oError: logLine("history: could not remove %s: %s" % (sPath, oError))
        if iGone: logLine("history: removed %d cache files tidy had moved to notes\\other" % iGone)
    c = sqlite3.connect(sDb)
    try:
        textConventions(c, logLine)
        dFacts, dByHost = wikidataStations(oCache, oWiki, logLine, say)
        dHostCount = {}
        for sKey in dByHost: dHostCount[sKey.split("/")[0]] = dHostCount.get(sKey.split("/")[0], 0) + 1
        lRows = c.execute("select station_id, homepage, wikipedia, countrycode, history from stations order by cast(votes as integer) desc").fetchall()
        # A NETWORK'S SITE IS NOT A STATION'S (1 December 2026). Hundreds of stations give iheart.com or tunein.com as
        # their home page; had Wikidata an article for that site, every one of them would take its history. A match on a
        # site's bare host counts only when at most three stations here use that host -- one station's feeds at several
        # bitrates -- while a match on a host and path, such as bbc.co.uk/radio4, counts for any number.
        dStationHosts = {}
        for oRow in lRows:
            sHost = oWiki.hostKey(oRow[1] or "").split("/")[0]
            if sHost: dStationHosts[sHost] = dStationHosts.get(sHost, 0) + 1
        dTitleOf, iMatched = {}, 0
        for iId, sHome, sWiki, sCode, sHistory in lRows:
            sTitle = oWiki.titleFromUrl(sWiki or "")
            if not sTitle and sHome:
                sKey = oWiki.hostKey(sHome)
                sHost = sKey.split("/")[0]
                bFewHere = dStationHosts.get(sHost, 0) <= 3
                lsTitles = dByHost.get(sKey) if ("/" in sKey or bFewHere) else None
                if not lsTitles and bFewHere and dHostCount.get(sHost) == 1: lsTitles = dByHost.get(sHost)
                if lsTitles and len(lsTitles) == 1:
                    sTitle = next(iter(lsTitles)); iMatched += 1
            if sTitle: dTitleOf[iId] = (sTitle, sCode, sWiki, sHistory or "")
        lsTitles = list(dict.fromkeys(t[0] for t in dTitleOf.values()))
        say("%d stations have a Wikipedia article: %d linked already, %d matched by home page now; %d articles in all."
            % (len(dTitleOf), len(dTitleOf) - iMatched, iMatched, len(lsTitles)))
        iToAsk = len(lsTitles) if bAgain else sum(1 for t in lsTitles if not oCache.known(oWiki.articleRequest(t)))
        if iToAsk: say("%d articles to fetch, one a second: about %d minutes." % (iToAsk, max(1, iToAsk * 11 // 600)))
        dText, nStart, nSaid, iAsked = {}, time.time(), time.time(), 0
        for iAt, sTitle in enumerate(lsTitles):
            bKept = bool(oCache.known(oWiki.articleRequest(sTitle))) and not bAgain
            if not bKept and nBudget and time.time() - nStart > nBudget: break
            dText[sTitle] = oWiki.articleText(oCache, sTitle)
            if not bKept: iAsked += 1
            if time.time() - nSaid >= 10:
                say("History: %d of %d articles, %d asked for this run, %d min." % (iAt + 1, len(lsTitles), iAsked, (time.time() - nStart) // 60)); nSaid = time.time()
                oCache.save()
        oCache.save()
        iWritten = iWith = 0
        for iId, (sTitle, sCode, sWiki, sHistory) in dTitleOf.items():
            if sTitle not in dText: continue
            sNew = historyText(oWiki, sTitle, dText[sTitle], dFacts.get(sTitle, {}))
            if sNew: iWith += 1
            dSet = {}
            if sNew != sHistory: dSet["history"] = sNew or None
            # The article found by home page is kept as the station's wikipedia link -- outside the United States and
            # Canada only, where the call-sign lookup, which also reads the infobox, never goes.
            if not oWiki.titleFromUrl(sWiki or "") and sCode not in ("US", "CA"): dSet["wikipedia"] = oWiki.articleUrl(sTitle)
            if dSet:
                c.execute("update stations set %s where station_id = ?" % ", ".join(quotedName(k) + " = ?" for k in dSet), list(dSet.values()) + [iId])
                iWritten += 1
        c.commit()
        iLeft = len(lsTitles) - len(dText)
        say("Station histories: %d stations have one, %d updated this run%s." % (iWith, iWritten,
            "; %d articles are still to fetch, and the next run carries on" % iLeft if iLeft else ""))
        logLine("history: %d titles, %d read, %d asked for, %d left" % (len(lsTitles), len(dText), iAsked, iLeft))
    finally:
        c.close()
    return 0

def kitModule(sName):
    """A kit module -- homerFts, homerFetch, homerWiki -- which DbDo's build copies into its scripts folder, two levels
    up from this one. None when it is not there."""
    try:
        import importlib
        sScripts = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
        if sScripts not in sys.path: sys.path.insert(0, sScripts)
        return importlib.import_module(sName)
    except Exception:
        return None

def homerFtsModule():
    """The kit's homerFts."""
    return kitModule("homerFts")

def ensureConventions(c):
    """Adds the missing Trail indexes and triggers, after putting marked last; returns how many changes were made."""
    def quoted(s): return '"' + s.replace('"', '""') + '"'
    # In the table's own order (24 November 2026), which also puts marked last, as markedLast did alone before. The
    # text is put right first, so descrip is already description when the order is checked.
    iAdded = textConventions(c, lambda s: print(s))
    for sOrdered in ("stations", "defs", "maps", "files"):
        if c.execute("select 1 from sqlite_master where type='table' and name=?", (sOrdered,)).fetchone():
            iAdded += putInOrder(c, sOrdered, dMainOrders.get(sOrdered))
    iAdded += primeWithoutIds(c, "stations")
    iAdded += unitSeparatorEverywhere(c)
    iAdded += normalizeUsStates(c)
    lsExisting = [r[0] for r in c.execute("select name from sqlite_master where type in ('index', 'trigger')")]
    for sTable in ("defs", "maps"):
        sName = "idx_" + sTable + "_prime"
        if sName not in lsExisting:
            c.execute("create unique index if not exists %s on %s (prime)" % (quoted(sName), quoted(sTable)))
            iAdded += 1
    for sTable in ("stations", "defs", "maps"):
        lsColumns = [r[1] for r in c.execute("pragma table_info(%s)" % quoted(sTable))]
        if not lsColumns: continue
        sKey = lsColumns[0]
        lsWatched = [s for s in lsColumns if s not in (sKey, "added", "edited", "marked") and not (sTable == "stations" and s in lsAutomatic)]
        sName = "trg_" + sTable + "_edited"
        if sName not in lsExisting and lsWatched:
            sOf = ", ".join(quoted(s) for s in lsWatched)
            sWhen = " OR ".join("OLD.%s IS NOT NEW.%s" % (quoted(s), quoted(s)) for s in lsWatched)
            c.execute("CREATE TRIGGER %s AFTER UPDATE OF %s ON %s FOR EACH ROW WHEN %s BEGIN UPDATE %s SET edited = CURRENT_TIMESTAMP WHERE %s = NEW.%s; END"
                      % (quoted(sName), sOf, quoted(sTable), sWhen, quoted(sTable), quoted(sKey), quoted(sKey)))
            iAdded += 1
        if sTable == "maps": continue
        sName = "trg_" + sTable + "_maps"
        if sName not in lsExisting:
            c.execute("CREATE TRIGGER %s AFTER UPDATE ON %s FOR EACH ROW WHEN OLD.prime IS NOT NEW.prime BEGIN UPDATE maps SET prime1 = NEW.prime WHERE tbl1 = '%s' AND prime1 = OLD.prime; UPDATE maps SET prime2 = NEW.prime WHERE tbl2 = '%s' AND prime2 = OLD.prime; END"
                      % (quoted(sName), quoted(sTable), sTable, sTable))
            iAdded += 1
        sName = "trg_" + sTable + "_maps_delete"
        if sName not in lsExisting:
            c.execute("CREATE TRIGGER %s AFTER DELETE ON %s FOR EACH ROW BEGIN DELETE FROM maps WHERE (tbl1 = '%s' AND prime1 = OLD.prime) OR (tbl2 = '%s' AND prime2 = OLD.prime); END"
                      % (quoted(sName), quoted(sTable), sTable, sTable))
            iAdded += 1
    c.commit()
    # FREE PAGES GIVEN BACK (2 December 2026). Putting a table in order rebuilds it, which leaves the old copy's pages
    # free: adding languagecode left 54 MB of them, and the file went from 88 MB to 142, past GitHub's limit. When more
    # than 1 MB is free, VACUUM gives it back, so the shipped file stays small.
    try:
        iFree = c.execute("pragma freelist_count").fetchone()[0] * c.execute("pragma page_size").fetchone()[0]
        if iFree > 1048576:
            c.execute("vacuum")
            print("Free space given back: %d MB." % (iFree // 1048576))
    except Exception as oError:
        print("The free space could not be given back: %s" % oError)
    return iAdded

def addLines(sHave, lsNew):
    """Add lines to a one-per-line field, keeping every line already there."""
    lsOut = [s for s in (sHave or "").split("\n") if s.strip()]
    lsLow = set(s.strip().lower() for s in lsOut)
    for s in lsNew:
        s = (s or "").strip()
        if s and s.lower() not in lsLow: lsOut.append(s); lsLow.add(s.lower())
    return "\n".join(lsOut)

def wikiGet(dParams):
    dParams = dict(dParams); dParams["format"] = "json"
    oReq = urllib.request.Request(sWikiApi + "?" + urllib.parse.urlencode(dParams), headers={"User-Agent": sAgent})
    with urllib.request.urlopen(oReq, timeout=20) as oResp:
        return json.loads(oResp.read().decode("utf-8"))

def infoboxBody(sWikitext):
    """The text of the Infobox radio station template and nothing after it: the braces are counted, so the box ends
    at its own closing braces, not at the end of the article."""
    m = re.search(r"\{\{\s*Infobox radio station", sWikitext, re.I)
    if not m: return ""
    iDepth, i = 0, m.start()
    while i < len(sWikitext) - 1:
        if sWikitext[i:i + 2] == "{{": iDepth += 1; i += 2; continue
        if sWikitext[i:i + 2] == "}}":
            iDepth -= 1; i += 2
            if iDepth == 0: return sWikitext[m.end():i - 2]
            continue
        i += 1
    return sWikitext[m.end():]


def topLevelParts(sBody):
    """The template's parameters: the text split at each | that is not inside a nested template or link."""
    lsParts, sCur, iBraces, iBrackets, i = [], "", 0, 0, 0
    while i < len(sBody):
        s2 = sBody[i:i + 2]
        if s2 == "{{": iBraces += 1; sCur += s2; i += 2; continue
        if s2 == "}}" and iBraces: iBraces -= 1; sCur += s2; i += 2; continue
        if s2 == "[[": iBrackets += 1; sCur += s2; i += 2; continue
        if s2 == "]]" and iBrackets: iBrackets -= 1; sCur += s2; i += 2; continue
        if sBody[i] == "|" and not iBraces and not iBrackets: lsParts.append(sCur); sCur = ""; i += 1; continue
        sCur += sBody[i]; i += 1
    lsParts.append(sCur)
    return lsParts


def infoboxFields(sWikitext):
    """The fields of a Template:Infobox radio station, lightly cleaned.

    THE BOX AND ITS FIELDS, EXACTLY (11 October 2026). The box was taken to the end of the article and its fields split
    only where a line began with a bar, so a field sharing a line took the next one with it -- 506 cities read like
    "Key West, Florida | country = US" -- and the last field took the article's first sentence into a tag. Now the box
    ends at its own closing braces and is split at each bar outside a nested template or link, wherever it falls."""
    sBody = infoboxBody(sWikitext)
    if not sBody: return {}
    d = {}
    for sPart in topLevelParts(sBody)[1:]:
        mm = re.match(r"\s*([A-Za-z_ ]+?)\s*=\s*(.*)$", sPart, re.S)
        if not mm: continue
        k = mm.group(1).strip().lower().replace(" ", "_"); v = mm.group(2)
        v = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", v, flags=re.S)
        # LISTS KEEP THEIR ITEMS (11 October 2026). An affiliations field is often a list -- {{hlist|ESPN Radio|
        # Seahawks Radio Network}}, {{ubl|...}}, a plainlist of "* " lines, or items split by <br> -- and the generic
        # template strip below dropped the whole list. Links are made plain first, then each list joined by commas.
        v = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", v)
        v = re.sub(r"<br\s*/?>", ", ", v, flags=re.I)
        v = re.sub(r"\{\{\s*(?:ubl|ublist|unbulleted list|hlist|flatlist|plainlist|bulleted list|cslist)\s*\|([^{}]*)\}\}",
                   lambda mm: ", ".join(s.strip(" *\n") for s in re.split(r"\||\n\s*\*", mm.group(1)) if s.strip(" *\n") and "=" not in s), v, flags=re.I)
        v = re.sub(r"\n\s*\*\s*", ", ", v)
        v = re.sub(r"\{\{(?:nowrap|nobr)\|([^}]*)\}\}", r"\1", v, flags=re.I)
        v = re.sub(r"\{\{\s*Frequency\s*\|\s*([^|}]+)\s*\|\s*([^|}]+)\s*\}\}", r"\1 \2", v, flags=re.I)
        v = re.sub(r"\{\{\s*Start date(?: and age)?\s*\|\s*(\d{4})(?:\s*\|\s*(\d{1,2}))?(?:\s*\|\s*(\d{1,2}))?[^}]*\}\}",
                   lambda mm: mm.group(1) + ("-" + mm.group(2).zfill(2) if mm.group(2) else "") + ("-" + mm.group(3).zfill(2) if mm.group(3) else ""), v, flags=re.I)
        v = re.sub(r"\{\{[^}]*\}\}", "", v)
        v = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", v)
        v = re.sub(r"<[^>]+>", " ", v)
        v = v.replace("'''", "").replace("''", "")
        v = re.sub(r"\s+", " ", v).strip(" \n}")
        if v: d[k] = v[:200]
    return d

class WikiRefused(Exception):
    """A refusal, and how long to wait: the server's Retry-After when it gives one (11 October 2026), else a minute.
    A polite client waits as long as it is told, no longer, and between five seconds and ten minutes."""
    def __init__(self, sWhy, iWait=60):
        Exception.__init__(self, sWhy)
        self.iWait = max(5, min(600, iWait))


def retryAfter(oError):
    """Seconds from an HTTP error's Retry-After header, or 60 when it has none or gives a date."""
    try: return int(str(oError.headers.get("Retry-After", "")).strip())
    except Exception: return 60

def wikiPages(dParams):
    """One query; the pages it returns, or a WikiRefused when the answer is a
    refusal -- which Wikipedia gives as an HTTP code or, as often, as an
    error object inside a 200."""
    try:
        d = wikiGet(dParams)
    except urllib.error.HTTPError as oError:
        if oError.code in (403, 429, 503): raise WikiRefused(str(oError.code), retryAfter(oError))
        return [], "http " + str(oError.code)
    except Exception as oError:
        return [], "network: " + str(oError)[:80]
    if "error" in d:
        sCode = str(d["error"].get("code", ""))
        if sCode in ("ratelimited", "maxlag", "readonly"): raise WikiRefused(sCode)
        return [], "api error " + sCode
    return list(d.get("query", {}).get("pages", {}).values()), ""

def namedFrequencies(sText):
    """Broadcast frequencies a text states: FM from 87.5 to 108.0 with its decimal, AM from 530 to 1710 kHz."""
    lsOut = set()
    for s in re.findall(r"(?<![\d.])(\d{2,3}\.\d)(?![\d])", sText or ""):
        if 87.5 <= float(s) <= 108.0: lsOut.add(s)
    for s in re.findall(r"(?<![\d.])(\d{3,4})(?![\d.])", sText or ""):
        if 530 <= int(s) <= 1710: lsOut.add(s)
    return lsOut


# Places a title's bracket can name that are not in the United States or Canada, where call signs like these belong.
reForeignTitle = re.compile(r"\((?:[^)]*\b)?(UK|United Kingdom|British|England|Scotland|Wales|Ireland|Irish|Australia|Australian|New Zealand|India|Indian|Philippines|South Africa|Germany|German|France|French|Nigeria|Kenya|Jamaica|Malaysia|Singapore)\b", re.I)


def confirmsFrequency(sName, sBoxFrequency, sTitle):
    """ONE RULE FOR THE LOOKUP AND THE REPAIR (11 October 2026), so neither undoes the other. When the station's name
    states a broadcast frequency: an article that gives one must share it; an article that gives none is taken only
    when nothing marks it as another country's station -- a bracket in its title naming one, as in "Kiss (UK radio
    station)", which twenty-four American KISS FM streams took, or a DAB frequency, which North America does not use.
    KQED-FM, WTOP-FM and the like, whose infobox frequency the parser cannot read, are still taken. (Delivered on 11
    October and lost before it reached the DbDo folder; restored 12 October from that delivery, after an audit found the
    History describing it and the script without it.)"""
    lsName, lsBox = namedFrequencies(sName), namedFrequencies(sBoxFrequency)
    if not lsName: return True
    if lsBox: return bool(lsName & lsBox)
    return not reForeignTitle.search(sTitle or "") and "DAB" not in (sBoxFrequency or "").upper()


def pageRecord(oPage, sCall, sName=""):
    """The record from one page, when its infobox is a station's and its
    call sign is ours; otherwise None, with the reason."""
    sTitle = oPage.get("title", "")
    if "missing" in oPage: return None, "no page " + sTitle
    sText = ""
    try: sText = oPage["revisions"][0]["slots"]["main"]["*"]
    except Exception: pass
    if not sText:
        try: sText = oPage["revisions"][0].get("content", "") or oPage["revisions"][0].get("*", "")
        except Exception: pass
    dBox = infoboxFields(sText)
    if not dBox: return None, "no infobox in " + sTitle
    # A NAME IS NOT A CALL SIGN (11 October 2026): with no call-sign field, the box's name was used, and "CBC Radio 3"
    # contains CBC, so sixty CBC streams took CBC Radio 3's record. Only the call-sign field, or the title, now counts.
    sBoxCall = (dBox.get("call_sign") or dBox.get("callsign") or "").upper()
    # THE CALL SIGN MUST BE THE ARTICLE'S: in its infobox, or as the whole of
    # its title before a band or a bracket -- KALW, WCRB (FM), KQED-FM.
    bOurs = bool(re.search(r"\b" + re.escape(sCall) + r"\b", sBoxCall)) or bool(re.match(r"^" + re.escape(sCall) + r"(-(AM|FM|LP|HD\d?))?( \(.*\))?$", sTitle.upper()))
    if not bOurs: return None, "other call sign in " + sTitle
    # THE FREQUENCY MUST AGREE, by the rule the repair also uses.
    if not confirmsFrequency(sName, dBox.get("frequency", ""), sTitle): return None, "frequency in the name not confirmed by " + sTitle
    d = {"wikipedia": "https://en.wikipedia.org/wiki/" + urllib.parse.quote(sTitle.replace(" ", "_")),
         "call_sign": dBox.get("call_sign") or dBox.get("callsign") or sCall,
         "frequency": dBox.get("frequency", ""), "city": dBox.get("city", "") or dBox.get("area", ""),
         "owner": dBox.get("owner", ""), "format": dBox.get("format", ""),
         "extract": (oPage.get("extract") or "").strip()[:1500], "airdate": dBox.get("airdate", ""),
         "affiliations": dBox.get("affiliations", "") or dBox.get("network", "")}
    return {k: v for k, v in d.items() if v}, ""

def officialStation(sName):
    """Wikipedia's infobox and opening paragraph for a station whose name
    carries a call sign. The article is asked for BY TITLE first -- KALW,
    KALW-FM, KALW (FM) and so on, redirects followed -- which is how a
    licensed station's article is named; a search is the fallback. Returns
    (record, reason): the record empty when nothing safe was found, the
    reason saying why, for the log."""
    # THE NAME AS WRITTEN (11 October 2026): call signs are written in capitals, and the name was searched after being
    # made upper case, so "Kiss FM" yielded KISS and "Music City" CITY, and 834 stations took another station's
    # article -- owner, city, frequency and all. A call sign is now only one written in capitals.
    m = reCallSign.search(sName)
    if not m: return {}, "no call sign in name"
    sCall = m.group(1); sBand = m.group(2) or ""
    lsTitles = [sCall, sCall + "-FM", sCall + "-AM", sCall + " (FM)", sCall + " (AM)", sCall + "-LP"]
    if sBand: lsTitles.insert(0, sCall + "-" + sBand); lsTitles.insert(1, sCall + " (" + sBand + ")")
    dCommon = {"action": "query", "prop": "revisions|extracts", "rvprop": "content", "rvslots": "main", "exintro": "1", "explaintext": "1", "redirects": "1"}
    lsReasons = []
    dParams = dict(dCommon); dParams["titles"] = "|".join(dict.fromkeys(lsTitles))
    lsPages, sWhy = wikiPages(dParams)
    if sWhy: lsReasons.append(sWhy)
    for oPage in lsPages:
        d, sReason = pageRecord(oPage, sCall, sName)
        if d: return d, "by title " + oPage.get("title", "")
        if sReason and not sReason.startswith("no page"): lsReasons.append(sReason)
    time.sleep(dWikiPause)
    dParams = dict(dCommon); dParams.update({"generator": "search", "gsrlimit": "5", "gsrsearch": sCall + (" " + sBand if sBand else "") + " radio station"})
    lsPages, sWhy = wikiPages(dParams)
    if sWhy: lsReasons.append(sWhy)
    for oPage in lsPages:
        d, sReason = pageRecord(oPage, sCall, sName)
        if d: return d, "by search " + oPage.get("title", "")
        if sReason: lsReasons.append(sReason)
    return {}, "; ".join(lsReasons[:4]) or "search found nothing"

def affiliationItems(sValue):
    """The items of an infobox affiliations field, one each: "ESPN Radio, Seahawks Radio Network" gives two."""
    return [s.strip(" .") for s in re.split(r"\s*[,;]\s*", sValue or "") if len(s.strip(" .")) > 1]


def touchedSql(c):
    """The SQL condition for a station a listener has touched: rated, played, given a status, marked, linked or their own."""
    sTouched = "coalesce(rating,'') <> '' or coalesce(plays,'') not in ('', '0') or coalesce(status,'') not in ('', 'untried', 'dead') or coalesce(marked, 0) <> 0 or source = 'mine'"
    if c.execute("select count(*) from sqlite_master where type = 'table' and name = 'maps'").fetchone()[0]:
        sTouched += " or prime in (select prime1 from maps where tbl1 = 'stations') or prime in (select prime2 from maps where tbl2 = 'stations')"
    return sTouched


def mergeDuplicates(c, sTouched, logLine):
    """ONE STREAM, ONE STATION, as cleanCopy's notes explain; returns (names freed of doubled spaces, rows merged).
    SCHEME AND SLASH IGNORED (2 December 2026): the ACB Media streams were in twice, once from ACB's own list on https
    and once from Radio Browser on http, so rows are grouped by streamKey -- the address without its scheme or a
    trailing slash -- not by the address as written. "tbd", a placeholder some sources put where they had no genre,
    is taken out of tags too, on every station but a listener's own."""
    iSpaces = iMerged = 0
    for iId, sName in c.execute("select station_id, name from stations where name like '%  %'").fetchall():
        c.execute("update stations set name = ? where station_id = ?", (re.sub(r"\s{2,}", " ", sName).strip(), iId)); iSpaces += 1
    dByKey = {}
    for iId, sUrl in c.execute("select station_id, stream_url from stations where coalesce(stream_url, '') <> ''").fetchall():
        dByKey.setdefault(streamKey(sUrl), []).append(iId)
    lsGroups = [lsIds for lsIds in dByKey.values() if len(lsIds) > 1]
    lsGroups += [[r[0] for r in c.execute("select station_id from stations where coalesce(stream_url, '') = '' and lower(trim(name)) = ?", (sKey,))]
                 for (sKey,) in c.execute("select lower(trim(name)) from stations where coalesce(stream_url, '') = '' group by 1 having count(*) > 1").fetchall()]
    for lsIds in lsGroups:
        lsRows = c.execute("select station_id, tags, notes, (" + sTouched + "), name, stream_url from stations where station_id in (%s)" % ",".join("?" * len(lsIds))
                           + " order by (coalesce(source, '') = 'Radio Browser'), (stream_url like 'https:%') desc, cast(votes as integer) desc, station_id", lsIds).fetchall()
        if len(lsRows) < 2 or any(r[3] for r in lsRows): continue
        iKeep, sTags, sNotes, sKeptName = lsRows[0][0], lsRows[0][1] or "", lsRows[0][2] or "", (lsRows[0][4] or "").strip().lower()
        for r in lsRows[1:]:
            lsNew = [t for t in (r[1] or "").split("\n") if t.strip()]
            if r[4] and r[4].strip() and r[4].strip().lower() != sKeptName: lsNew.append(r[4].strip())
            sTags = addLines(sTags, lsNew)
            if r[2] and r[2].strip() and r[2].strip()[:60].lower() not in sNotes.lower(): sNotes = (sNotes + "\n\n" if sNotes else "") + r[2].strip()
            c.execute("delete from stations where station_id = ?", (r[0],)); iMerged += 1
            if logLine: logLine("merged %s into %s: one stream" % ((r[4] or "")[:50], (lsRows[0][4] or "")[:50]))
        c.execute("update stations set tags=?, notes=? where station_id=?", (sTags, sNotes, iKeep))
    for iId, sTags in c.execute("select station_id, tags from stations where coalesce(source, '') <> 'mine' and lower(tags) like '%tbd%'").fetchall():
        sNew = "\n".join(t for t in (sTags or "").split("\n") if t.strip().lower() != "tbd")
        if sNew != (sTags or ""): c.execute("update stations set tags = ? where station_id = ?", (sNew, iId))
    return iSpaces, iMerged


def cleanCopy(sDb, bTemplate, logLine, say):
    """REPAIR, MERGE AND, FOR THE SHIPPED COPY, MAKE IT EVERYONE'S (11 October 2026). A plain run does this first.

    WRONG MATCHES. A station whose stored call sign is not one its name states in capitals, or whose name states a
    frequency the article does not, took another station's article: its call sign, frequency, city, owner, format and
    article are cleared, so the next lookup tries again under the strict rules, and the article's paragraph in the notes
    -- which begins with that call sign -- and the format words it added to the tags are taken out. Text a listener
    added is not touched. MARKUP that leaked from an article's infobox into a field or a tag is cut away.

    DUPLICATES. Rows with the same stream are one station listed more than once by the catalog, whatever names they
    carry (15 October 2026; before, the names had to match too); rows with no stream must share a name. A curated
    source's row is kept before Radio Browser's, then the most voted; the others' names, tags and notes are added to
    it, and they go. A group with any row the listener has touched -- rated, played, given a status, marked, linked,
    or added as their own -- is left as it is. Doubled spaces in names are made single first.

    THE SHIPPED COPY ONLY. The template DbDo's installer ships holds nobody's own stations, plays or ratings, no station
    without a name, and no leftover empty table."""
    c = sqlite3.connect(sDb)
    lsCols = set(r[1] for r in c.execute("pragma table_info(stations)"))
    dCount = {"cleared": 0, "markup": 0, "merged": 0, "mine": 0, "nameless": 0, "personal": 0, "spaces": 0}
    def plainField(v):
        v = re.split(r"\s*\|\s*[A-Za-z_ ]+\s*=", v or "")[0]
        v = re.split(r"\}\}|\{\{", v)[0]; v = v.replace("'''", "").replace("''", "")
        v = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", v)
        return re.sub(r"\s+", " ", v).strip(" |}{")
    if "call_sign" in lsCols:
        for iId, sName, sCall, sFreq, sCity, sOwner, sFormat, sWiki, sNotes, sTags in c.execute(
                "select station_id, name, call_sign, frequency, city, owner, format, wikipedia, notes, tags from stations where coalesce(wikipedia,'') not in ('', '-')").fetchall():
            mName = reCallSign.search(sName or "")
            mStored = re.match(r"[KWC][A-Z]{2,3}", (sCall or "").upper())
            # Looked up again, under the strict rules, when: the name states no call sign in capitals, or another one; the
            # name states a frequency the record does not share, or cannot confirm because it has none; or the stored
            # call sign is a bare one the article's title is not -- the mark of a match through the box's name field.
            sTitle = urllib.parse.unquote((sWiki or "").rsplit("/", 1)[-1]).replace("_", " ").upper()
            bBare = bool(mStored) and (sCall or "").upper() == mStored.group(0)
            bTitled = bool(mStored) and bool(re.match(r"^" + re.escape(mStored.group(0)) + r"(-(AM|FM|LP|HD\d?))?( \(.*\))?$", sTitle))
            bWrong = (not mName or not mStored or mName.group(1) != mStored.group(0)
                      or not confirmsFrequency(sName, sFreq, urllib.parse.unquote((sWiki or "").rsplit("/", 1)[-1]).replace("_", " "))
                      or (bBare and not bTitled))
            if bWrong:
                lsParas = [p for p in (sNotes or "").split("\n\n") if not (sCall and p.strip().upper().startswith((sCall or "").upper()))]
                lsFormat = set(s.strip().lower() for s in re.split(r"[,/;]", sFormat or "") if s.strip())
                lsTagKeep = [t for t in (sTags or "").split("\n") if t.strip().lower() not in lsFormat]
                if not bTemplate: lsParas, lsTagKeep = [sNotes or ""], (sTags or "").split("\n")
                c.execute("update stations set call_sign='', frequency='', city='', owner='', format='', wikipedia='', notes=?, tags=?, edited=CURRENT_TIMESTAMP where station_id=?",
                          ("\n\n".join(lsParas), "\n".join(lsTagKeep), iId))
                dCount["cleared"] += 1
                logLine("cleared %d %s: had %s (%s)" % (iId, (sName or "")[:40], sCall, sWiki))
                continue
            lsNew = [plainField(v) for v in (sFreq, sCity, sOwner, sFormat)]
            # A tag is a word or a phrase: a line with a sentence break, or longer than sixty characters, is leaked prose.
            # Cut at leaked markup first, then judge what is left, so "Westwood One }} and the article's first sentence"
            # keeps Westwood One.
            lsTagNew = [s for s in (plainField(re.split(r"\}\}|'''|\{\{", t)[0]) for t in (sTags or "").split("\n")) if not (re.search(r"[a-z]\. [A-Z]", s) or len(s) > 60)]
            sTagNew = "\n".join(t for t in lsTagNew if t) if bTemplate else (sTags or "")
            if lsNew != [sFreq or "", sCity or "", sOwner or "", sFormat or ""] or sTagNew != (sTags or ""):
                c.execute("update stations set frequency=?, city=?, owner=?, format=?, tags=? where station_id=?", tuple(lsNew) + (sTagNew, iId))
                dCount["markup"] += 1
    # LEAKED TAGS ARE CUT ON EVERY STATION (11 October 2026), not only on those whose match was kept: a cleared match
    # kept the tags its wrong article leaked, and the next lookup counted them again. A line is cut at leaked markup,
    # and what is left goes if it is prose -- a sentence break, an article's "is a ... station", or over eighty
    # characters -- since a tag is a word or a phrase.
    def tagLines(sTags):
        lsOut = []
        for t in (sTags or "").split("\n"):
            s = plainField(re.split(r"\}\}|'''|\{\{", t)[0])
            if s and not (re.search(r"[a-z]\. [A-Z]", s) or re.search(r"\bis an? .*\b(radio|station)\b", s) or len(s) > 80): lsOut.append(s)
        return "\n".join(lsOut)
    # YOUR NOTES AND TAGS ARE YOURS (12 October 2026, from an audit): nothing records which lines of notes and tags
    # came from an article and which a listener wrote, and the audit showed a note beginning with a call sign and a
    # long tag of the listener's being cut. So on a person's own copy the repair clears only the catalog's own fields
    # -- call sign, frequency, city, owner, format, article -- and leaves notes and tags exactly as they are. The
    # shipped template holds nobody's words, and there the text is still cleaned.
    for iId, sTags in (c.execute("select station_id, tags from stations where tags like '%}}%' or tags like '%{{%' or tags like '%''''''%' or length(tags) > 80").fetchall() if bTemplate else []):
        sNew = tagLines(sTags)
        if sNew != (sTags or ""):
            c.execute("update stations set tags=? where station_id=?", (sNew, iId)); dCount["markup"] += 1
    # ONE NAME PER COUNTRY, AND NO PLACEHOLDER GENRES (12 October 2026, from an audit). The SomaFM channels and the
    # ACB Media and NFB Radio streams said "United States" with no country code, while Radio Browser says "The United
    # States Of America" with code US, so filtering on either name missed the other. And "tbd" stood in some genres
    # where the source had none. Both are catalog fields, not the listener's, so this is safe on any copy.
    if "countrycode" in lsCols:
        sUs = (c.execute("select country from stations where countrycode = 'US' and coalesce(country,'') <> '' group by country order by count(*) desc limit 1").fetchone() or ["The United States Of America"])[0]
        dCount["markup"] += c.execute("update stations set country = ?, countrycode = 'US' where country = 'United States' and coalesce(countrycode,'') = ''", (sUs,)).rowcount
    if "genre" in lsCols:
        for iId, sGenre in c.execute("select station_id, genre from stations where lower(genre) like '%tbd%'").fetchall():
            sNew = ", ".join(s.strip() for s in (sGenre or "").split(",") if s.strip() and s.strip().lower() != "tbd")
            if sNew != (sGenre or ""):
                c.execute("update stations set genre = ? where station_id = ?", (sNew, iId)); dCount["markup"] += 1
    sTouched = "coalesce(rating,'') <> '' or coalesce(plays,'') not in ('', '0') or coalesce(status,'') not in ('', 'untried', 'dead') or coalesce(marked, 0) <> 0 or source = 'mine'"
    # A STATION WITH LINKS IS TOUCHED (12 October 2026, from an audit): deleting a duplicate fires its maps trigger and
    # takes its links with it, so a group where any row is linked is left as it is.
    if c.execute("select count(*) from sqlite_master where type = 'table' and name = 'maps'").fetchone()[0]:
        sTouched += " or prime in (select prime1 from maps where tbl1 = 'stations') or prime in (select prime2 from maps where tbl2 = 'stations')"
    # ONE STREAM, ONE STATION (15 October 2026). Rows merged only when stream and name both matched, and every one of
    # the 4,635 streams listed more than once in the 55,280-station catalog had differing names: a renaming (CJXK's
    # "K-Rock" and "Boom 95.3"), a station's own-language name beside its English one, "(AAC)" or "(low)" on one feed.
    # They play the same audio, so they are now one row. The row kept is a curated source's (SomaFM, ACB Media) before
    # Radio Browser's, then the most voted; every other name it went by joins its tags, so Keywords still finds it by
    # that name. A row with no stream merges only with one of the same name, as before. Doubled spaces in a name are
    # made single, so two names that differ only by spacing are one name.
    iSpaces, iMerged = mergeDuplicates(c, sTouched, logLine)
    dCount["spaces"] += iSpaces; dCount["merged"] += iMerged
    if bTemplate:
        dCount["mine"] = c.execute("delete from stations where source = 'mine'").rowcount
        lsPersonal = [s for s in ("plays", "last_played", "rating") if s in lsCols]
        if lsPersonal:
            dCount["personal"] = c.execute("update stations set " + ", ".join(s + " = NULL" for s in lsPersonal) + " where " + " or ".join("coalesce(%s,'') not in ('', '0')" % s for s in lsPersonal)).rowcount
        dCount["nameless"] = c.execute("delete from stations where coalesce(trim(name), '') = ''").rowcount
        for (sTable,) in c.execute("select name from sqlite_master where type = 'table' and name = 'sqlean_define'").fetchall():
            if c.execute("select count(*) from " + sTable).fetchone()[0] == 0: c.execute("drop table " + sTable); logLine("dropped the empty table " + sTable)
    c.commit()
    if bTemplate:
        c.execute("vacuum")
        # ONE FILE, NOTHING BESIDE IT (11 October 2026): the shipped copy is in the ordinary journal mode, not write-ahead
        # logging, so everything is in RadioTrail.db itself and no -wal or -shm file is needed or left behind.
        c.execute("pragma journal_mode=DELETE")
    c.close()
    say("Repaired: %d wrong article matches cleared for a fresh lookup, %d fields freed of markup, %d names freed of doubled spaces, %d duplicate rows merged%s." % (
        dCount["cleared"], dCount["markup"], dCount["spaces"], dCount["merged"],
        ("; for the shipped copy, %d of your own stations, %d plays or ratings and %d nameless rows removed" % (dCount["mine"], dCount["personal"], dCount["nameless"])) if bTemplate else ""))
    logLine("clean " + repr(dCount))
    return 0


# THE NAME A STATION USES ON THE AIR (10 December 2026, Jamal: RadioTrail would not find "Seattle Sports Radio" for a
# Seahawks game). Radio Browser named the station "KIRO 710 ESPN Seattle", its brand before 2022, and its slogan was
# the stream's "KIROAM", so nothing a listener sees said Seattle Sports, though Alexa found it by that name. Wikipedia's
# infobox keeps the current brand in its branding field -- "Seattle Sports 710" -- and the affiliations step, which
# already reads the box of every matched article, now files it: as a tag always, so Any Field, Keywords and the
# full-text index find it, and as the slogan when the slogan is empty or only repeats the call sign or the name, so the
# profile and the reader say it. A slogan a station or a listener wrote is never replaced, and the name is kept, since
# it is what Radio Browser and the listener's saved choices know the station by.
def brandItems(sValue):
    """The brands in an infobox branding field, one each; "Seattle Sports 710" gives one."""
    # A NOTE IN PARENTHESES IS NOT THE NAME (10 December 2026): KIRO-FM's box reads 'KIRO Newsradio 97.3 FM ("KIRO"
    # pronounced as "Cairo")', and the first reading filed all of it.
    sValue = re.sub(r"\s*\([^)]*\)", "", sValue or "")
    return [s.strip(' ."') for s in re.split(r"\s*[,;]\s*", sValue) if 2 < len(s.strip(' ."')) <= 60]

def isPlaceholderSlogan(sSlogan, sCall, sName):
    """True when a slogan says nothing of its own: empty, or only the call sign (with AM, FM or a stream suffix) or the name."""
    def letters(s): return re.sub(r"[^a-z0-9]", "", (s or "").lower())
    sHave = letters(sSlogan)
    if not sHave or sHave == letters(sName): return True
    sCallLetters = letters(sCall)
    return bool(sCallLetters) and re.fullmatch(re.escape(sCallLetters) + r"(am|fm|hd\d?)?(aac|mp3|sc)?", sHave) is not None

def applyBrand(c, iId, lsBrands):
    """Files a station's brands as tags, and the first as its slogan when the slogan is a placeholder. True on a change."""
    oRow = c.execute("select slogan, call_sign, name, tags from stations where station_id=?", (iId,)).fetchone()
    if not oRow: return False
    sSlogan, sCall, sName, sTags = [v or "" for v in oRow]
    # The first reading's brand with its note in parentheses goes, from the tags and the slogan alike.
    lsBrandsLower = [s.lower() for s in lsBrands]
    def noted(sLine): return "(" in sLine and re.sub(r"\s*\([^)]*\)", "", sLine).strip(' ."').lower() in lsBrandsLower
    sTags = "\n".join(s for s in sTags.split("\n") if not noted(s))
    if noted(sSlogan): sSlogan = lsBrands[0]
    sTagsNew = addLines(sTags, lsBrands)
    sSloganNew = lsBrands[0] if isPlaceholderSlogan(sSlogan, sCall, sName) and lsBrands[0].lower() not in sName.lower() else sSlogan
    if sTagsNew == sTags and sSloganNew == sSlogan: return False
    c.execute("update stations set slogan=?, tags=? where station_id=?", (sSloganNew, sTagsNew, iId))
    return True

def stampValue(sKey):
    """A value fetchStations keeps between builds in data\\RadioTrail.inix, or empty."""
    try:
        for sLine in open(twinsStampPath(), encoding="utf-8-sig"):
            m = re.match(r"\s*" + re.escape(sKey) + r"\s*=\s*(.*?)\s*$", sLine)
            if m: return m.group(1)
    except Exception: pass
    return ""

def noteStamp(sKey, sValue):
    """Sets one value in data\\RadioTrail.inix, keeping every other line."""
    sPath = twinsStampPath()
    try:
        lsLines = open(sPath, encoding="utf-8-sig").read().splitlines() if os.path.isfile(sPath) else ["; RadioTrail.inix -- what fetchStations keeps between builds.", "[RadioTrail]"]
        lsLines = [s for s in lsLines if not re.match(r"\s*" + re.escape(sKey) + r"\s*=", s)]
        if not any(s.strip().lower() == "[radiotrail]" for s in lsLines): lsLines.append("[RadioTrail]")
        lsLines.append(sKey + " = " + sValue)
        os.makedirs(os.path.dirname(sPath), exist_ok=True)
        with open(sPath, "w", encoding="utf-8-sig", newline="\r\n") as f: f.write("\n".join(lsLines) + "\n")
    except Exception: pass


def affiliations(sDb, logLine, say):
    """--affiliations: WHICH NETWORKS CARRY A STATION (11 October 2026). A listener asked for the station carrying his
    team's game, and a station rarely says so itself: KTMT in Medford carries the Seahawks, yet nothing in its stream
    or home page says Seahawks. Wikipedia's station infobox has an affiliations field -- "Seahawks Radio Network",
    "ESPN Radio" -- and step 4 now files it as tags. This step reads it for stations step 4 already matched, fifty
    articles a request, one request a second, so a catalog looked up before 11 October gains its networks in minutes
    rather than hours. Each affiliation becomes a tag, so Any Field and Keywords find "Seahawks"; nothing else
    changes, and a second run adds nothing new."""
    c = sqlite3.connect(sDb)
    c.execute("PRAGMA journal_mode=WAL")
    lsCols = set(r[1] for r in c.execute("pragma table_info(stations)"))
    if "wikipedia" not in lsCols:
        say("This copy has no wikipedia column. Run fetchStations --fresh first."); c.close(); return 1
    dByTitle = {}
    for iId, sUrl, sTags in c.execute("select station_id, wikipedia, tags from stations where wikipedia like 'http%'"):
        sTitle = urllib.parse.unquote(sUrl.rsplit("/wiki/", 1)[-1]).replace("_", " ")
        dByTitle.setdefault(sTitle, []).append(iId)
    lsTitles = sorted(dByTitle)
    if not lsTitles:
        say("No station here has its Wikipedia article yet; run fetchStations --official-only first."); c.close(); return 0
    iMinutes = max(1, -(-(len(lsTitles) // 50 + 1) * 2 // 60))
    say("Reading the affiliations of %d Wikipedia article%s, fifty a request, one request a second: about %d minute%s." % (len(lsTitles), "" if len(lsTitles) == 1 else "s", iMinutes, "" if iMinutes == 1 else "s"))
    iStations = iTags = iArticles = iBranded = 0
    for iStart in range(0, len(lsTitles), 50):
        lsBatch = lsTitles[iStart:iStart + 50]
        dParams = {"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main", "titles": "|".join(lsBatch)}
        lsPages = None
        for iTry in range(3):
            try:
                lsPages, sWhy = wikiPages(dParams)
                if sWhy: logLine("affiliations batch %d: %s" % (iStart // 50 + 1, sWhy))
                break
            except WikiRefused as oRefused:
                logLine("affiliations batch %d refused (%s); waiting %d seconds, as asked" % (iStart // 50 + 1, oRefused, oRefused.iWait)); time.sleep(oRefused.iWait)
        if lsPages is None:
            say("Wikipedia kept refusing, so the step stopped; run fetchStations --affiliations again later. Nothing is lost."); break
        for oPage in lsPages:
            sText = ""
            try: sText = oPage["revisions"][0]["slots"]["main"]["*"]
            except Exception:
                try: sText = oPage["revisions"][0].get("content", "") or oPage["revisions"][0].get("*", "")
                except Exception: pass
            dBox = infoboxFields(sText)
            lsItems = affiliationItems(dBox.get("affiliations", "") or dBox.get("network", ""))
            lsBrands = brandItems(dBox.get("branding", ""))
            for iId in dByTitle.get(oPage.get("title", ""), []):
                if lsBrands and applyBrand(c, iId, lsBrands): iBranded += 1; logLine("branding %d %s: %s" % (iId, oPage.get("title", ""), "; ".join(lsBrands)))
            if not lsItems: continue
            iArticles += 1
            for iId in dByTitle.get(oPage.get("title", ""), []):
                sHave = c.execute("select tags from stations where station_id=?", (iId,)).fetchone()[0] or ""
                sNew = addLines(sHave, lsItems)
                if sNew != sHave:
                    c.execute("update stations set tags=? where station_id=?", (sNew, iId))
                    iStations += 1; iTags += len(sNew.split("\n")) - len([s for s in sHave.split("\n") if s.strip()])
                    logLine("affiliations %d %s: %s" % (iId, oPage.get("title", ""), "; ".join(lsItems)))
        c.commit()
        time.sleep(dWikiPause)
    c.close()
    say("Affiliations: %d articles name networks; %d stations gained %d tags. Branding: %d stations gained the name they use on the air." % (iArticles, iStations, iTags, iBranded))
    noteStamp("BrandsRead2", datetime.date.today().isoformat())
    return 0


def importPlaylist(sDb, sPath, logLine, say):
    """The stations in an .m3u, .m3u8 or .pls file, added as the listener's
    own. A station whose name and address are already there is left alone."""
    if not os.path.isfile(sPath):
        say("No playlist at " + sPath); return 1
    sText = open(sPath, "rb").read().decode("utf-8-sig", "replace").replace("\r\n", "\n")
    lsRows = []
    if sPath.lower().endswith(".pls"):
        dFiles = {}; dTitles = {}
        for m in re.finditer(r"^\s*File(\d+)\s*=\s*(\S+)", sText, re.M | re.I): dFiles[m.group(1)] = m.group(2).strip()
        for m in re.finditer(r"^\s*Title(\d+)\s*=\s*(.+)$", sText, re.M | re.I): dTitles[m.group(1)] = m.group(2).strip()
        for k in sorted(dFiles, key=int): lsRows.append((dTitles.get(k, dFiles[k]), dFiles[k]))
    else:
        sTitle = ""
        for sLine in sText.split("\n"):
            sLine = sLine.strip()
            if not sLine: continue
            if sLine.upper().startswith("#EXTINF"):
                sTitle = sLine.split(",", 1)[1].strip() if "," in sLine else ""
            elif sLine.startswith("#"):
                continue
            else:
                lsRows.append((sTitle or sLine, sLine)); sTitle = ""
    lsRows = [(n, u) for n, u in lsRows if u.lower().startswith("http")]
    if not lsRows:
        say("No stream addresses in " + os.path.basename(sPath)); return 1
    c = sqlite3.connect(sDb)
    iAdded = iHad = 0
    for sName, sUrl in lsRows:
        if c.execute("select 1 from stations where stream_url = ? or (name = ? and source = 'mine')", (sUrl, sName)).fetchone():
            iHad += 1; continue
        c.execute("insert into stations (name, stream_url, source, source_id, status, last_seen) values (?,?,?,?,?,?)",
                  (sName, sUrl, "mine", "", "untried", datetime.date.today().isoformat()))
        iAdded += 1
        logLine("imported: %s -> %s" % (sName, sUrl))
    c.commit(); c.close()
    say("%d stations added from %s; %d were already here." % (iAdded, os.path.basename(sPath), iHad))
    return 0

def markDropped(sDb, sNow, logLine, say):
    """After a full catalog fetch: a Radio Browser station not seen today is
    dead -- unless the listener had set its status."""
    c = sqlite3.connect(sDb)
    iDead = c.execute("select count(*) from stations where source = 'Radio Browser' and last_seen < ? and coalesce(status,'') in ('', 'untried')", (sNow,)).fetchone()[0]
    c.execute("update stations set status = 'dead', edited = CURRENT_TIMESTAMP where source = 'Radio Browser' and last_seen < ? and coalesce(status,'') in ('', 'untried')", (sNow,))
    c.commit(); c.close()
    if iDead: say("%d stations the catalog no longer lists are marked dead; they stay in the table." % iDead)
    logLine("dropped marked dead: %d" % iDead)

def assess(sDb, logLine, say, bReadOnly=False):
    """How the database measures against what it is for: comprehensive --
    the whole catalog, recently; consistent -- every row playable, no litter;
    coherent -- the parts agree. Says a short report and returns what is
    still needed: catalog, enrich, official, each True or False."""
    c = sqlite3.connect(sDb)
    lsCols = set(r[1] for r in c.execute("pragma table_info(stations)"))
    def q(sSql):
        try: return c.execute(sSql).fetchone()[0] or 0
        except Exception: return 0
    iAll = q("select count(*) from stations")
    iPlayable = q("select count(*) from stations where stream_url like 'http%'")
    iDupUrl = q("select count(*) from (select stream_url from stations where stream_url <> '' group by stream_url having count(*) > 1)")
    sLastSeen = str(q("select max(last_seen) from stations where source = 'Radio Browser'") or "")
    iDaysOld = 999
    try: iDaysOld = (datetime.date.today() - datetime.date.fromisoformat(sLastSeen[:10])).days
    except Exception: pass
    iProbed = q("select count(*) from stations where coalesce(probed,'') <> ''") if "probed" in lsCols else 0
    iAnswered = q("select count(*) from stations where coalesce(slogan,'') <> '' or coalesce(description,'') <> ''") if "slogan" in lsCols else 0
    iTags = q("select count(*) from stations where coalesce(tags,'') <> ''")
    iNotes = q("select count(*) from stations where coalesce(notes,'') <> ''")
    iLitterGenre = q("select count(*) from stations where genre like '%://%'")
    iNumericName = q("select count(*) from stations where name glob '[0-9]*' and name not glob '*[a-zA-Z]*'")
    # A STATE WITHOUT A COUNTRY IS REPAIRED FROM THE CODE. The catalog gives a
    # country code for nearly every station, and the catalog itself says what
    # each code's country is called: the name most of that code's stations
    # carry. A record with a code and no name gets the name, and the check's
    # own number for this goes down instead of being reported every time.
    # REPORT-ONLY CHANGES NOTHING (12 October 2026, from an audit): --report reached this repair through assess and wrote
    # country names, so a run asked only to report could change the database. bReadOnly skips it.
    if bReadOnly: logLine("country repair skipped: report only")
    try:
        if bReadOnly: raise StopIteration
        dCode = {}
        for sCode, sName, iCount in c.execute("select countrycode, country, count(*) from stations where coalesce(countrycode,'') <> '' and coalesce(country,'') <> '' group by countrycode, country order by count(*)"):
            dCode[sCode] = sName  # the last row for a code is its most common name
        iRepaired = 0
        for iId, sCode in c.execute("select station_id, countrycode from stations where coalesce(country,'') = '' and coalesce(countrycode,'') <> ''").fetchall():
            if sCode in dCode:
                c.execute("update stations set country = ? where station_id = ?", (dCode[sCode], iId)); iRepaired += 1
        if iRepaired: c.commit(); say("  %d stations had a country code and no country name; the name is filled in from the code." % iRepaired)
    except StopIteration:
        pass
    except Exception as oError:
        logLine("country repair skipped: " + str(oError))
    iStateNoCountry = q("select count(*) from stations where coalesce(state,'') <> '' and coalesce(country,'') = ''")
    lsCall = []; iOfficial = 0; iCallNames = 0; iDash = 0
    if "call_sign" in lsCols:
        for r in c.execute("select name, coalesce(wikipedia,'') from stations where stream_url <> '' and countrycode in ('US','CA')"):
            if reCallSign.search(r[0] or ""):
                iCallNames += 1
                if r[1] == "": lsCall.append(r[0])
                elif r[1] == "-": iDash += 1
                else: iOfficial += 1
    c.close()
    def pct(a, b): return "%d%%" % (100 * a // b) if b else "0%"
    say("Quality check of " + os.path.basename(sDb) + ":")
    say("  Comprehensive: %d stations, catalog last fetched %s (%s)." % (iAll, sLastSeen[:10] or "never", ("%d days ago" % iDaysOld) if iDaysOld < 999 else "unknown"))
    say("  Consistent: %s playable (%d); %d stream addresses shared by more than one station; %d genres with litter; %d names that are only numbers." % (pct(iPlayable, iAll), iPlayable, iDupUrl, iLitterGenre, iNumericName))
    say("  Coherent: %d stations with a state but no country." % iStateNoCountry)
    say("  What the stations say: %s asked (%d), %s answered (%d); %s with tags, %s with notes." % (pct(iProbed, iAll), iProbed, pct(iAnswered, iAll), iAnswered, pct(iTags, iAll), pct(iNotes, iAll)))
    say("  Official record: %d US and Canadian names carry a call sign; %d have their record; %d found no safe article; %d not yet looked up. (--official-only --again asks about the unmatched ones again.)" % (iCallNames, iOfficial, iDash, len(lsCall)))
    bCatalog = iAll < 1000 or iDaysOld > 7
    bEnrich = (iAll - iProbed) > 0
    bOfficial = len(lsCall) > 0
    lsNeed = [s for s, b in (("the catalog", bCatalog), ("asking %d stations" % (iAll - iProbed), bEnrich), ("%d official records" % len(lsCall), bOfficial)) if b]
    say("  Needed: " + (", ".join(lsNeed) if lsNeed else "nothing. The database is as complete as its sources allow."))
    return {"catalog": bCatalog, "enrich": bEnrich, "official": bOfficial, "count": iAll}

def official(sDb, sCountry, iLimit, bAgain, logLine, say):
    """Step 4: the record behind the name, from Wikipedia's infobox."""
    c = sqlite3.connect(sDb)
    c.execute("PRAGMA journal_mode=WAL")
    lsCols = set(r[1] for r in c.execute("pragma table_info(stations)"))
    if "call_sign" not in lsCols:
        say("This copy has no columns for the official record. Run fetchStations --fresh first."); c.close(); return 1
    sWhere = "stream_url <> ''"
    lsArgs = []
    if not bAgain: sWhere += " and (wikipedia is null or wikipedia = '')"
    if sCountry: sWhere += " and country = ?"; lsArgs.append(sCountry)
    # Call signs are a North American habit in station names; a "KISS FM" in
    # Hamburg is not a licence. Only United States and Canadian stations are
    # looked up.
    sWhere += " and countrycode in ('US', 'CA')"
    lsRows = [r for r in c.execute("select station_id, name, notes, tags from stations where " + sWhere + " order by cast(votes as integer) desc", lsArgs)
              if reCallSign.search(r[1] or "")]
    if iLimit: lsRows = lsRows[:iLimit]
    if not lsRows:
        say("No station here with a call sign in its name is still unlooked-up."); c.close(); return 0
    say("Looking up %d stations with a call sign in their name on Wikipedia, one a second as it asks. About %d minutes; stop any time and the next run carries on." % (len(lsRows), max(1, len(lsRows) * 11 // 10 // 60)))
    oLock = threading.Lock(); lsOut = []; lsQueue = list(lsRows); iWritten = [0]; iFilled = [0]; bRefused = [False]
    def flush():
        with oLock:
            lsBatch = list(lsOut); del lsOut[:]
        for r, d, sWhy in lsBatch:
            # WHAT IS THERE NOW, NOT WHAT WAS READ AN HOUR AGO (12 October 2026, from an audit): notes and tags are read
            # again just before the write, so an edit made in DbDo while the defs ran is kept, not written over.
            iId = r[0]
            sDescription, sTags = [v or "" for v in c.execute("select description, tags from stations where station_id=?", (iId,)).fetchone()]
            if d:
                iFilled[0] += 1
                lsTagNew = [s.strip() for s in re.split(r"[,/;]", d.get("format", "")) if s.strip()] + affiliationItems(d.get("affiliations", ""))
                # THE ARTICLE'S PARAGRAPH GOES IN description (1 December 2026), after what the station says of itself;
                # it went into notes, which are the listener's.
                sDescriptionNew = sDescription
                if d.get("extract") and d["extract"][:60].lower() not in sDescription.lower():
                    sDescriptionNew = (sDescription + "\n\n" if sDescription else "") + d["extract"]
                c.execute("update stations set call_sign=?, frequency=?, city=?, owner=?, format=?, wikipedia=?, tags=?, description=?, edited=CURRENT_TIMESTAMP where station_id=?",
                          (d.get("call_sign",""), d.get("frequency",""), d.get("city",""), d.get("owner",""), d.get("format",""), d.get("wikipedia",""),
                           addLines(sTags, lsTagNew), sDescriptionNew, iId))
            elif d is not None:
                c.execute("update stations set wikipedia='-' where station_id=?", (iId,))
            logLine("official %d %s: %s" % (iId, (r[1] or "")[:40], ("; ".join("%s=%s" % (k, str(v)[:60]) for k, v in d.items()) + " [" + sWhy + "]") if d else ("refused, left for next time" if d is None else "no safe match [" + sWhy + "]")))
            iWritten[0] += 1
        if lsBatch: c.commit()
    def worker():
        while True:
            with oLock:
                if not lsQueue: return
                r = lsQueue.pop()
            sWhy = ""
            try:
                d, sWhy = officialStation(r[1] or "")
            except WikiRefused as oRefused:
                d = None; sWhy = "refused: %s; waited %d seconds, as asked" % (oRefused, oRefused.iWait)
                time.sleep(oRefused.iWait)
                with oLock: bRefused[0] = True
            with oLock: lsOut.append((r, d, sWhy))
            time.sleep(dWikiPause)
    lsThreads = [threading.Thread(target=worker, daemon=True) for _ in range(iWikiThreads)]
    for o in lsThreads: o.start()
    iSaid = 0
    try:
        while any(o.is_alive() for o in lsThreads):
            time.sleep(5); flush()
            if iWritten[0] - iSaid >= 200: say("  %d of %d" % (iWritten[0], len(lsRows))); iSaid = iWritten[0]
        flush()
    except KeyboardInterrupt:
        with oLock: del lsQueue[:]
        flush(); c.close()
        say("Stopped after %d stations; what was found is kept. Run fetchStations again to carry on." % iWritten[0]); return 0
    c.close()
    say("%d stations have their record from Wikipedia; %d had no safe match and were left as they were." % (iFilled[0], iWritten[0] - iFilled[0]))
    if bRefused[0]: say("Wikipedia refused some requests; those stations were left for the next run.")
    return 0

def probeStation(sUrl, sHomepage):
    """What one station says about itself: ICY headers off its stream, and the
    title and description off its home page. Returns a dict; keys absent when
    nothing was found."""
    d = {}
    if sUrl:
        try:
            oReq = urllib.request.Request(sUrl, headers={"User-Agent": sAgent, "Icy-MetaData": "1"})
            with urllib.request.urlopen(oReq, timeout=iProbeSeconds) as oResp:
                h = oResp.headers
                for sKey, sField in (("icy-name", "icy_name"), ("icy-description", "icy_description"), ("icy-genre", "icy_genre"), ("icy-url", "icy_url")):
                    sVal = repairedText((h.get(sKey) or "").strip())
                    if sVal: d[sField] = sVal
                sType = (h.get("Content-Type") or "").strip()
                if sType: d["content_type"] = sType
        except Exception:
            pass
    sPage = sHomepage or d.get("icy_url", "")
    if sPage and sPage.lower().startswith("http"):
        try:
            oReq = urllib.request.Request(sPage, headers={"User-Agent": sAgent})
            with urllib.request.urlopen(oReq, timeout=iProbeSeconds) as oResp:
                sHtml = oResp.read(65536).decode("utf-8", "replace")
            m = re.search(r"<title[^>]*>(.*?)</title>", sHtml, re.I | re.S)
            if m: d["page_title"] = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip()[:200]
            m = re.search(r'<meta[^>]+(?:name|property)=["\'](?:description|og:description)["\'][^>]+content=["\']([^"\']{3,500})', sHtml, re.I)
            if not m: m = re.search(r'<meta[^>]+content=["\']([^"\']{3,500})["\'][^>]+(?:name|property)=["\'](?:description|og:description)', sHtml, re.I)
            if m: d["page_description"] = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip()
            m = re.search(r'<meta[^>]+name=["\']keywords["\'][^>]+content=["\']([^"\']{3,500})', sHtml, re.I)
            if m: d["page_keywords"] = html.unescape(m.group(1)).strip()
        except Exception:
            pass
    return d

def enrich(sDb, sCountry, iLimit, bAgain, logLine, say):
    """Probe stations and file what they say about themselves, never touching
    the listener's fields."""
    c = sqlite3.connect(sDb)
    c.execute("PRAGMA journal_mode=WAL")
    lsCols = set(r[1] for r in c.execute("pragma table_info(stations)"))
    if "slogan" not in lsCols or "probed" not in lsCols:
        say("This copy of RadioTrail is older than the template and has nowhere to put what a station says. Run rebuildRadioTrail, or fetchStations --fresh, first.")
        c.close(); return 1
    sWhere = "stream_url <> ''"
    lsArgs = []
    if not bAgain: sWhere += " and (probed is null or probed = '')"
    if sCountry: sWhere += " and country = ?"; lsArgs.append(sCountry)
    sSql = "select station_id, stream_url, homepage, genre, slogan, description, tags, notes from stations where " + sWhere + " order by cast(votes as integer) desc"
    if iLimit: sSql += " limit %d" % iLimit
    lsRows = c.execute(sSql, lsArgs).fetchall()
    if not lsRows:
        say("Nothing to probe: every station here has been asked already. Add --again to ask them again."); c.close(); return 0
    say("Asking %d stations what they say about themselves, %d at a time. About %d minutes." % (len(lsRows), iProbeThreads, max(1, len(lsRows) * iProbeSeconds // iProbeThreads // 60)))
    oLock = threading.Lock(); lsOut = []; lsQueue = list(lsRows)
    sNow = datetime.datetime.now().strftime("%Y-%m-%d")
    iFilled = [0]; iWritten = [0]
    def flush():
        """Write what has come back so far. Called every few seconds, so a
        stop at any moment keeps everything asked up to then."""
        with oLock:
            lsBatch = list(lsOut); del lsOut[:]
        for r, d in lsBatch:
            # The fields are read again just before the write, so an edit made while the probes ran is kept.
            iId = r[0]
            sGenre, sSlogan, sDescrip, sTags, sNotes = [v or "" for v in c.execute("select genre, slogan, description, tags, notes from stations where station_id=?", (iId,)).fetchone()]
            lsParts = []
            for k in ("icy_description", "page_title", "page_description"):
                v = d.get(k, "")
                if v and v.lower() not in sDescrip.lower() and v not in lsParts: lsParts.append(v)
            sSloganNew = sSlogan or d.get("icy_description", "")[:200]
            sDescripNew = sDescrip
            if lsParts: sDescripNew = (sDescrip + "\n\n" if sDescrip else "") + "\n".join(lsParts)
            sGenreNew = sGenre
            for sWord in re.split(r"[,/;|]", d.get("icy_genre", "")):
                sWord = sWord.strip().lower()
                if sWord and sWord not in sGenreNew.lower(): sGenreNew = (sGenreNew + ", " if sGenreNew else "") + sWord
            if d: iFilled[0] += 1
            logLine("probe %d: %s" % (iId, "; ".join("%s=%s" % (k, v[:80]) for k, v in d.items()) or "nothing"))
            lsTagNew = [w.strip().lower() for w in re.split(r"[,/;|]", d.get("icy_genre", "")) if w.strip()]
            lsTagNew += [w.strip() for w in re.split(r"[,;]", d.get("page_keywords", "")) if w.strip() and len(w.strip()) <= 40][:20]
            # NOTES ARE THE LISTENER'S (1 December 2026): the page's description was also written into notes, repeating
            # description word for word in most stations; it now goes into description alone (lsParts above).
            c.execute("update stations set slogan=?, description=?, genre=?, tags=?, probed=?, edited=CURRENT_TIMESTAMP where station_id=?",
                      (sSloganNew, sDescripNew, sGenreNew, addLines(sTags, lsTagNew), sNow, iId))
            iWritten[0] += 1
        if lsBatch: c.commit()
    def worker():
        while True:
            with oLock:
                if not lsQueue: return
                r = lsQueue.pop()
            d = probeStation(r[1], r[2])
            with oLock: lsOut.append((r, d))
    lsThreads = [threading.Thread(target=worker, daemon=True) for _ in range(iProbeThreads)]
    for o in lsThreads: o.start()
    iSaid = 0
    try:
        while any(o.is_alive() for o in lsThreads):
            time.sleep(5)
            flush()
            if iWritten[0] - iSaid >= 500: say("  %d of %d" % (iWritten[0], len(lsRows))); iSaid = iWritten[0]
        flush()
    except KeyboardInterrupt:
        with oLock: del lsQueue[:]
        flush(); c.close()
        say("Stopped after %d stations; what they said is kept. Run fetchStations again to carry on with the rest." % iWritten[0])
        return 0
    c.close()
    say("%d stations answered with something; %d said nothing. Keywords now finds what they said." % (iFilled[0], iWritten[0] - iFilled[0]))
    return 0

def resolveMirrors(logLine):
    """Every current Radio Browser mirror, from DNS, shuffled; the known list
    when DNS gives nothing."""
    lsHosts = []
    try:
        lsSeen = set()
        for _oFamily, _oType, _oProto, _sCanon, oAddr in socket.getaddrinfo(sAllHosts, 443, 0, socket.SOCK_STREAM):
            sIp = str(oAddr[0])
            if sIp in lsSeen: continue
            lsSeen.add(sIp)
            try:
                sHost = socket.gethostbyaddr(sIp)[0]
            except OSError:
                continue
            if sHost and sHost not in lsHosts: lsHosts.append(sHost)
    except OSError as oError:
        logLine("DNS for %s failed: %s" % (sAllHosts, oError))
    lsServers = ["https://" + s for s in lsHosts]
    random.shuffle(lsServers)
    if not lsServers: lsServers = list(lsCatalogServers)
    logLine("mirrors: " + ", ".join(lsServers))
    return lsServers

def firstStreamFromPls(sText):
    """File1=... out of a .pls playlist, or empty."""
    oHit = re.search(r"^\s*File1\s*=\s*(\S+)", sText, re.M | re.I)
    return oHit.group(1).strip() if oHit else ""

def fetchSomaFm(logLine, say):
    """The SomaFM channels as rows for the stations table."""
    oReq = urllib.request.Request(sSomaChannels, headers={"User-Agent": sAgent, "Accept": "application/json"})
    with urllib.request.urlopen(oReq, timeout=30) as oResp:
        dDoc = json.loads(oResp.read().decode("utf-8"))
    lsRows = []
    for d in dDoc.get("channels", []):
        sTitle = (d.get("title") or "").strip()
        sId = (d.get("id") or "").strip()
        if not sTitle or not sId: continue
        lsPlay = [p for p in d.get("playlists", []) if isinstance(p, dict)]
        def rank(p):
            sF = str(p.get("format", "")).lower(); sQ = str(p.get("quality", "")).lower()
            return (lsSomaFormats.index(sF) if sF in lsSomaFormats else 9,
                    lsSomaQuality.index(sQ) if sQ in lsSomaQuality else 9)
        sStream = ""
        if lsPlay:
            pBest = min(lsPlay, key=rank)
            sPls = str(pBest.get("url", "")).strip()
            if sPls:
                sStream = sPls
                try:
                    oReq = urllib.request.Request(sPls, headers={"User-Agent": sAgent})
                    with urllib.request.urlopen(oReq, timeout=20) as oResp:
                        sDirect = firstStreamFromPls(oResp.read().decode("utf-8", "replace"))
                    if sDirect: sStream = sDirect
                except Exception as oError:
                    logLine("pls for %s not resolved, keeping the playlist address: %s" % (sId, oError))
        if not sStream: continue
        lsRows.append({
            "name": "SomaFM " + sTitle, "stream_url": sStream, "homepage": "https://somafm.com/" + sId + "/",
            "country": "The United States Of America", "countrycode": "US", "state": "", "language": "english",
            "genre": ", ".join(s.strip() for s in str(d.get("genre", "")).split("|") if s.strip()),
            "codec": "MP3", "bitrate": "", "votes": "", "clicks": str(d.get("listeners") or ""),
            "source": "SomaFM", "source_id": "somafm:" + sId, "description": (d.get("description") or "").strip(),
        })
    say("SomaFM: %d channels" % len(lsRows))
    return lsRows
iPage = 10000
dPause = 0.5

# NETWORKS WITH NO ROUND-THE-CLOCK STREAM (26 November 2026, Jamal: does RadioTrail have Westwood One Sports?). A
# network that streams only while a game is on fails the catalog's check most of the time, so Radio Browser's
# hidebroken leaves it out, though hundreds of stations here carry it and name it in their tags. Each gets one record
# of its own: source "network", no stream address (Play Media says so), its web site as homepage, and tags that match
# its affiliates', so Keywords on "Westwood One" finds the network beside the stations that air it. Added where missing
# by every run, the build's --conventions included; a field a listener changed is never overwritten.
lNetworks = [
    {"name": "Westwood One Sports", "homepage": "https://www.westwoodonesports.com/", "genre": "Sports",
     "language": "English", "countrycode": "US",
     "description": "Westwood One's national play-by-play network: the NFL, college football, the NCAA basketball tournaments and more. Its games stream at its web site, and on the stations that carry it, only while a game is on, so it has no stream address here.",
     "tags": "Westwood One\nplay-by-play\nNFL\nNCAA\ngame-day streams"},
]

def addNetworks(c):
    """Adds each network in lNetworks that is not here yet; returns how many were added."""
    lsCols = set(r[1] for r in c.execute("pragma table_info(stations)"))
    if "source" not in lsCols: return 0
    sUs = (c.execute("select country from stations where countrycode = 'US' and coalesce(country,'') <> '' group by country order by count(*) desc limit 1").fetchone() or ["The United States Of America"])[0]
    iAdded = 0
    for d in lNetworks:
        if c.execute("select 1 from stations where lower(trim(name)) = lower(?) and coalesce(stream_url, '') = ''", (d["name"],)).fetchone(): continue
        dRow = dict(d); dRow["country"] = sUs; dRow["source"] = "network"; dRow["status"] = "untried"; dRow["stream_url"] = ""
        lsUse = [k for k in dRow if k in lsCols]
        c.execute("insert into stations (%s) values (%s)" % (", ".join(quotedName(k) for k in lsUse), ", ".join("?" for _ in lsUse)), [dRow[k] for k in lsUse])
        iAdded += 1
    return iAdded


# A DEAD TWIN JOINS ITS LIVE ONE (26 November 2026, from Mushroom Escape: two records, one on the station's new server
# and one on the address it left). Records with the same name and the same home page but different streams are
# usually one station's feeds at two bitrates, and both stay. When one of them no longer answers and another does,
# the dead one is a stream the station moved away from: it joins the live one -- its tags and notes added, as the
# duplicate merge does -- and goes. A stream is asked twice, a minute apart, before it counts as dead, so a moment's
# outage loses nothing; a group where none answers is left alone; and a record a listener touched is never merged.
# The build runs this when the last check is over thirty days old (--twins-due), about five minutes for the 3,000
# streams involved, forty at a time; the date is kept in data\RadioTrail.inix.
def streamAnswers(sUrl):
    """True when the stream address answers with a success code."""
    try:
        oReq = urllib.request.Request(sUrl, headers={"User-Agent": sAgent, "Icy-MetaData": "1"})
        with urllib.request.urlopen(oReq, timeout=iProbeSeconds) as oResp:
            return 200 <= getattr(oResp, "status", 200) < 400
    except Exception:
        return False

def answering(lsUrls, say, sWhat):
    """The set of addresses that answer, asked iProbeThreads at a time, with a line of progress about every ten seconds."""
    setYes = set(); lsQueue = list(lsUrls); oLock = threading.Lock(); dDone = {"n": 0}
    def work():
        while True:
            with oLock:
                if not lsQueue: return
                sUrl = lsQueue.pop()
            bYes = streamAnswers(sUrl)
            with oLock:
                dDone["n"] += 1
                if bYes: setYes.add(sUrl)
    lThreads = [threading.Thread(target=work, daemon=True) for _ in range(min(iProbeThreads, max(1, len(lsUrls))))]
    for t in lThreads: t.start()
    nLast = time.time()
    while any(t.is_alive() for t in lThreads):
        time.sleep(0.5)
        if time.time() - nLast >= 10:
            nLast = time.time(); say("  %s: %d of %d asked" % (sWhat, dDone["n"], len(lsUrls)))
    return setYes

def twinsStampPath():
    return os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "RadioTrail.inix")

def twinsLastChecked():
    try:
        for sLine in open(twinsStampPath(), encoding="utf-8-sig"):
            m = re.match(r"\s*TwinsChecked\s*=\s*(\d{4}-\d\d-\d\d)", sLine)
            if m: return datetime.date.fromisoformat(m.group(1))
    except Exception: pass
    return None

def noteTwinsChecked():
    # ONE KEY AT A TIME (10 December 2026): this wrote the whole file, which would have dropped BrandsRead.
    noteStamp("TwinsChecked", datetime.date.today().isoformat())

# LANGUAGE CODES WHEN THE WORDS ARE BLANK (2 December 2026). Radio Browser keeps a station's language twice: as the
# words its submitter typed (language) and as ISO 639 codes (languagecodes). Thousands of stations left the words blank
# but have the codes, so filtering on "english" missed them. When the words are blank, the codes are read as names,
# in Radio Browser's own lower-case style; a code not in the table is kept as it is, which still says something.
dLanguageCodes = {"en": "english", "es": "spanish", "fr": "french", "de": "german", "it": "italian", "pt": "portuguese",
                  "nl": "dutch", "ru": "russian", "pl": "polish", "el": "greek", "tr": "turkish", "ar": "arabic",
                  "zh": "chinese", "ja": "japanese", "ko": "korean", "hi": "hindi", "ur": "urdu", "bn": "bengali",
                  "pa": "punjabi", "ta": "tamil", "te": "telugu", "ml": "malayalam", "mr": "marathi", "gu": "gujarati",
                  "kn": "kannada", "sw": "swahili", "zu": "zulu", "xh": "xhosa", "af": "afrikaans", "yo": "yoruba",
                  "ha": "hausa", "ig": "igbo", "am": "amharic", "so": "somali", "tl": "tagalog", "fil": "filipino",
                  "ms": "malay", "id": "indonesian", "th": "thai", "vi": "vietnamese", "fa": "persian", "he": "hebrew",
                  "uk": "ukrainian", "ro": "romanian", "hu": "hungarian", "cs": "czech", "sk": "slovak", "sv": "swedish",
                  "no": "norwegian", "da": "danish", "fi": "finnish", "ga": "irish", "cy": "welsh", "gd": "scottish gaelic",
                  "mi": "maori", "sm": "samoan", "to": "tongan", "fj": "fijian", "ne": "nepali", "si": "sinhala"}

# Names a station's language words often use besides the English names above: the language's own name, a regional
# variety, a common spelling without accents. Each is read as the code of its language.
dLanguageWords = {"castellano": "es", "español": "es", "espanol": "es", "português": "pt", "portugues": "pt",
                  "brazilian portuguese": "pt", "deutsch": "de", "français": "fr", "francais": "fr", "italiano": "it",
                  "nederlands": "nl", "american english": "en", "british english": "en", "australian english": "en",
                  "canadian english": "en", "canadian french": "fr", "mandarin": "zh", "cantonese": "yue",
                  "mexican spanish": "es", "latin american spanish": "es", "farsi": "fa", "russkiy": "ru", "русский": "ru",
                  "ελληνικά": "el", "türkçe": "tr", "polski": "pl", "svenska": "sv", "norsk": "no", "dansk": "da",
                  "suomi": "fi", "magyar": "hu", "čeština": "cs", "română": "ro", "kiswahili": "sw", "pidgin": "pcm",
                  "nigerian pidgin": "pcm", "pigeon english": "pcm", "gaelic": "gd", "irish gaelic": "ga", "māori": "mi",
                  "serbian": "sr", "croatian": "hr", "bosnian": "bs", "bulgarian": "bg", "slovenian": "sl",
                  "slovene": "sl", "catalan": "ca", "català": "ca", "basque": "eu", "galician": "gl", "lithuanian": "lt",
                  "latvian": "lv", "estonian": "et", "icelandic": "is", "albanian": "sq", "macedonian": "mk",
                  "armenian": "hy", "georgian": "ka", "azerbaijani": "az", "kazakh": "kk", "uzbek": "uz",
                  "belarusian": "be", "luxembourgish": "lb", "maltese": "mt", "romania": "ro", "română": "ro",
                  "românä": "ro", "hrvatski": "hr", "srpski": "sr", "slovenčina": "sk", "kurdish": "ku", "pashto": "ps",
                  "sindhi": "sd", "burmese": "my", "khmer": "km", "lao": "lo", "mongolian": "mn", "tibetan": "bo",
                  "hawaiian": "haw", "creole": "ht", "haitian creole": "ht", "lingala": "ln", "shona": "sn",
                  "kinyarwanda": "rw", "luganda": "lg", "oromo": "om", "tigrinya": "ti", "wolof": "wo", "twi": "tw",
                  "akan": "ak", "esperanto": "eo", "latin": "la", "yiddish": "yi", "assamese": "as", "odia": "or",
                  "oriya": "or", "konkani": "kok", "bhojpuri": "bho", "kashmiri": "ks", "malagasy": "mg",
                  "русский": "ru", "українська": "uk", "عربي": "ar", "العربية": "ar", "中文": "zh", "日本語": "ja",
                  "한국어": "ko", "हिन्दी": "hi", "bangla": "bn", "bahasa indonesia": "id", "bahasa melayu": "ms",
                  "francaise": "fr", "française": "fr"}

def languageCodesFrom(sLanguage):
    """A station's language words ("english, hindi") as ISO 639 codes ("en,hi"); "" when no word names a language. A
    two- or three-letter word that is already a code in the table stays as it is."""
    dByName = {v: k for k, v in dLanguageCodes.items()}
    lsCodes = []
    for sWord in re.split(r"[,;/|]|\band\b", str(sLanguage or "").lower()):
        sWord = re.sub(r"\s+", " ", sWord).strip(" .-_#")
        if not sWord: continue
        sCode = dByName.get(sWord) or dLanguageWords.get(sWord) or (sWord if sWord in dLanguageCodes else "")
        # A code with its region, such as pt-br or en_gb, is the language's code.
        mRegion = re.match(r"^([a-z]{2,3})[-_][a-z]{2,4}$", sWord)
        if not sCode and mRegion and mRegion.group(1) in dLanguageCodes: sCode = mRegion.group(1)
        if not sCode:
            # A language named with its region or a label: "español argentina", "português (brasil)", "язык: русский".
            # The words after a colon, then the first word before a bracket, a dash or a full stop, are tried.
            sTail = sWord.split(":")[-1].strip()
            sHead = re.split(r"[\s(.\-]+", sTail.strip())[0] if sTail.strip() else ""
            sCode = dByName.get(sTail) or dLanguageWords.get(sTail) or dByName.get(sHead) or dLanguageWords.get(sHead) or ""
        if sCode and sCode not in lsCodes: lsCodes.append(sCode)
    return ",".join(lsCodes)

def codesFromCodes(sCodes):
    """Radio Browser's languagecodes ("en, HI") tidied as stored here ("en,hi"); only letters, two or three of them."""
    lsCodes = []
    for sCode in str(sCodes or "").replace(";", ",").split(","):
        sCode = sCode.strip().lower()
        if re.match(r"^[a-z]{2,3}$", sCode) and sCode not in lsCodes: lsCodes.append(sCode)
    return ",".join(lsCodes)

def languageFromCodes(sCodes):
    """Radio Browser's languagecodes ("en,hi") as names ("english, hindi"); "" when there are none."""
    lsNames = []
    for sCode in str(sCodes or "").replace(";", ",").split(","):
        sCode = sCode.strip().lower()
        if not sCode: continue
        sName = dLanguageCodes.get(sCode, sCode)
        if sName not in lsNames: lsNames.append(sName)
    return ", ".join(lsNames)

def mergeDeadTwins(sDb, logLine, say):
    """Merges each dead stream into a live twin of the same name and home page; returns 0, or 1 on failure."""
    c = sqlite3.connect(sDb)
    try:
        sTouched = "coalesce(rating,'') <> '' or coalesce(plays,'') not in ('', '0') or coalesce(status,'') not in ('', 'untried', 'dead') or coalesce(marked, 0) <> 0 or source = 'mine'"
        sKey = "lower(trim(name)) || char(31) || lower(rtrim(homepage, '/'))"
        lGroups = c.execute("select " + sKey + " from stations where coalesce(stream_url,'') like 'http%' and coalesce(homepage,'') <> '' group by 1 having count(distinct stream_url) > 1").fetchall()
        dRows = {}
        for (sGroup,) in lGroups:
            dRows[sGroup] = c.execute("select station_id, stream_url, tags, notes, (" + sTouched + ") from stations where " + sKey + " = ? and coalesce(stream_url,'') like 'http%' order by (coalesce(source, '') = 'Radio Browser'), cast(votes as integer) desc, station_id", (sGroup,)).fetchall()
        lsUrls = sorted(set(r[1] for l in dRows.values() for r in l))
        say("Twins: asking %d streams that share a name and home page, %d at a time; about %d min." % (len(lsUrls), iProbeThreads, max(1, len(lsUrls) * iProbeSeconds // iProbeThreads // 60 + 1)))
        setYes = answering(lsUrls, say, "Twins")
        lsNo = [u for u in lsUrls if u not in setYes]
        if lsNo:
            time.sleep(60)
            setYes |= answering(lsNo, say, "Twins, asked again")
        logLine("twins: %d groups, %d streams, %d answered" % (len(dRows), len(lsUrls), len(setYes)))
        iMerged = 0
        for sGroup, lRows in dRows.items():
            if any(r[4] for r in lRows): continue
            lLive = [r for r in lRows if r[1] in setYes]; lDead = [r for r in lRows if r[1] not in setYes]
            if not lLive or not lDead: continue
            iKeep, sTags, sNotes = lLive[0][0], lLive[0][2] or "", lLive[0][3] or ""
            for r in lDead:
                sTags = addLines(sTags, [t for t in (r[2] or "").split("\n") if t.strip()])
                if r[3] and r[3].strip() and r[3].strip()[:60].lower() not in sNotes.lower(): sNotes = (sNotes + "\n\n" if sNotes else "") + r[3].strip()
                c.execute("delete from stations where station_id = ?", (r[0],))
                logLine("twins: merged %d (%s, no answer) into %d (%s)" % (r[0], r[1], iKeep, lLive[0][1]))
                iMerged += 1
            c.execute("update stations set tags = ?, notes = ?, edited = CURRENT_TIMESTAMP where station_id = ?", (sTags or None, sNotes or None, iKeep))
        c.commit()
        say("Twins: %d dead %s merged into a live one." % (iMerged, "stream" if iMerged == 1 else "streams"))
        noteTwinsChecked()
        return 0
    except Exception as oError:
        say("Twins could not be checked: %s" % oError); logLine("ERROR twins " + repr(oError)); return 1
    finally:
        c.close()


def templatePath():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "RadioTrail.db")

def buildFromSchema(sDb, sSchema):
    """A new, empty RadioTrail at sDb built from RadioTrail.schema: its tables, indexes, triggers, defs and views,
    and no stations. THE TEMPLATE CAN BE MADE FROM SOURCE (12 October 2026): RadioTrail.db was then kept out of
    git, and an audit found a clean checkout had no way to make one, since this script could only copy it. The
    repository carries the catalog now too, and the schema remains the way to build one from source. The build writes the schema from the real database (scripts\\checkTemplates --schema RadioTrail), and
    with no database to copy, the catalog fetch that follows fills this one."""
    import sqlite3
    os.makedirs(os.path.dirname(sDb), exist_ok=True)
    with open(sSchema, encoding="utf-8-sig") as f: sText = f.read()
    cNew = sqlite3.connect(sDb)
    try:
        cNew.executescript(sText)
        cNew.commit()
    finally:
        cNew.close()
    print("Built an empty RadioTrail at " + sDb + " from " + os.path.basename(sSchema) + "; the stations come next.")
    return True

def copyCompanions(sDb):
    """The template's companion files beside a new copy at sDb. RadioTrail.inix, its settings, comes with every new copy
    as it always has; each Report-<Name>.md report comes only when the folder has none of that name, so a report the
    listener has edited is kept. BOTH PATHS BRING THEM (12 October 2026, from an audit): a database built from the
    schema returned before the settings were copied, so it opened without them."""
    import shutil
    sFrom, sTo = os.path.dirname(templatePath()), os.path.dirname(sDb)
    # REPORT FILES (11 December 2026): the reports are Report-<Name>.md files now, each brought when the copy lacks it.
    lsReports = [s for s in os.listdir(sFrom) if s.lower().startswith("report-") and s.lower().endswith(".md")] if os.path.isdir(sFrom) else []
    for sName, bAlways in [("RadioTrail.inix", True)] + [(s, False) for s in lsReports]:
        sSource, sTarget = os.path.join(sFrom, sName), os.path.join(sTo, sName)
        if os.path.isfile(sSource) and os.path.normcase(os.path.abspath(sSource)) != os.path.normcase(os.path.abspath(sTarget)) and (bAlways or not os.path.isfile(sTarget)):
            shutil.copy2(sSource, sTarget)
    return True

def copyTemplate(sDb):
    """A new copy of the template at sDb, with its companion files beside it. With no template database to copy, one is
    built from RadioTrail.schema beside this script."""
    import shutil
    sTemplate = templatePath()
    if not os.path.isfile(sTemplate):
        sSchema = os.path.join(os.path.dirname(sTemplate), "RadioTrail.schema")
        if not os.path.isfile(sSchema):
            print("No RadioTrail.db beside this script to copy from, and no RadioTrail.schema to build one from."); return False
        if not buildFromSchema(sDb, sSchema): return False
        copyCompanions(sDb)
        return True
    os.makedirs(os.path.dirname(sDb), exist_ok=True)
    shutil.copy2(sTemplate, sDb)
    copyCompanions(sDb)
    print("Made your copy of RadioTrail at " + sDb)
    return True

def setAside(sDb):
    """The copy at sDb becomes RadioTrail-old-<date and time>.db beside it.
    NOTHING SET ASIDE IS EVER DELETED (9 October 2026): this once named every
    old copy RadioTrail-old.db and removed the previous one, so a second
    set-aside could delete a database of sixty thousand stations kept from the
    first. Each now keeps its own dated name. Returns True when it was set
    aside, False when it was not --
    and the caller must not make a new copy over a database that is still
    there. THE WRITE-AHEAD LOG IS NEVER DELETED: a note committed a moment
    ago may live only there. The database is checkpointed, which folds the
    log into the main file and removes it, before the file is moved (audit
    of 8 October 2026)."""
    sOld = os.path.join(os.path.dirname(sDb), "RadioTrail-old-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".db")
    try:
        c = sqlite3.connect(sDb)
        try: c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        finally: c.close()
    except Exception as oError:
        print("Could not checkpoint the database before setting it aside: " + str(oError)); return False
    try:
        for sSide in ("-wal", "-shm"):
            if os.path.isfile(sDb + sSide):
                # Still here after the checkpoint: it goes with its database, not away.
                os.replace(sDb + sSide, sOld + sSide)
        os.rename(sDb, sOld)
        print("The old copy is now " + sOld)
        return True
    except Exception as oError:
        print("Could not set the old copy aside: " + str(oError)); return False

def migrateShape(sDb):
    """THE COPY CATCHES UP IN PLACE (12 October 2026, from an audit). An older copy was set aside whole and a new one
    made, on the belief that nobody's work was in it -- but its notes, favourites, marks and added stations are work,
    and a backup nobody finds is not keeping them. A copy whose stations table has rows now gains the template's missing
    columns in place, each with the template's type and default, after a dated backup is made. True when the copy now
    has the template's shape; False, with nothing changed, when it has no rows to keep or lacks a column that cannot be
    added in place (a stored generated column), and the caller sets it aside as before."""
    import shutil
    try:
        cT = sqlite3.connect(templatePath())
        lWant = [r for r in cT.execute("pragma table_xinfo(stations)")]
        cT.close()
        cD = sqlite3.connect(sDb)
        setHave = set(r[1] for r in cD.execute("pragma table_xinfo(stations)"))
        iRows = cD.execute("select count(*) from stations").fetchone()[0] if setHave else 0
        cD.close()
    except Exception as oError:
        print("Could not compare the copy with the template: " + str(oError)); return False
    lMissing = [r for r in lWant if r[1] not in setHave]
    if not setHave or iRows == 0: return False
    if any(r[6] for r in lMissing):
        print("The copy lacks a column that cannot be added in place (" + ", ".join(r[1] for r in lMissing if r[6]) + "), so it is set aside instead."); return False
    sBackup = os.path.join(os.path.dirname(sDb), "RadioTrail-before-update-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".db")
    try:
        cD = sqlite3.connect(sDb)
        try: cD.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        finally: cD.close()
        shutil.copy2(sDb, sBackup)
        cD = sqlite3.connect(sDb)
        try:
            # descrip became description (1 December 2026): renamed, so a copy keeps what its stations said.
            if "descrip" in setHave and "description" not in setHave:
                cD.execute('ALTER TABLE stations RENAME COLUMN descrip TO description')
                lMissing = [r for r in lMissing if r[1] != "description"]
            for r in lMissing:
                sAdd = 'ALTER TABLE stations ADD COLUMN "%s" %s' % (r[1].replace('"', '""'), r[2] or "TEXT")
                if r[4] is not None: sAdd += " DEFAULT " + str(r[4])
                if r[3] and r[4] is not None: sAdd += " NOT NULL"
                cD.execute(sAdd)
            cD.commit()
        finally:
            cD.close()
    except Exception as oError:
        print("Could not bring the copy up to date in place: " + str(oError) + ". The copy was left as it was; a backup is at " + sBackup); return False
    print("Brought your copy up to date in place, keeping its %d stations: added %s. A backup of the copy as it was is at %s." % (iRows, ", ".join(r[1] for r in lMissing), sBackup))
    return True

def sameShape(sDb):
    """True when the copy's stations table has every column the template's
    has. An empty file or an older copy answers False."""
    try:
        cT = sqlite3.connect(templatePath()); lsWant = set(r[1] for r in cT.execute("pragma table_info(stations)")); cT.close()
        cD = sqlite3.connect(sDb); lsHave = set(r[1] for r in cD.execute("pragma table_info(stations)")); cD.close()
        return bool(lsHave) and lsWant <= lsHave
    except Exception:
        return False

def playlistsIn(lsFolders):
    """Every .m3u, .m3u8 and .pls file at the top of each folder, newest first."""
    lsFound = []
    for sFolder in lsFolders:
        if not sFolder or not os.path.isdir(sFolder): continue
        for sName in os.listdir(sFolder):
            sPath = os.path.join(sFolder, sName)
            if os.path.isfile(sPath) and os.path.splitext(sName)[1].lower() in (".m3u", ".m3u8", ".pls"): lsFound.append(sPath)
    return sorted(set(lsFound), key=lambda s: -os.path.getmtime(s))


def personalFolders():
    """The folders a downloaded playlist usually lands in: Downloads, Documents and Desktop, OneDrive's included."""
    sHome = os.path.expanduser("~")
    lsOut = []
    for sRoot in (sHome, os.environ.get("OneDrive", "")):
        if sRoot: lsOut += [os.path.join(sRoot, s) for s in ("Downloads", "Documents", "Desktop")]
    return lsOut


def main():
    """A PLAIN RUN MAKES THE BEST CATALOG (11 October 2026): every step the check finds wanting, then the networks each
    matched article names, so one command, with no options, leaves the copy as complete as the sources allow -- the one
    DbDo's installer ships. Any option runs as before."""
    lsArgs = sys.argv[1:]
    lsOptions = [s for s in lsArgs if s.startswith("--")]
    lsDbArgs = [s for s in lsArgs if not s.startswith("--")]
    if not lsOptions:
        print("First, repairs: wrong article matches, leaked markup and duplicate rows.")
        mainCore(lsDbArgs + ["--clean"])
    iCode = mainCore(lsArgs)
    if iCode == 0 and not lsOptions:
        print("Last, the networks each matched Wikipedia article names, such as a team's radio network.")
        iCode = mainCore([s for s in lsArgs if not s.startswith("--")] + ["--affiliations"])
        if iCode == 0:
            print("Then the networks with no stream of their own, and dead streams merged into their live twins.")
            mainCore([s for s in lsArgs if not s.startswith("--")] + ["--twins"])
        # AND THE REPAIRS ONCE MORE (11 October 2026): the defs and the affiliations write after the first pass, and
        # the defs switch the copy to write-ahead logging; this pass leaves the shipped copy one file, clean.
        print("Finally, the repairs once more, over what this run added.")
        mainCore(lsDbArgs + ["--clean"])
    return iCode


def mainCore(lsArgs):
    sDb = ""
    sCountry = ""
    sSource = "all"
    iLimit = 0
    bCatalogOnly = False
    bEnrichOnly = False
    bOfficialOnly = False
    bNoOfficial = False
    bReportOnly = False
    bForce = False
    bConventionsOnly = False
    bAffiliations = False
    bClean = False
    bSourcesOnly = False
    bWorld = False
    bEnglishOnly = False
    bRestoreDue = False
    bWorldDue = False
    bTwins = False
    bTwinsDue = False
    bBrandsDue = False
    bHistory = False
    bHistoryDue = False
    sImport = ""
    bAgain = False
    bFresh = False
    i = 0
    while i < len(lsArgs):
        sArg = lsArgs[i]
        if sArg == "--country" and i + 1 < len(lsArgs): sCountry = lsArgs[i + 1]; i += 2; continue
        if sArg == "--limit" and i + 1 < len(lsArgs): iLimit = int(lsArgs[i + 1]); i += 2; continue
        if sArg == "--source" and i + 1 < len(lsArgs): sSource = lsArgs[i + 1].lower(); i += 2; continue
        if sArg in ("--catalog-only", "--no-enrich"): bCatalogOnly = True; i += 1; continue
        if sArg in ("--enrich-only", "--enrich"): bEnrichOnly = True; i += 1; continue
        if sArg == "--official-only": bOfficialOnly = True; i += 1; continue
        if sArg == "--no-official": bNoOfficial = True; i += 1; continue
        if sArg in ("--report", "--report-only"): bReportOnly = True; i += 1; continue
        if sArg == "--force": bForce = True; i += 1; continue
        if sArg == "--import":
            # A PLAYLIST NEED NOT BE NAMED (11 October 2026): "--import" alone finds every .m3u, .m3u8 and .pls file in
            # Downloads, Documents and Desktop; a folder after it means every playlist in that folder; a file, that
            # file. (It was skipped in silence at first, then refused; neither helped someone with no file in mind.)
            if i + 1 >= len(lsArgs) or lsArgs[i + 1].startswith("--"):
                sImport = "*"; i += 1; continue
            sImport = lsArgs[i + 1]; i += 2; continue
        if sArg == "--fresh": bFresh = True; i += 1; continue
        if sArg == "--again": bAgain = True; i += 1; continue
        if sArg == "--conventions": bConventionsOnly = True; i += 1; continue
        if sArg == "--affiliations": bAffiliations = True; i += 1; continue
        if sArg == "--clean": bClean = True; i += 1; continue
        if sArg == "--sources-only": bSourcesOnly = True; i += 1; continue
        if sArg == "--world": bWorld = True; i += 1; continue
        if sArg == "--english-only": bEnglishOnly = True; i += 1; continue
        if sArg == "--restore-due": bRestoreDue = True; i += 1; continue
        if sArg == "--world-due": bWorld = True; bWorldDue = True; i += 1; continue
        if sArg == "--twins": bTwins = True; i += 1; continue
        if sArg == "--twins-due": bTwins = True; bTwinsDue = True; i += 1; continue
        if sArg == "--brands-due": bAffiliations = True; bBrandsDue = True; i += 1; continue
        if sArg == "--history": bHistory = True; i += 1; continue
        if sArg == "--history-due": bHistory = True; bHistoryDue = True; i += 1; continue
        if sArg.startswith("-"):
            print("Unknown option %s, so nothing was done. Read the top of fetchStations.py for the options." % sArg); return 2
        sDb = sArg; i += 1
    if not sDb:
        # IN THE DEVELOPMENT TREE, THE TEMPLATE ITSELF (9 October 2026). Run from a project -- templates\RadioTrail
        # under a folder that holds DbDo.cs -- the stations go into the RadioTrail.db beside this script, the one the
        # installer ships, so every user gets the whole catalog and clearing DbDo's local folder cannot lose hours
        # of fetching. Run from an installed DbDo, whose folder is not writable, they go into the user's own copy
        # under %LOCALAPPDATA%, as before.
        sHere = os.path.dirname(os.path.abspath(__file__))
        sProjectDir = os.path.dirname(os.path.dirname(sHere))
        bInProject = os.path.isfile(os.path.join(sProjectDir, "DbDo.cs")) and os.access(sHere, os.W_OK)
        sDb = os.path.join(sHere, "RadioTrail.db") if bInProject else os.path.join(os.environ.get("LOCALAPPDATA", ""), "DbDo", "data", "RadioTrail", "RadioTrail.db")
        # YOUR STATIONS GO TO YOUR COPY, NEVER THE TEMPLATE (11 October 2026): the template is what DbDo's installer
        # ships, so stations imported from a person's own playlists, marked "mine", would go to everyone.
        if sImport and bInProject:
            sDb = os.path.join(os.environ.get("LOCALAPPDATA", ""), "DbDo", "data", "RadioTrail", "RadioTrail.db")
            bInProject = False
        print("Stations go into " + sDb + (" (the development tree's template)" if bInProject else " (your own copy)"))
    elif sImport and os.path.normcase(os.path.abspath(sDb)) == os.path.normcase(os.path.join(os.path.dirname(os.path.abspath(__file__)), "RadioTrail.db")):
        print("That is the template DbDo's installer ships, and your own stations must not go to everyone. Run --import without a database, and they go to your own copy.")
        return 2
    if bWorldDue:
        # NOT DUE, NOT A WORD (2 December 2026), as --twins-due: the build asks every time, and a reading under
        # thirty days old returns at once, before a log is opened or a line is printed.
        dtWorld = worldLastRead(sDb)
        if dtWorld and (datetime.date.today() - dtWorld).days < iWorldDays: return 0
    if bBrandsDue:
        # MONTHLY, AND AT ONCE THE FIRST TIME (10 December 2026): the affiliations step, which now also files each
        # station's branding, runs when data\RadioTrail.inix has no BrandsRead date or one over thirty days old.
        # BrandsRead2 (10 December 2026): a new key, so the reading that drops notes in parentheses runs at once.
        sRead = stampValue("BrandsRead2")
        try: bRecent = bool(sRead) and (datetime.date.today() - datetime.date.fromisoformat(sRead)).days < 30
        except ValueError: bRecent = False
        if bRecent: return 0
    if bTwinsDue:
        # NOT DUE, NOT A WORD (26 November 2026): the build asks every time, so a check made in the last thirty days
        # returns at once, before a log is opened or a line is printed, keeping the build's console short.
        dtLast = twinsLastChecked()
        if dtLast and (datetime.date.today() - dtLast).days < 30: return 0
    if bConventionsOnly:
        # --conventions (9 October 2026): only the Trail indexes and triggers, added where missing, then stop. DbDo's
        # build runs this on the development tree's RadioTrail, so a catalog restored or fetched before the triggers
        # existed meets the database check without a fetch.
        if not os.path.isfile(sDb):
            print("No database at " + sDb + "; nothing to do."); return 0
        cConventions = sqlite3.connect(sDb)
        try:
            iAdded = ensureConventions(cConventions) + addNetworks(cConventions); cConventions.commit()
        finally:
            cConventions.close()
        print("Trail conventions for %s: %d added." % (sDb, iAdded)); return 0
    if not os.path.isfile(sDb):
        # NO COPY YET? MAKE ONE from the template beside this script, rather
        # than sending the person away to open it in DbDo and come back.
        if not copyTemplate(sDb): return 1
    elif not sameShape(sDb) and not migrateShape(sDb):
        # THE COPY IS NOT THIS TEMPLATE'S SHAPE and could not be brought up to
        # date in place: an empty file left by a failed start, a table with no
        # rows, or a column only a new table can have. It is set aside under a
        # dated name and a clean one made. A copy with stations to keep is
        # migrated in place first (migrateShape), so this is the last resort.
        if not setAside(sDb):
            print("The copy was left as it is; nothing was replaced."); return 1
        if not copyTemplate(sDb): return 1
    # THE LOG GOES IN THE PROJECT'S logs FOLDER when the script runs from a
    # project -- C:\DbDo\logs, two levels above templates\RadioTrail -- because
    # that is where every other Homer log of the project is gathered from. When
    # the script runs from an installed copy, whose folder is not writable, the
    # log goes with the program's own under %LOCALAPPDATA%\DbDo\logs. Either way
    # the path is said FIRST, so nobody finishes a two-hour run and then looks
    # for a file that was somewhere else all along (5 October 2026).
    sProject = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sLogDir = os.path.join(sProject, "logs")
    try:
        os.makedirs(sLogDir, exist_ok=True)
        sProbe = os.path.join(sLogDir, ".write-test"); open(sProbe, "w").close(); os.remove(sProbe)
    except Exception:
        sLogDir = os.path.join(os.environ.get("LOCALAPPDATA", ""), "DbDo", "logs")
    os.makedirs(sLogDir, exist_ok=True)
    sLog = os.path.join(sLogDir, "RadioTrail-fetch-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".log")
    oLog = open(sLog, "a", encoding="utf-8")   # two runs in one second share a log rather than one erasing the other
    def logLine(s): oLog.write(s + "\n"); oLog.flush()
    def say(s): print(s); logLine("CONSOLE: " + s)
    print("Log: " + sLog)
    logLine("fetchStations started " + datetime.datetime.now().isoformat())
    logLine("Script: " + os.path.abspath(__file__) + " | Python " + sys.version.split()[0] + " | " + sys.platform)
    logLine("Command line: " + " ".join(sys.argv) + " | working folder: " + os.getcwd())
    logLine("Database: " + sDb + " | source: " + sSource + " | country: " + (sCountry or "(all)") + " | limit: " + str(iLimit or "(none)"))

    if sImport:
        if sImport == "*": lsLists = playlistsIn(personalFolders()); sWhere = "Downloads, Documents and Desktop"
        elif os.path.isdir(sImport): lsLists = playlistsIn([sImport]); sWhere = sImport
        else: lsLists = [sImport]; sWhere = ""
        if not lsLists:
            say("No playlist was found in %s. A playlist is an .m3u, .m3u8 or .pls file; a station's Listen link often downloads one. Save it there, or name it after --import." % sWhere)
            say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return 0
        say("Importing %d playlist%s into your own copy." % (len(lsLists), "" if len(lsLists) == 1 else "s"))
        iCode = 0
        for sList in lsLists:
            say("From " + sList + ":")
            iCode = max(iCode, importPlaylist(sDb, sList, logLine, say))
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    if bHistory:
        iCode = histories(sDb, iHistoryBuildSeconds if bHistoryDue else 0, bAgain, logLine, say)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    if bTwins:
        cNetworks = sqlite3.connect(sDb)
        try:
            iNetworks = addNetworks(cNetworks); cNetworks.commit()
        finally:
            cNetworks.close()
        if iNetworks: say("Networks with no stream of their own: %d added." % iNetworks)
        iCode = mergeDeadTwins(sDb, logLine, say)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    if bClean:
        bTemplate = os.path.normcase(os.path.abspath(sDb)) == os.path.normcase(templatePath())
        iCode = cleanCopy(sDb, bTemplate, logLine, say)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    if bAffiliations:
        iCode = affiliations(sDb, logLine, say)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    if bOfficialOnly:
        iCode = official(sDb, sCountry, iLimit, bAgain, logLine, say)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    if bEnrichOnly:
        iCode = enrich(sDb, sCountry, iLimit, bAgain, logLine, say)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    if bRestoreDue:
        iCode = restoreDue(sDb, logLine, say)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    if bEnglishOnly:
        iCode = englishOnly(sDb, logLine, say)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    if bWorld:
        iCode = worldSources(sDb, logLine, say, bForce=not bWorldDue, sLog=sLog)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    if bSourcesOnly:
        iCode = otherSources(sDb, logLine, say, bForce=True, sLog=sLog)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    # THE CHECK COMES FIRST, AND FETCHING FOLLOWS ONLY WHERE IT SAYS. A copy
    # that already holds the whole catalog, recently fetched, every station
    # asked and every call sign looked up, needs nothing; one that is partly
    # done gets the parts it lacks; --force runs everything regardless.
    dNeed = assess(sDb, logLine, say, bReadOnly=bReportOnly)
    if bReportOnly:
        if dNeed["catalog"] or dNeed["enrich"] or dNeed["official"]:
            say("This was the report only. To fetch what is needed, run fetchStations with no arguments.")
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return 0
    # THE OPTIONS COME BEFORE THE SHORTCUT (12 October 2026, from an audit): with a current catalog, this shortcut ran
    # even when --fresh asked for a clean copy, enriched under --catalog-only, and dropped --limit. --fresh now goes on
    # to the fresh start below; --catalog-only asks nothing further; --limit is passed on.
    if not bForce and not bFresh and not dNeed["catalog"]:
        say("The catalog is current; skipping to what is still needed.")
        iCode = 0
        if bCatalogOnly:
            say("Catalog only was asked for, so no station is asked and no call sign looked up.")
            say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return 0
        if dNeed["enrich"]:
            say("Asking the stations not yet asked.")
            iCode = enrich(sDb, sCountry, iLimit, bAgain, logLine, say)
        if iCode == 0 and dNeed["official"] and not bNoOfficial:
            say("Looking up the call signs not yet looked up.")
            iCode = official(sDb, sCountry, iLimit, bAgain, logLine, say)
        if iCode == 0 and not sCountry and not iLimit: iCode = otherSources(sDb, logLine, say, bForce=bForce, sLog=sLog)
        if iCode == 0 and not sCountry and not iLimit: iCode = worldSources(sDb, logLine, say, bForce=bForce, sLog=sLog)
        if iCode == 0 and (dNeed["enrich"] or dNeed["official"]):
            say("Done. The report afterwards:")
            assess(sDb, logLine, say)
        say("The log is " + sLog); logLine("finished " + datetime.datetime.now().isoformat()); return iCode
    # A COPY NOBODY HAS MARKED UP IS REPLACED, not merged: a clean start gives
    # every field the template has. One with a status, a rating, a note or a
    # tag in it is yours, and is refreshed in place.
    if not bFresh and os.path.isfile(sDb):
        try:
            cPeek = sqlite3.connect(sDb)
            iMine = cPeek.execute("select count(*) from stations where (status is not null and status not in ('', 'untried')) or coalesce(rating,'') <> '' or coalesce(notes,'') <> '' or coalesce(tags,'') <> ''").fetchone()[0]
            cPeek.close()
            if iMine == 0: bFresh = True
            else: print("Your copy has %d stations you have marked up, so it is kept and refreshed; --fresh would replace it." % iMine)
        except Exception:
            bFresh = True
    if bFresh and os.path.isfile(sDb) and os.path.normcase(os.path.abspath(sDb)) == os.path.normcase(templatePath()) and not os.path.isfile(os.path.join(os.path.dirname(templatePath()), "RadioTrail.schema")):
        # THE TEMPLATE IS NEVER MOVED ASIDE WITH NOTHING TO REBUILD IT FROM (12 October 2026, from an audit): a fresh
        # start on the template itself set it aside and then had no template to copy, leaving no RadioTrail.db at all.
        # With RadioTrail.schema beside it, an empty one is built and the catalog fetched into it; without, nothing moves.
        print("A fresh start would set the template aside with no RadioTrail.schema to rebuild it from, so nothing was changed. Run DbDo's build once; it writes the schema.")
        return 1
    if bFresh and os.path.isfile(sDb):
        # A FRESH START: the old copy set aside as RadioTrail-old.db, and a new
        # copy made from the template at once. (Setting aside without copying
        # left an empty database on 5 October 2026, and the catalog then had
        # no table to land in.)
        if not setAside(sDb):
            print("The copy was left as it is; nothing was replaced."); return 1
        if not copyTemplate(sDb): return 1
    try:
        cConventions = sqlite3.connect(sDb)
        iConventions = ensureConventions(cConventions)
        cConventions.close()
        logLine("Trail conventions: %d index or trigger added" % iConventions if iConventions == 1 else "Trail conventions: %d indexes and triggers added" % iConventions)
    except Exception as oError:
        logLine("Trail conventions could not be checked: %s" % oError)
    say("Step 1 of 4: the copy is " + ("fresh from the template." if bFresh else "in place."))
    say("Step 2 of 4: the catalog.")

    # ---- fetch ----
    lsStations = []
    lsRows = []
    if sSource in ("all", "somafm"):
        try:
            lsRows.extend(fetchSomaFm(logLine, say))
        except Exception as oError:
            say("SomaFM did not answer: %s" % oError); logLine("ERROR somafm " + str(oError))
    if sSource == "somafm":
        iCode = mergeRows(sDb, lsRows, logLine, say, sLog)
        if iCode != 0 or bCatalogOnly: return iCode
        iCode = enrich(sDb, sCountry, 0, bAgain, logLine, say)
        if iCode != 0 or bNoOfficial: return iCode
        return official(sDb, sCountry, 0, bAgain, logLine, say)
    sServer = ""
    for sTry in resolveMirrors(logLine):
        try:
            oReq = urllib.request.Request(sTry + "/json/stats", headers={"User-Agent": sAgent})
            with urllib.request.urlopen(oReq, timeout=20) as oResp:
                json.loads(oResp.read().decode("utf-8"))
            sServer = sTry; break
        except Exception as oError:
            logLine("server %s not answering: %s" % (sTry, oError))
    if not sServer:
        say("None of the Radio Browser servers answered. Is the computer online? The log names each attempt.")
        return 1
    logLine("Using " + sServer)
    say("Fetching the catalog from Radio Browser. A full catalog is about 75 MB and takes a minute.")
    iOffset = 0
    bCatalogComplete = False
    while True:
        dQuery = {"hidebroken": "true", "limit": str(iPage), "offset": str(iOffset), "order": "votes", "reverse": "true"}
        sUrl = sServer + "/json/stations"
        if sCountry:
            sUrl = sServer + "/json/stations/bycountryexact/" + urllib.parse.quote(sCountry)
        sUrl += "?" + urllib.parse.urlencode(dQuery)
        logLine("GET " + sUrl)
        oReq = urllib.request.Request(sUrl, headers={"User-Agent": sAgent})
        try:
            with urllib.request.urlopen(oReq, timeout=120) as oResp:
                lsPage = json.loads(oResp.read().decode("utf-8"))
        except Exception as oError:
            say("The fetch stopped at %d stations: %s" % (len(lsStations), oError)); logLine("ERROR " + str(oError))
            break
        logLine("  %d stations in this page" % len(lsPage))
        lsStations.extend(lsPage)
        say("  %d so far" % len(lsStations))
        if len(lsPage) < iPage: bCatalogComplete = True; break
        if iLimit and len(lsStations) >= iLimit: break
        iOffset += iPage
        time.sleep(dPause)
    if iLimit: lsStations = lsStations[:iLimit]
    if not lsStations and not lsRows:
        say("No stations came back; nothing was changed."); return 1
    sNow = datetime.datetime.now().strftime("%Y-%m-%d")
    for d in lsStations:
        sUuid = (d.get("stationuuid") or "").strip()
        if not sUuid: continue
        lsRows.append({
            "name": (d.get("name") or "").strip(),
            "stream_url": (d.get("url_resolved") or d.get("url") or "").strip(),
            # the address as submitted, when it differs from the stream it
            # resolved to: a playlist that still works after a stream moves
            "playlist_url": (d.get("url") or "").strip() if (d.get("url") or "").strip() != (d.get("url_resolved") or "").strip() else "",
            "homepage": (d.get("homepage") or "").strip(),
            "country": (d.get("country") or "").strip(),
            "state": (d.get("state") or "").strip(),
            "language": (d.get("language") or "").strip() or languageFromCodes(d.get("languagecodes")),
            "languagecode": codesFromCodes(d.get("languagecodes")) or languageCodesFrom(d.get("language")),
            # A tag that is an address, a number alone, or longer than a phrase
            # is catalog litter, not a genre; it stays out of the row.
            "genre": ", ".join(s.strip() for s in (d.get("tags") or "").split(",")
                               if s.strip() and "://" not in s and not s.strip().replace(".", "").isdigit() and len(s.strip()) <= 40),
            "codec": (d.get("codec") or "").strip(),
            "bitrate": str(d.get("bitrate") or ""),
            "votes": str(d.get("votes") or ""),
            "clicks": str(d.get("clickcount") or ""),
            "trend": str(d.get("clicktrend") or ""),
            "hls": "yes" if str(d.get("hls") or "0") not in ("0", "", "False", "false") else "",
            "countrycode": (d.get("countrycode") or "").strip(),
            "last_check": (d.get("lastchecktime_iso8601") or d.get("lastchecktime") or "")[:10],
            "source": "Radio Browser",
            "source_id": sUuid,
            "tags": "\n".join(s.strip() for s in (d.get("tags") or "").split(",") if s.strip() and "://" not in s and len(s.strip()) <= 40),
        })
    iCode = mergeRows(sDb, lsRows, logLine, say, sLog)
    # DROPPED STATIONS ARE MARKED ONLY AFTER A COMPLETE FETCH: one that reached
    # the catalog's last page, with no country and no limit. A fetch that
    # stopped on page two would otherwise mark the rest of the catalog dead
    # (audit of 8 October 2026). And never when the catalog came back far
    # smaller than what is here, which is a catalog fault, not sixty thousand
    # deaths.
    if iCode == 0 and bCatalogComplete and not sCountry and not iLimit and sSource in ("all", "radiobrowser"):
        try:
            cCount = sqlite3.connect(sDb); iHave = cCount.execute("select count(*) from stations where source = 'Radio Browser'").fetchone()[0]; cCount.close()
        except Exception: iHave = 0
        if iHave == 0 or len(lsStations) * 2 >= iHave:
            markDropped(sDb, datetime.date.today().strftime("%Y-%m-%d"), logLine, say)
        else:
            say("The catalog came back with %d stations against %d here; nothing was marked dead." % (len(lsStations), iHave)); logLine("markDropped skipped: catalog far smaller than the table")
    elif iCode == 0 and not bCatalogComplete and not sCountry and not iLimit:
        say("The fetch did not reach the catalog's end, so no station was marked dead."); logLine("markDropped skipped: incomplete fetch")
    if iCode != 0 or bCatalogOnly: return iCode
    say("Step 3 of 4: asking each station what it says about itself. Stop at any time; the next run carries on.")
    iCode = enrich(sDb, sCountry, 0, bAgain, logLine, say)
    if iCode != 0 or bNoOfficial: return iCode
    say("Step 4 of 4: the official record, from Wikipedia, for stations with a call sign in their name.")
    iCode = official(sDb, sCountry, 0, bAgain, logLine, say)
    if iCode == 0 and not sCountry and not iLimit: iCode = otherSources(sDb, logLine, say, bForce=True, sLog=sLog)
    if iCode == 0 and not sCountry and not iLimit: iCode = worldSources(sDb, logLine, say, bForce=bForce, sLog=sLog)
    if iCode == 0:
        say("Done. The report afterwards:")
        assess(sDb, logLine, say)
    return iCode

# ---------------------------------------------------------------- iHeartRadio (12 November 2026)
# WHY IT IS HERE. BlindRadio, a player by a blind developer, browses several station directories besides Radio
# Browser. Of them, iHeartRadio's station list adds the most to RadioTrail's English stations: for about a thousand
# United States broadcast stations it gives the call letters, frequency, market, genres, the station's own slogan and
# its official stream, where a Radio Browser address is often a stale copy. TuneIn was weighed and left out: its
# "subtext" is mostly what is playing now, not a slogan, and its genres are codes needing one lookup per station.
# Online Radio Box's song histories would mean reading each station's web page.
#
# HOW IT WORKS, AND WHAT IT NEVER TOUCHES. Its station list is not an official interface, so it is probed first; an
# answer of any other shape is logged and the step is skipped, never the run. A station already here with the same
# call sign gains only what it lacks -- call sign, frequency, city, state, home page, slogan, playlist address -- and
# its genres and "iHeartRadio" added to its tags; its stream, status, rating and notes stay as they are. A station not
# here comes in through mergeRows, like any catalog station, with iHeartRadio as its source. The step runs once a
# month in fetchStations' usual run, and alone with --sources-only.

sIHeartApi = "https://api.iheart.com/api/v2/content/liveStations"
iIHeartPage = 500
iSourcesDays = 30
lsSpanishGenres = ("spanish", "latino", "latin", "regional mexican", "tejano", "mexican", "tropical")


def iHeartGet(dParams, logLine):
    sUrl = sIHeartApi + "?" + urllib.parse.urlencode(dParams)
    oReq = urllib.request.Request(sUrl, headers={"User-Agent": sAgent, "Accept": "application/json"})
    with urllib.request.urlopen(oReq, timeout=60) as oResp:
        sBody = oResp.read().decode("utf-8", "replace")
    logLine("GET %s -> %d characters" % (sUrl, len(sBody)))
    return json.loads(sBody)


def callBase(sCall):
    """WHTZ-FM -> WHTZ: the letters a station's name or call sign column would carry."""
    return re.sub(r"[-\s]?(FM|AM|HD\d?|DB)$", "", (sCall or "").strip().upper())


def iHeartRow(d):
    """One iHeartRadio station as a RadioTrail catalog row."""
    dStreams = d.get("streams") or {}
    sStream = dStreams.get("secure_shoutcast_stream") or dStreams.get("shoutcast_stream") or ""
    bHls = False
    if not sStream:
        sStream = dStreams.get("secure_hls_stream") or dStreams.get("hls_stream") or ""
        bHls = bool(sStream)
    lsGenres = [g.get("name", "").strip() for g in (d.get("genres") or []) if isinstance(g, dict) and g.get("name")]
    dMarket = ((d.get("markets") or [{}])[0]) or {}
    sFreq = " ".join(s for s in (str(d.get("freq") or "").strip(), str(d.get("band") or "").strip()) if s)
    bSpanish = any(any(w in g.lower() for w in lsSpanishGenres) for g in lsGenres)
    return {"source": "iHeartRadio", "source_id": "iheart:%s" % d.get("id"), "name": (d.get("name") or "").strip(),
            "slogan": (d.get("description") or "").strip(), "genre": ", ".join(lsGenres), "country": "United States",
            "countrycode": "US", "state": (dMarket.get("stateAbbreviation") or "").strip(), "city": (dMarket.get("city") or "").strip(),
            "call_sign": (d.get("callLetters") or "").strip(), "frequency": sFreq, "homepage": (d.get("website") or "").strip(),
            "stream_url": sStream, "playlist_url": dStreams.get("pls_stream") or "", "hls": "yes" if bHls else "",
            "language": "Spanish" if bSpanish else "English", "languagecode": "es" if bSpanish else "en",
            "tags": "\n".join(["iHeartRadio"] + lsGenres)}


def otherSources(sDb, logLine, say, bForce=False, sLog=""):
    """The iHeartRadio step. Returns 0 unless the database itself could not be written."""
    c = sqlite3.connect(sDb)
    try:
        oLast = c.execute("select content from files where name = 'iHeartRadio checked'").fetchone()
        if oLast and not bForce:
            iDays = (datetime.date.today() - datetime.date.fromisoformat(str(oLast[0])[:10])).days
            if iDays < iSourcesDays:
                logLine("iHeartRadio was read %d days ago; read again after %d" % (iDays, iSourcesDays)); return 0
    except Exception as oError:
        logLine("iHeartRadio's last reading could not be read: %s" % oError)
    finally:
        c.close()
    say("iHeartRadio: its United States stations, for call signs, frequencies, slogans and official streams.")
    try:
        dProbe = iHeartGet({"countryCode": "US", "limit": 1}, logLine)
        if not isinstance(dProbe, dict) or not isinstance(dProbe.get("hits"), list):
            raise ValueError("an answer of another shape: " + str(dProbe)[:300])
    except Exception as oError:
        logLine("iHeartRadio PROBE FAILED: %s" % oError)
        say("iHeartRadio's station list did not answer as expected, so this step was skipped; the log has its answer.")
        return 0
    lsHits, iOffset, iTotal = [], 0, int(dProbe.get("total") or 0)
    while len(lsHits) < 20000:
        try: dPage = iHeartGet({"countryCode": "US", "limit": iIHeartPage, "offset": iOffset}, logLine)
        except Exception as oError:
            logLine("iHeartRadio page at %d failed: %s" % (iOffset, oError)); break
        lsPage = [d for d in (dPage.get("hits") or []) if isinstance(d, dict)]
        if not lsPage: break
        lsHits.extend(lsPage)
        iOffset += len(lsPage)
        if iTotal and iOffset >= iTotal: break
        time.sleep(1)
    # ONE OF EACH (12 November 2026): iHeartRadio's pages listed 578 of 4,215 stations twice, so the count said before
    # the merge was 578 too high. A station's id is kept once, before anything is counted.
    dById = {}
    for d in lsHits: dById.setdefault(str(d.get("id")), d)
    if len(dById) < len(lsHits): logLine("iHeartRadio: %d stations listed more than once; one of each kept" % (len(lsHits) - len(dById)))
    lsHits = list(dById.values())
    logLine("iHeartRadio: %d stations read (it reports %d)" % (len(lsHits), iTotal))
    if not lsHits:
        say("iHeartRadio answered with no stations, so nothing was changed."); return 0
    c = sqlite3.connect(sDb)
    dByCall = {}
    for iId, sCall, sName in c.execute("select station_id, call_sign, name from stations where coalesce(source,'') <> 'iHeartRadio'"):
        if sCall: dByCall.setdefault(callBase(sCall), iId)
        for sWord in re.findall(r"\b([KW][A-Z]{2,3})\b", sName or ""): dByCall.setdefault(sWord, iId)
    lsNew, iFilled = [], 0
    lsFill = ("call_sign", "frequency", "city", "state", "homepage", "slogan", "playlist_url")
    for d in lsHits:
        dRow = iHeartRow(d)
        if not dRow["name"] or not (dRow["stream_url"] or dRow["playlist_url"]): continue
        iId = dByCall.get(callBase(dRow["call_sign"])) if dRow["call_sign"] else None
        if iId is None:
            lsNew.append(dRow); continue
        oHave = c.execute("select %s, tags from stations where station_id = ?" % ", ".join(lsFill), (iId,)).fetchone()
        dSet = {k: dRow[k] for k, v in zip(lsFill, oHave[:-1]) if not (v or "").strip() and dRow.get(k)}
        sTags = addLines(oHave[-1], dRow["tags"].split("\n"))
        if dSet or sTags != (oHave[-1] or ""):
            dSet["tags"] = sTags
            c.execute("update stations set %s where station_id = ?" % ", ".join(k + " = ?" for k in dSet), list(dSet.values()) + [iId])
            iFilled += 1
    if not c.execute("select 1 from defs where tbl = 'stations' and fld = 'source' and val = 'iHeartRadio'").fetchone():
        iOrdinal = (c.execute("select max(ordinal) from defs where tbl = 'stations' and fld = 'source'").fetchone()[0] or 0) + 1
        c.execute("insert into defs (tbl, fld, val, ordinal, src) values ('stations', 'source', 'iHeartRadio', ?, 'RadioTrail')", (iOrdinal,))
    c.execute("delete from files where name = 'iHeartRadio checked'")
    c.execute("insert into files (name, kind, content) values ('iHeartRadio checked', 'date', ?)", (datetime.date.today().isoformat(),))
    c.commit(); c.close()
    say("iHeartRadio: %d %s already here gained what %s lacked; %d not here %s added." % (iFilled, "station" if iFilled == 1 else "stations",
        "it" if iFilled == 1 else "they", len(lsNew), "is" if len(lsNew) == 1 else "are"))
    logLine("iHeartRadio: %d matched and filled, %d new" % (iFilled, len(lsNew)))
    return mergeRows(sDb, lsNew, logLine, say, "") if lsNew else 0


# ---------------------------------------------------------------- English only in the shipped template (2 December 2026)
# WHY. Jamal, 2 December 2026: "Although I want that capability for users, I only wish to distribute English language
# only stations." A filter on India had played Hindi, Tamil and Malayalam stations. RadioTrail's table holds a station
# in any language, with its ISO 639 languagecode, and a listener's own copy keeps whatever its listener fetches or
# imports. The template that DbDo's installer ships and the library publishes holds English stations only.
#
# HOW A STATION IS JUDGED, in this order; the first rule that applies decides (englishVerdict; revised 4 December 2026):
#   1. Its language codes, where the source gave them: dropped when they lack en. When they include en, a station is
#      still dropped when its name names another language or a language-bound music (bollywood, bhajan, tamil,
#      latino), or its name is written only in a script other than Latin; "Bol Punjabi Radio", coded English and
#      Punjabi, is mostly Punjabi. Such a word in its genre drops it too, unless its own text reads English in a country
#      where English is the main broadcast language. Such a word only in its tags does not drop it.
#   2. No codes: the word "english" keeps it; another language's word in its name or genre drops it, as does a name in
#      another script, or such a word in its tags outside the English-speaking countries.
#   3. Still undecided: its own slogan, description and name, read by textLanguage for twenty languages, decide.
#   4. Then its home page: the language its title and description read as, or else the one its html tag declares.
#      A declared language other than English drops it; a declared English keeps it in an English-speaking country.
#   5. Last, its country: kept in a country where English is the main broadcast language (dMajorityEnglish), dropped
#      elsewhere for want of evidence. A Kenyan or Indian station with nothing else to go on is as likely to be in
#      Swahili or Hindi.
# What is never touched: a station of the listener's own (source "mine"), or one with a status, rating or note.
#
# WHEN. The build runs fetchStations --english-only on the development tree's template after the world sources and
# before the histories, so no history is fetched for a station that would go. The world sources skip a non-English
# candidate before asking its stream, when the database is the template. A full catalog fetch into the template
# brings every language back; the next build takes the others out again. --english-only on another database applies
# the same rule there, for a listener who wants it; it is never applied to anyone's copy otherwise.

# WHAT THE 4 DECEMBER 2026 REVIEW CHANGED. Jamal asked why the template fell from about 53,700 stations to 17,377, and
# whether the sweep was too broad. It was mostly right: of the 52,340 stations before it, about 35,000 were in German,
# French, Russian, Chinese, Greek, Spanish and other languages, coded so by their own submitters. But three things
# took out English stations that should have stayed:
#   1. iHeartRadio tags hundreds of its American stations "Spanish", and a submitter tagged C-SPAN "spanish pop", so
#      KPRC, WDAE and C-SPAN, coded English, were left out. A word in the tags alone no longer outweighs an English
#      code; a word in the name still does, and one in the genre does unless the station's own text reads English in
#      a country where English is the main broadcast language.
#   2. textLanguage counted English "a", "as", "do" and "in" as Portuguese or Italian, so Bay Smooth Jazz read as
#      Portuguese. Words a language shares with English are no longer counted for it.
#   3. dMajorityEnglish lacked South Africa, Nigeria, Ghana and others, so 5FM, Heart FM and Cool FM Lagos were left
#      out for want of evidence. They are added. Kenya, Uganda, Tanzania, the Philippines, Malaysia, Singapore,
#      Pakistan and India are not: English is official there, but a sample of their uncoded stations was mostly in
#      Swahili, Luganda, Tagalog, Malay, Mandarin, Urdu or Hindi, so those stay judged by their own words.
# THE SLOGAN AS A PROXY (Jamal, 4 December 2026: "If no language tag can be found for a station, can you analyze its
# official slogan and detect the language?"). textLanguage now reads the name, slogan and description for twenty
# languages by words each uses and English does not, so a short slogan such as "Tu música, tu radio" can decide.
# And where even that says nothing, the station's home page is asked what language it declares (homepageLanguages).
dMajorityEnglish = set(("US GB IE AU NZ CA JM BB BS BM KY TT AG GD LC VC KN DM AI MS VG VI TC GY BZ FK SH GI IM JE GG "
                        "GU MP ZA NG GH LR SL GM ZM ZW MW NA FJ PG SB").split())
# Words in a name, genre or tags that name a language other than English, or a music bound to one.
lsOtherLanguageWords = ("hindi tamil telugu marathi punjabi urdu bengali bangla malayalam kannada gujarati bhojpuri "
                        "bollywood tollywood kollywood desi filmi bhajan bhajans bhakti kirtan gurbani qawwali ghazal "
                        "swahili kiswahili afrikaans zulu isizulu xhosa isixhosa sotho sesotho sepedi tswana setswana "
                        "venda tshivenda tsonga xitsonga ndebele shona luganda chichewa yoruba hausa haoussa igbo pidgin "
                        "twi akan amharic somali tagalog filipino pinoy opm cebuano ilocano malay melayu chinese mandarin "
                        "cantonese sinhala nepali arabic persian farsi spanish espanol español latino latina tejano "
                        "mexicana french francais français québec quebec portuguese brasil german deutsch italian italiano "
                        "greek polish russian ukrainian korean kpop k-pop japanese j-pop hebrew turkish vietnamese thai "
                        "haitian kreyol creole").split()
# Words that say which language a name, slogan or description is in. Each list holds words its language uses often
# and English does not: "a", "as", "do", "in" and "on" are left out of every list but English's, since an English
# sentence is full of them. "la" is Spanish, French and Italian alike, so it is in all three and decides nothing alone.
dLanguageStopWords = {
    "en": set(("the and of to in for with on is you your our we are from this that at by be it as all live best music "
               "news greatest hits station today's favorite favourite more home sound where only every great hottest latest songs "
               "listen").split()),
    "es": set(("el los las del y con para por una es su nuestra nuestro música musica noticias más mas que desde emisora "
               "siempre mejor mejores tu tus estación estacion todo hoy aquí aqui vida amor la").split()),
    "fr": set(("le les des du et pour avec sur une est votre notre musique actualités actualites depuis toujours tous "
               "chez ici meilleure meilleurs la").split()),
    "it": set(("il lo gli di della dello con per è tua tuo nostra musica notizie più sempre ogni tutti la").split()),
    "pt": set(("os da das dos em com uma é sua seu música notícias noticias mais você voce sempre melhor rádio nossa "
               "nosso").split()),
    "de": set(("der die das und mit für fur von zu im ist ein eine dein unser musik nachrichten mehr aus auf nur immer "
               "beste besten deine").split()),
    "nl": set(("het een en van met voor jouw onze muziek nieuws meer uit altijd beste").split()),
    "af": set(("vir jou ons nuus musiek altyd beste lekker baie nie wat ook hier stem gunsteling").split()),
    "sw": set(("na ya wa kwa za habari muziki redio yetu yako sauti bora kila siku leo mpya pamoja nyumbani").split()),
    "tl": set(("ang ng mga sa ay ito ating atin balita musika kayo tayo natin radyo himig kaibigan").split()),
    "ms": set(("dan yang dari untuk dengan ini itu kami kita berita lagu muzik musik terbaik selalu anda hiburan "
               "irama").split()),
    "zu": set(("yethu wethu nathi umculo izindaba ezinhle kakhulu sawubona ngoma").split()),
    "st": set(("rona ditaba mmino batho").split()),
    "hi": set(("aur hai ka ki ke se mein hum aap tum dil gaana gaane geet sangeet khabar").split()),
    "pl": set(("się jest dla muzyka wiadomości najlepsze zawsze nasze").split()),
    "tr": set(("ve bir ile için müzik haber türkçe her").split()),
    "sv": set(("och för är din vår nyheter alltid bästa").split()),
    "da": set(("og til er din vores nyheder altid bedste").split()),
    "ro": set(("și cu pentru din cea mai bună muzica știri").split()),
    "ht": set(("nou ak pou yo sou mizik nouvèl").split()),
}


def textLanguage(sText, bShort=True):
    """The language a name, slogan or description reads as: "en", "es" and so on, or "" when it does not say. A
    language decides with two of its own words and more than any other; a short slogan of six words or fewer decides
    with one of three letters or more, when no other language, English included, has any, unless bShort is False:
    a station's name alone needs two, since "VON Radio 860" is not German."""
    # A web address says nothing of language, nor does the .com of a name such as EasyListening.com ("com" is Portuguese).
    sText = re.sub(r"(?i)\b(?:https?://|www\.)\S+", " ", sText or "")
    sText = re.sub(r"\.[A-Za-z]+", " ", sText)
    lsWords = re.findall(r"[a-zà-ÿăâîșțşţ']+", sText.lower())
    if len(lsWords) < 2: return ""
    dHits = {k: sum(1 for w in lsWords if w in v) for k, v in dLanguageStopWords.items()}
    lsRanked = sorted(dHits.items(), key=lambda kv: -kv[1])
    (sBest, iBest), iNext = lsRanked[0], lsRanked[1][1]
    if iBest >= 2 and iBest > iNext: return sBest
    # One word decides only when it has three letters or more: "y" in "Triple Y" and "il" in "Galesburg, IL" do not.
    lsOne = [w for w in lsWords if w in dLanguageStopWords[sBest]]
    if bShort and iBest == 1 and iNext == 0 and len(lsWords) <= 6 and sBest != "en" and len(lsOne[0]) >= 3: return sBest
    return ""


def wordHits(sText):
    """The other-language words lsOtherLanguageWords finds in sText, in order."""
    sText = (sText or "").lower()
    return [w for w in lsOtherLanguageWords if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", sText)]


def englishVerdict(dRow, sPage=""):
    """(True, why) to keep a station as English, (False, why) to leave it out, by the rules above. sPage is what its
    home page says of its language (homepageLanguages): "en" or "es" from the page's own words, "lang:en" or "lang:es"
    from the language it declares, or "" when it was not asked or said nothing."""
    lsCodes = [s for s in str(dRow.get("languagecode") or "").split(",") if s]
    sName = str(dRow.get("name") or "")
    sGenre = str(dRow.get("genre") or "")
    sTags = str(dRow.get("tags") or "")
    lsName, lsGenre = wordHits(sName), wordHits(sGenre)
    lsTagsOnly = [w for w in wordHits(sTags) if w not in lsName and w not in lsGenre]
    bEnglish = re.search(r"(?<![a-z])english(?![a-z])", " ".join((sName, sGenre, sTags)).lower()) is not None
    bOtherScript = re.search(r"[^\W\d_]", sName) is not None and not re.search(r"[A-Za-z]", sName)
    sCountry = str(dRow.get("countrycode") or "")
    bMajority = sCountry in dMajorityEnglish
    sOwn = textLanguage(str(dRow.get("slogan") or "") + " " + str(dRow.get("description") or ""))
    if lsCodes and "en" not in lsCodes: return False, "code " + ",".join(lsCodes)
    if "en" in lsCodes:
        if bOtherScript: return False, "script"
        if bEnglish or not (lsName or lsGenre or lsTagsOnly): return True, "code en"
        if lsName: return False, "word " + lsName[0]
        if lsGenre: return (True, "code en, own text") if bMajority and sOwn == "en" else (False, "word " + lsGenre[0])
        # A tag alone: iHeartRadio tags its English stations "Spanish". The code stands unless its own text says otherwise.
        return (True, "code en") if sOwn in ("", "en") else (False, "text " + sOwn)
    if bEnglish: return True, "word english"
    if lsName or lsGenre: return False, "word " + (lsName or lsGenre)[0]
    if bOtherScript: return False, "script"
    if lsTagsOnly and not bMajority: return False, "word " + lsTagsOnly[0]
    # No code and no word: the station's own name, slogan and description, then its home page, then its country.
    # Text that reads English keeps a station in an English-speaking country, or an internet station that names no
    # country, as before. Elsewhere it is not enough: a German dance stream called "Best of 80s" is no more English than its DJ (4 December 2026).
    sOwn = sOwn or textLanguage(sName, False)
    if sOwn and sOwn != "en": return False, "text " + sOwn
    if sOwn == "en" and (bMajority or not sCountry): return True, "text en"
    if sPage in ("en", "lang:en") and (bMajority or sPage == "en"): return True, "page en"
    if sPage and sPage not in ("en", "lang:en"): return False, "page " + sPage.replace("lang:", "")
    if not sCountry or not bMajority: return False, "no evidence"
    return True, "country"


def needsPage(dRow):
    """True when englishVerdict, without a home page, would rest on the station's country or on no evidence at all,
    and the station has a home page to ask."""
    if not str(dRow.get("homepage") or "").lower().startswith("http"): return False
    return englishVerdict(dRow)[1] in ("country", "no evidence")


def homepageLanguages(c, lsRows, logLine, say):
    """HOME PAGE AS A PROXY (4 December 2026). For each station in lsRows (dicts with homepage) whose language nothing
    else decides, what its home page says: its title and description read by textLanguage, else the language its
    html tag declares. Answers are kept in the files table as "homepage languages", so each page is asked once, and a
    later build asks only new ones. Returns {homepage: answer}."""
    oHave = c.execute("select content from files where name = 'homepage languages'").fetchone()
    try: dCache = json.loads(oHave[0]) if oHave and oHave[0] else {}
    except Exception: dCache = {}
    # A page that did not answer is kept as "?" and the date, and asked again after thirty days.
    sStale = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
    def due(sUrl): return sUrl not in dCache or (dCache[sUrl].startswith("?") and dCache[sUrl][2:] < sStale)
    lsAsk = sorted({str(d.get("homepage")).strip() for d in lsRows if due(str(d.get("homepage") or "").strip())})
    logLine("homepage languages: %d pages to judge, %d known, %d to ask" % (len({str(d.get('homepage')).strip() for d in lsRows}), len(dCache), len(lsAsk)))
    if lsAsk:
        say("Home pages: asking %d %s what language %s in; a line every ten seconds." % (len(lsAsk), "page" if len(lsAsk) == 1 else "pages", "it is" if len(lsAsk) == 1 else "they are"))
        oLock, lsQueue, dDone = threading.Lock(), list(lsAsk), {}
        def worker():
            while True:
                with oLock:
                    if not lsQueue: return
                    sUrl = lsQueue.pop()
                sAnswer = ""
                try:
                    oReq = urllib.request.Request(sUrl, headers={"User-Agent": sAgent})
                    with urllib.request.urlopen(oReq, timeout=iProbeSeconds) as oResp:
                        sHtml = oResp.read(98304).decode("utf-8", "replace")
                    lsText = re.findall(r"<title[^>]*>(.*?)</title>", sHtml, re.I | re.S)[:1]
                    lsText += re.findall(r'<meta[^>]+(?:name|property)=["\'](?:description|og:description)["\'][^>]+content=["\']([^"\']{3,500})', sHtml, re.I)[:2]
                    sRead = textLanguage(html.unescape(" ".join(lsText)))
                    m = re.search(r'<html[^>]*\slang=["\']?([A-Za-z]{2,3})', sHtml, re.I) or re.search(r'og:locale["\'][^>]+content=["\']([A-Za-z]{2,3})', sHtml, re.I)
                    sLang = m.group(1).lower() if m else ""
                    # "en" means the page's own words read English and it declares no other language: enough to keep a
                    # station anywhere. A declared language alone is "lang:xx", which keeps only in an English-speaking
                    # country, since many a site keeps its template's lang="en-US".
                    if sRead == "en" and sLang in ("", "en"): sAnswer = "en"
                    elif sRead and sRead != "en": sAnswer = sRead
                    elif sLang: sAnswer = "lang:" + sLang
                except Exception as oError:
                    sAnswer = "?:" + datetime.date.today().isoformat()
                    logLine("homepage languages: %s: %s" % (sUrl, str(oError)[:120]))
                with oLock: dDone[sUrl] = sAnswer
        lsThreads = [threading.Thread(target=worker, daemon=True) for _ in range(min(32, len(lsAsk)))]
        for oThread in lsThreads: oThread.start()
        # A PAGE THAT NEVER FINISHES DOES NOT HOLD THE RUN (4 December 2026): Jamal's first run stood at "7449 of 7450 asked"
        # for minutes, one server sending its page a trickle at a time, which a socket timeout never ends. When no answer
        # has come for iStallSeconds, the pages still out are recorded as unanswered, to be asked again in 30 days, and the
        # run goes on; their threads are daemons, so they cannot keep the program open.
        iStallSeconds = 90
        fNext, fLastAnswer, iLastDone = time.time() + 10, time.time(), 0
        while any(t.is_alive() for t in lsThreads):
            time.sleep(0.5)
            with oLock: iDone = len(dDone)
            if iDone != iLastDone: iLastDone, fLastAnswer = iDone, time.time()
            if time.time() - fLastAnswer >= iStallSeconds:
                with oLock:
                    lsOut = [s for s in lsAsk if s not in dDone and s not in lsQueue]
                    for sUrl in lsOut: dDone[sUrl] = "?:" + datetime.date.today().isoformat()
                    del lsQueue[:]
                logLine("homepage languages: no answer for %d seconds, so %d still out are left unanswered: %s" % (iStallSeconds, len(lsOut), "; ".join(lsOut[:20])))
                say("Home pages: %s gave no answer in %d seconds, so %s left for another day." % (
                    "%d page" % len(lsOut) if len(lsOut) == 1 else "%d pages" % len(lsOut), iStallSeconds, "it is" if len(lsOut) == 1 else "they are"))
                break
            if time.time() >= fNext:
                fNext = time.time() + 10
                say("Home pages: %d of %d asked." % (iDone, len(lsAsk)))
        with oLock: dDone = dict(dDone)
        dCache.update(dDone)
        c.execute("delete from files where name = 'homepage languages'")
        c.execute("insert into files (name, kind, content) values ('homepage languages', 'json', ?)", (json.dumps(dCache, sort_keys=True),))
        c.commit()
        dCount = {}
        for v in dDone.values():
            sKey = "no answer" if v.startswith("?") else (v or "silent")
            dCount[sKey] = dCount.get(sKey, 0) + 1
        logLine("homepage languages, answers: " + ", ".join("%s %d" % kv for kv in sorted(dCount.items(), key=lambda kv: -kv[1])))
    return {k: ("" if v.startswith("?") else v) for k, v in dCache.items()}


def restoreDue(sDb, logLine, say):
    """PUTTING BACK WHAT THE FIRST SWEEP TOOK (4 December 2026). The 2 December sweep deleted English stations its
    rules wrongly judged. The template as it stood before, at commit e3fb786, is in DbDo's own git history, so this
    reads it with git show and adds back every station the template lacks that the present rules keep, or that a
    home page might decide; --english-only then judges them with the rest. It runs once: the files table records
    "restored e3fb786". Returns 0 even when git cannot help, since the build goes on without it."""
    sCommit = "e3fb786"
    c = sqlite3.connect(sDb)
    try:
        if not isTemplate(sDb): return 0
        if c.execute("select 1 from files where name = ?", ("restored " + sCommit,)).fetchone(): return 0
        sProject = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        sOld = os.path.join(os.environ.get("TEMP") or os.path.dirname(sDb), "RadioTrail-" + sCommit + ".db")
        say("RadioTrail: putting back English stations the first sweep took out, from the template at commit %s ..." % sCommit)
        lsCmd = ["git", "-C", sProject, "show", sCommit + ":templates/RadioTrail/RadioTrail.db"]
        logLine("restore: " + " ".join(lsCmd) + " > " + sOld)
        import subprocess
        with open(sOld, "wb") as fOut:
            iExit = subprocess.call(lsCmd, stdout=fOut, stderr=subprocess.PIPE)
        logLine("restore: git exit code %d, %d bytes" % (iExit, os.path.getsize(sOld)))
        if iExit != 0 or os.path.getsize(sOld) < 1000000:
            say("RadioTrail: git could not give the older template, so nothing was put back; the log says why."); return 0
        cOld = sqlite3.connect(sOld)
        lsOldCols = [r[1] for r in cOld.execute("pragma table_info(stations)") if r[1] != "station_id"]
        lsNewInfo = list(c.execute("pragma table_xinfo(stations)"))
        setWritable = {r[1] for r in lsNewInfo if r[6] == 0}
        lsCols = [k for k in lsOldCols if k in setWritable and k != "station_id"]
        setHave = {(str(n or "").strip().lower(), str(u or "").strip()) for n, u in c.execute("select name, stream_url from stations")}
        # A stream already here, with or without https or a trailing slash (streamKey), is not put back: its twin would be
        # merged with the station that has it, and the older record could win, with its older name (181.fm True RnB).
        setStreams = {streamKey(str(u).strip()) for (u,) in c.execute("select stream_url from stations") if u}
        lsAdd, dWhy = [], {}
        for oRow in cOld.execute("select %s from stations" % ", ".join(quotedName(k) for k in lsCols)).fetchall():
            d = dict(zip(lsCols, oRow))
            if d.get("source") == "mine": continue
            sStream = str(d.get("stream_url") or "").strip()
            if (str(d.get("name") or "").strip().lower(), sStream) in setHave or (sStream and streamKey(sStream) in setStreams): continue
            d["languagecode"] = d.get("languagecode") or languageCodesFrom(d.get("language"))
            bKeep, sWhy = englishVerdict(d)
            if not bKeep and not needsPage(d): continue
            sKind = sWhy.split(" ")[0]; dWhy[sKind] = dWhy.get(sKind, 0) + 1
            lsAdd.append(d)
            if sStream: setStreams.add(streamKey(sStream))
        cOld.close()
        lsPut = [k for k in lsCols] + (["languagecode"] if "languagecode" in setWritable and "languagecode" not in lsCols else [])
        for d in lsAdd:
            c.execute("insert into stations (%s) values (%s)" % (", ".join(quotedName(k) for k in lsPut), ",".join("?" * len(lsPut))), [d.get(k) for k in lsPut])
        c.execute("insert into files (name, kind, content) values (?, 'date', ?)", ("restored " + sCommit, datetime.date.today().isoformat()))
        c.commit()
        oFts = homerFtsModule()
        if lsAdd and oFts and c.execute("select 1 from sqlite_master where name = 'stations_fts'").fetchone():
            oFts.rebuild(c, "stations_fts"); c.commit(); logLine("restore: stations_fts rebuilt")
        logLine("restore: %d stations put back; by reason: %s" % (len(lsAdd), ", ".join("%s %d" % kv for kv in sorted(dWhy.items()))))
        say("RadioTrail: %d %s put back; the English-only step judges %s next." % (len(lsAdd), "station" if len(lsAdd) == 1 else "stations", "it" if len(lsAdd) == 1 else "them"))
        try: os.remove(sOld)
        except Exception: pass
        return 0
    except Exception as oError:
        logLine("restore FAILED: %s" % oError); say("RadioTrail: stations could not be put back: %s" % oError); return 0
    finally:
        c.close()


def syncTutorials(c, logLine, say):
    r"""THE WALKS FOLLOW THE CATALOG (4 December 2026). Tutorials 0, 2 and 3 speak RadioTrail's station count, its number of
    countries, and the rows of ACB Media 1, KEXP and 99.3 KDRM. Putting back the stations the first sweep took out made
    the walks say 17377 where DbDo now says 18662, and only a person could set them right. Now each run sets them: in
    help\Tutorial_*.inix under the project, a Hear line that names one of those stations gets its row, and the old total
    becomes the new one wherever the walks say it. The tutorials step that follows in the build then speaks again only
    the walks that changed. Rows are counted in DbDo's order, by prime without regard to case. Returns the walks changed."""
    sHelp = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "help")
    lsWalks = [os.path.join(sHelp, s) for s in sorted(os.listdir(sHelp)) if re.match(r"(?i)^Tutorial_\d+_.*\.inix$", s)] if os.path.isdir(sHelp) else []
    if not lsWalks: return 0
    iTotal = c.execute("select count(*) from stations").fetchone()[0]
    iCountries = c.execute("select count(distinct country) from stations where coalesce(country, '') <> ''").fetchone()[0]
    dRows = {}
    for sName in ("ACB Media 1", "KEXP", "99.3 KDRM"):
        oRank = c.execute("select count(*) + 1 from stations where lower(prime) < (select lower(prime) from stations where name = ? order by station_id limit 1)", (sName,)).fetchone()
        if c.execute("select 1 from stations where name = ?", (sName,)).fetchone(): dRows[sName] = oRank[0]
    logLine("tutorial numbers: %d stations, %d countries; rows %s" % (iTotal, iCountries, ", ".join("%s %d" % kv for kv in dRows.items())))
    sOld = ""
    for sPath in lsWalks:
        oMatch = re.search(r"Hear=(\d+) stations from (\d+) countries", open(sPath, encoding="utf-8-sig").read())
        if oMatch: sOld = oMatch.group(1); break
    if not sOld:
        logLine("tutorial numbers: no walk says how many stations there are, so the walks were left as they are"); return 0
    iChanged = 0
    for sPath in lsWalks:
        sText = open(sPath, encoding="utf-8-sig", newline="").read()
        lsLines = sText.split("\n")
        iLastRow = 0
        for i, sLine in enumerate(lsLines):
            if not sLine.startswith("Hear="): continue
            sNew = re.sub(r"\b\d+ stations from \d+ countries", "%d stations from %d countries" % (iTotal, iCountries), sLine)
            sNew = re.sub(r"\bFilter cleared\. %s records\." % sOld, "Filter cleared. %d records." % iTotal, sNew)
            for sName, iRow in dRows.items():
                if ("Hear=" + sName + ",") in sNew or (", " + sName + ",") in sNew or (", " + sName + ", Row") in sNew:
                    # WITH OR WITHOUT THE WORD ROW (31 December 2026): the first live run showed that JAWS says a station's
                    # fields and then "2527 of 18655", so the walks no longer say Row.
                    sNew = re.sub(r"\b\d+ of %s\b" % sOld, "%d of %d" % (iRow, iTotal), sNew)
                    iLastRow = iRow
            # Inspect Record's title gives the row of the station last reached, not its name, so its row was never set.
            if iLastRow: sNew = re.sub(r"\(record \d+ of %s\)" % sOld, "(record %d of %d)" % (iLastRow, iTotal), sNew)
            sNew = re.sub(r"\b(\d+) of %s\b" % sOld, r"\1 of %d" % iTotal, sNew)
            lsLines[i] = sNew
        sNewText = "\n".join(lsLines)
        if sNewText != sText:
            open(sPath, "w", encoding="utf-8-sig", newline="").write(sNewText)
            iChanged += 1
            logLine("tutorial numbers: %s set to %d stations" % (os.path.basename(sPath), iTotal))
    if iChanged: say("Tutorials: %d %s now %s RadioTrail's %d stations." % (iChanged, "walk" if iChanged == 1 else "walks", "says" if iChanged == 1 else "say", iTotal))
    return iChanged


def isTemplate(sDb):
    """True when sDb is the template DbDo's installer ships, the one beside this script."""
    return os.path.normcase(os.path.abspath(sDb)) == os.path.normcase(templatePath())


def repairNames(c, bTemplate, logLine):
    """NAMES A LISTENER CAN USE (2 December 2026): repairs a name a catalog garbled with a fragment of its own code, and
    in the template, finds a station whose name is too short to say anything with no letter in it -- "1" was the first
    station every listener landed on, an unnamed stream at a bare address. A frequency such as 94.7 is a real name in
    South Africa and Australia and stays. Returns how many names were repaired and the ids of unnamed stations."""
    reGarbled = re.compile(r"""^\s*"?name"?\s*:\s*"?\s*'?undefined'?\s*->\s*'([^']+)'.*$""", re.I)
    iRepaired, lsUnnamed = 0, []
    for iId, sName, sSource in c.execute("select station_id, name, source from stations").fetchall():
        if sSource == "mine": continue
        sName = sName or ""
        oMatch = reGarbled.match(sName)
        if oMatch:
            c.execute("update stations set name = ? where station_id = ?", (oMatch.group(1).strip(), iId))
            logLine("names: %r repaired to %r" % (sName, oMatch.group(1).strip())); iRepaired += 1
        elif bTemplate and len(sName.strip()) < 3 and not re.search(r"[^\W\d_]", sName):
            lsUnnamed.append(iId); logLine("names: station %d, %r, has no name a listener can use" % (iId, sName))
    return iRepaired, lsUnnamed


def englishOnly(sDb, logLine, say):
    """Takes out of sDb every station englishVerdict leaves out, except a listener's own; returns 0, or 1 on failure."""
    c = sqlite3.connect(sDb)
    try:
        lsCols = [r[1] for r in c.execute("pragma table_info(stations)")]
        lsRead = [k for k in ("name", "genre", "tags", "languagecode", "countrycode", "description", "slogan", "homepage", "source", "status", "rating", "notes") if k in lsCols]
        if "languagecode" not in lsRead:
            say("This database has no languagecode field yet; run fetchStations --conventions on it first."); return 1
        # ONE STREAM, ONE STATION FIRST (2 December 2026): duplicates are merged before stations are judged, so a twin
        # is not judged twice, and this step, which the build runs, keeps the template free of them.
        iSpaces, iMerged = mergeDuplicates(c, touchedSql(c), logLine)
        if iMerged or iSpaces:
            c.commit(); logLine("english only: %d duplicate rows merged, %d names freed of doubled spaces" % (iMerged, iSpaces))
            say("Duplicates: %d %s merged, each into the station that plays the same stream." % (iMerged, "row" if iMerged == 1 else "rows"))
        iTotal = c.execute("select count(*) from stations").fetchone()[0]
        bTemplate = isTemplate(sDb)
        iRepaired, lsUnnamed = repairNames(c, bTemplate, logLine)
        if iRepaired: c.commit()
        lsDrop, dWhy, dByCountry = list(lsUnnamed), {}, {}
        if lsUnnamed: dWhy["left out: unnamed"] = len(lsUnnamed)
        setUnnamed = set(lsUnnamed)
        lsAll = c.execute("select station_id, %s from stations" % ", ".join(quotedName(k) for k in lsRead)).fetchall()
        # THE HOME PAGE, WHERE NOTHING ELSE DECIDES (4 December 2026): asked once per page, and kept.
        lsAsk = [d for d in (dict(zip(lsRead, o[1:])) for o in lsAll) if d.get("source") != "mine" and needsPage(d)]
        dPages = homepageLanguages(c, lsAsk, logLine, say) if lsAsk else {}
        for oRow in lsAll:
            dRow = dict(zip(lsRead, oRow[1:]))
            if oRow[0] in setUnnamed: continue
            # A listener's own station, or one they rated, wrote about or gave a status beyond what the catalog sets. In
            # the template no listener has touched anything, and its notes hold what the catalog says of a station, so
            # every station there is judged (2 December 2026: 3,940 stations with catalog notes had gone unjudged).
            if dRow.get("source") == "mine": continue
            if not bTemplate and (str(dRow.get("rating") or "").strip() or str(dRow.get("notes") or "").strip()
                                  or str(dRow.get("status") or "").strip() not in ("", "untried", "dead")):
                continue
            bKeep, sWhy = englishVerdict(dRow, dPages.get(str(dRow.get("homepage") or "").strip(), ""))
            sKind = ("kept: " if bKeep else "left out: ") + sWhy.split(" ")[0]
            dWhy[sKind] = dWhy.get(sKind, 0) + 1
            if not bKeep:
                lsDrop.append(oRow[0])
                sCode = dRow.get("countrycode") or "none"
                dByCountry[sCode] = dByCountry.get(sCode, 0) + 1
        logLine("english only: %d stations, %d to leave out" % (iTotal, len(lsDrop)))
        logLine("english only, by reason: " + ", ".join("%s %d" % kv for kv in sorted(dWhy.items())))
        logLine("english only, left out by country: " + ", ".join("%s %d" % kv for kv in sorted(dByCountry.items(), key=lambda kv: -kv[1])[:60]))
        if not lsDrop and not iMerged and not iRepaired:
            say("English only: all %d stations are English; nothing to take out." % iTotal)
            if bTemplate: syncTutorials(c, logLine, say)
            return 0
        if not lsDrop: say("English only: all %d stations are English." % iTotal)
        if lsDrop: say("English only: taking out %d of %d stations that are not in English." % (len(lsDrop), iTotal))
        for iAt in range(0, len(lsDrop), 500):
            lsPart = lsDrop[iAt:iAt + 500]
            c.execute("delete from stations where station_id in (%s)" % ",".join("?" * len(lsPart)), lsPart)
        for sFld in ("country", "language", "languagecode", "codec", "source"):
            if sFld not in lsCols: continue
            c.execute("delete from defs where tbl = 'stations' and fld = ? and src = 'fetched'", (sFld,))
            for iOrd, (sVal,) in enumerate(c.execute("select distinct %s from stations where coalesce(%s, '') <> '' order by lower(%s)" % (sFld, sFld, sFld)).fetchall(), 1):
                c.execute("insert or ignore into defs (src, tbl, fld, val, ordinal) values ('fetched','stations',?,?,?)", (sFld, sVal, iOrd))
        c.commit()
        oFts = homerFtsModule()
        if oFts and c.execute("select 1 from sqlite_master where name = 'stations_fts'").fetchone():
            oFts.rebuild(c, "stations_fts"); oFts.optimize(c, "stations_fts"); c.commit()
            logLine("english only: stations_fts rebuilt and optimized")
        iBefore = c.execute("pragma page_count").fetchone()[0] * c.execute("pragma page_size").fetchone()[0]
        c.execute("vacuum")
        iAfter = c.execute("pragma page_count").fetchone()[0] * c.execute("pragma page_size").fetchone()[0]
        logLine("english only: vacuumed, %.1f MB to %.1f MB" % (iBefore / 1048576.0, iAfter / 1048576.0))
        iLeft = c.execute("select count(*) from stations").fetchone()[0]
        iCountries = c.execute("select count(distinct country) from stations where coalesce(country, '') <> ''").fetchone()[0]
        # WHAT THE TUTORIALS SAY (2 December 2026): Tutorials 0, 2 and 3 speak the station count, the number of
        # countries and the rows of a few stations. Those change with the catalog, so they are logged here for the
        # next cycle to set the tutorials by.
        logLine("tutorial numbers: %d stations, %d countries" % (iLeft, iCountries))
        for sName in ("ACB Media 1", "KEXP", "99.3 KDRM", "KIRO 710 ESPN Seattle"):
            for sOrder in ("prime", "lower(prime)"):
                oRank = c.execute("select count(*) + 1 from stations where %s < (select %s from stations where name = ? order by station_id limit 1)" % (sOrder, sOrder), (sName,)).fetchone()
                logLine("tutorial numbers: %s is row %s ordered by %s" % (sName, oRank[0] if oRank else "?", sOrder))
        say("English only: %d %s left, from %d %s; the database is now %.1f MB." % (iLeft, "station" if iLeft == 1 else "stations",
            iCountries, "country" if iCountries == 1 else "countries", iAfter / 1048576.0))
        if bTemplate: syncTutorials(c, logLine, say)
        return 0
    except Exception as oError:
        logLine("english only FAILED: %s" % oError); say("English only could not finish: %s" % oError); return 1
    finally:
        c.close()


# ---------------------------------------------------------------- World sources (2 December 2026)
# WHY IT IS HERE. Jamal asked on 2 December 2026 why RadioTrail had so few English stations from India, Pakistan, New
# Zealand, Kenya, South Africa and the like. Every station outside the United States and Canada had come from Radio
# Browser alone, whose volunteers list few stations in Africa and South Asia: 46 in Kenya and 53 in Pakistan. He asked
# that the open-source code of two players by blind developers, BlindRadio and Quill Radio, be searched for station
# data or leads to it. What that search found, and what this step does with it:
#
#   1. BlindRadio's curated networks (github.com/serrebidev/blindradio, crates/blindradio-core/data/networks.json, MIT
#      license): 77 networks, each channel pinned to the stream its broadcaster publishes -- RNZ, NZME, Rova, SABC, ABC
#      Australia, the BBC's local stations, Al Jazeera English and more. RadioTrail lacked 714 of its 1,122 streams.
#      Quill Radio carries the same list, credited to BlindRadio, so it is read once, from BlindRadio.
#   2. IPRD, the International Public Radio Directory (github.com/iprd-org/iprd, MIT license), which BlindRadio
#      browses: 24,499 curated stations by country, about 13,000 of them not in RadioTrail by stream or name. Only the
#      countries where English is an official or main broadcast language are taken (dEnglishCountries), not the United
#      States or Canada, which Radio Browser and iHeartRadio already cover well. That keeps the database, which GitHub
#      carries, well under GitHub's limit of 100 MB for one file.
#   3. Wikidata's "streaming media URL" (P963), asked country by country for the same countries. Wikidata could not be
#      reached from the workspace where this was written, so this part is a probe: each country's answer is counted in
#      the log, and an answer of another shape skips the part, never the step. The next build's log says what it gave.
#
#   Left out, and why: Moondust (github.com/12moon-open/moondust, CC0) is Radio Browser again, 59,020 of its 59,190
#   records. Quill Radio's own station pack reads only its Community Picks. Radio Garden refuses programs.
#
# HOW A STATION COMES IN. A source's station is already here when its stream address is (scheme and trailing slash
# ignored), or when a station of the same name is in the same country; one already here gains only what it lacks --
# home page, genre, language, codec, bitrate -- and the source's name in its tags, and keeps its stream, status,
# rating and notes. A station not here is asked whether its stream answers, forty at a time, and comes in through
# mergeRows only if it does, so no dead address is added. Language is set only where the source says it: BlindRadio's
# networks by what each broadcaster is (dNetworkPlace), Wikidata by its own "language of work" (P407); IPRD names no
# language, so its stations have none, and Full-text match on the country still finds them.
#
# WHEN IT RUNS. Once a month: in the usual full run, and in DbDo's build through --world-due, which returns at once
# when the last reading was under thirty days ago. --world runs it now, whatever the date.

sBlindRadioNetworks = "https://raw.githubusercontent.com/serrebidev/blindradio/main/crates/blindradio-core/data/networks.json"
sIprdCatalog = "https://raw.githubusercontent.com/iprd-org/iprd/main/docs/site_data/metadata/catalog.json"
iWorldDays = 30

# IPRD's country names, as it writes them, for the countries taken; the code is the one RadioTrail keeps in countrycode.
dEnglishCountries = {
    "AG": "Antigua and Barbuda", "AI": "Anguilla", "AU": "Australia", "BB": "Barbados", "BD": "Bangladesh",
    "BM": "Bermuda", "BS": "Bahamas", "BW": "Botswana", "BZ": "Belize", "CK": "Cook Islands", "CM": "Cameroon",
    "DM": "Dominica", "FJ": "Fiji", "FK": "Falkland Islands (Malvinas)", "FM": "Micronesia, Federated States of",
    "GB": "United Kingdom", "GD": "Grenada", "GG": "Guernsey", "GH": "Ghana", "GI": "Gibraltar", "GM": "Gambia",
    "GU": "Guam", "GY": "Guyana", "HK": "Hong Kong", "IE": "Ireland", "IM": "Isle of Man", "IN": "India",
    "JE": "Jersey", "JM": "Jamaica", "KE": "Kenya", "KN": "Saint Kitts and Nevis", "KY": "Cayman Islands",
    "LC": "Saint Lucia", "LK": "Sri Lanka", "LR": "Liberia", "LS": "Lesotho", "MH": "Marshall Islands",
    "MP": "Northern Mariana Islands", "MS": "Montserrat", "MT": "Malta", "MU": "Mauritius", "MW": "Malawi",
    "MY": "Malaysia", "NA": "Namibia", "NG": "Nigeria", "NR": "Nauru", "NZ": "New Zealand", "PG": "Papua New Guinea",
    "PH": "Philippines", "PK": "Pakistan", "RW": "Rwanda", "SB": "Solomon Islands", "SC": "Seychelles",
    "SG": "Singapore", "SH": "Saint Helena, Ascension and Tristan da Cunha", "SL": "Sierra Leone", "SS": "South Sudan",
    "SZ": "Eswatini", "TC": "Turks and Caicos Islands", "TO": "Tonga", "TT": "Trinidad and Tobago",
    "TZ": "Tanzania, United Republic of", "UG": "Uganda", "VC": "Saint Vincent and the Grenadines",
    "VG": "Virgin Islands, British", "VI": "Virgin Islands, U.S.", "VU": "Vanuatu", "WS": "Samoa", "ZA": "South Africa",
    "ZM": "Zambia", "ZW": "Zimbabwe",
}

# Where each BlindRadio network broadcasts from and in what language, from what each broadcaster is; "" where it is
# internet-only or its language is mixed, so nothing is said that the source does not say. A channel's own language
# overrides its network's in dChannelLanguage. SomaFM, ACB Media and NFB Radio come in from their own sources already.
dNetworkPlace = {
    "BBC": ("GB", "english"), "NPR": ("US", "english"), "CBC": ("CA", "english"), "ABC Australia": ("AU", "english"),
    "RTÉ": ("IE", "english"), "RNZ": ("NZ", "english"), "KCRW": ("US", "english"), "WNYC": ("US", "english"),
    "Minnesota Public Radio": ("US", "english"), "Stream Madness": ("US", "english"), "Radio Paradise": ("US", ""),
    "NTS": ("GB", ""), "WFMU": ("US", "english"), "181.fm": ("US", ""), ".977": ("US", ""), "Big R Radio": ("US", ""),
    "KEXP": ("US", "english"), "WFUV": ("US", "english"), "Heart": ("GB", "english"), "Smooth": ("GB", "english"),
    "Classic FM": ("GB", "english"), "Gold": ("GB", "english"), "LBC": ("GB", "english"), "Radio X": ("GB", "english"),
    "Power Hitz": ("US", ""), "WHFF": ("US", ""), "Nightride FM": ("", ""), "FRISKY": ("", ""), "XLtrax": ("", ""),
    "1.FM": ("", ""), "Radio Record": ("RU", "russian"), "Mushroom FM": ("", "english"),
    "Vision Australia Radio": ("AU", "english"), "WRBH": ("US", "english"), "AMI Audio": ("CA", "english"),
    "RNIB Connect Radio": ("GB", "english"), "Double Tap Live": ("CA", "english"), "The Global Voice": ("", "english"),
    "Radio Udaan": ("IN", ""), "Treehouse Radio": ("GB", "english"), "Dodge Radio": ("GB", "english"),
    "2020 The Beacon": ("", "english"), "Virgin Radio UK": ("GB", "english"), "talkSPORT": ("GB", "english"),
    "Times Radio": ("GB", "english"), "Rainwave": ("", ""), "Radio Caroline": ("GB", "english"), "Party Vibe": ("", ""),
    "Linn Radio": ("GB", ""), "K-LOVE": ("US", "english"), "Air1": ("US", "english"), "Pacifica": ("US", "english"),
    "Triple M": ("AU", "english"), "ARN Australia": ("AU", "english"), "NZME": ("NZ", "english"),
    "Rova": ("NZ", "english"), "SABC": ("ZA", "english"), "American Family Radio": ("US", "english"),
    "Moody Radio": ("US", "english"), "DKFM": ("US", ""), "Soho Radio": ("GB", "english"), "Rinse FM": ("GB", "english"),
    "Worldwide FM": ("GB", "english"), "dublab": ("US", ""), "Amazing Radio": ("GB", "english"),
    "Boom Radio": ("GB", "english"), "8Radio": ("IE", "english"), "Bloomberg Radio": ("US", "english"),
    "C-SPAN Radio": ("US", "english"), "Fox News Radio": ("US", "english"), "ESPN Radio": ("US", "english"),
    "Al Jazeera English": ("QA", "english"), "NHK World Radio": ("JP", ""), "Global": ("GB", "english"),
}
dChannelLanguage = {"Radio Cymru": "welsh", "Radio Cymru 2": "welsh", "Radio nan Gàidheal": "scottish gaelic",
                    "RTÉ Raidió na Gaeltachta": "irish"}
lsSkipNetworks = ("SomaFM", "ACB Media", "NFBRN")
# Networks whose channel names are generic ("Radio 1", "Chillsynth"), so the network's name goes in front.
dNetworkPrefix = {"BBC": "BBC", "CBC": "CBC", "ABC Australia": "ABC", "Radio Paradise": "Radio Paradise", "NTS": "NTS",
                  "181.fm": "181.fm", "Big R Radio": "Big R Radio", "1.FM": "1.FM", "Party Vibe": "Party Vibe",
                  "Rainwave": "Rainwave", "WHFF": "WHFF", "Nightride FM": "Nightride FM", "Radio Record": "Radio Record",
                  "Power Hitz": "Power Hitz", "Stream Madness": "Stream Madness",
                  "Vision Australia Radio": "Vision Australia Radio", "Minnesota Public Radio": "MPR"}


def worldGet(sUrl, logLine, iTimeout=120):
    """One GET of a published file, the text it holds."""
    oReq = urllib.request.Request(sUrl, headers={"User-Agent": sAgent, "Accept": "application/json"})
    with urllib.request.urlopen(oReq, timeout=iTimeout) as oResp:
        sBody = oResp.read().decode("utf-8-sig", "replace")
    logLine("GET %s -> %d characters" % (sUrl, len(sBody)))
    return sBody


def streamKey(sUrl):
    """A stream address as compared across sources: no scheme, no trailing slash, lower case."""
    s = (sUrl or "").strip().lower()
    s = re.sub(r"^[a-z][a-z0-9+.-]*://", "", s)
    return s.rstrip("/")


def nameKey(sName):
    """A station's name as compared across sources: lower case, spaces and punctuation run together."""
    return re.sub(r"[^0-9a-zÀ-￿]+", " ", (sName or "").lower()).strip()


def networkRows(lNets, dCountry, logLine):
    """BlindRadio's networks as RadioTrail rows."""
    lsRows, iSkipped = [], 0
    for dNet in lNets if isinstance(lNets, list) else []:
        if not isinstance(dNet, dict): continue
        sNet = str(dNet.get("name") or "").strip()
        if not sNet or sNet in lsSkipNetworks: continue
        sCode, sLang = dNetworkPlace.get(sNet, ("", ""))
        if sNet not in dNetworkPlace: logLine("networks: %s is not in dNetworkPlace; no country or language given" % sNet)
        sPrefix = dNetworkPrefix.get(sNet, "")
        for dCh in dNet.get("stations") or []:
            if not isinstance(dCh, dict): continue
            sChannel, sUrl = str(dCh.get("name") or "").strip(), str(dCh.get("url") or "").strip()
            sInfo = str(dCh.get("info") or "").strip()
            # A seasonal channel is silent most of the year, so it would fail the stream check and is left out.
            if not sChannel or not sUrl or "christmas" in (sChannel + " " + sInfo).lower(): iSkipped += 1; continue
            # A television sound track is not a radio station.
            if sChannel.lower().endswith(" tv"): iSkipped += 1; continue
            sName = sChannel if not sPrefix or sPrefix.lower() in sChannel.lower() else sPrefix + " " + sChannel
            mCodec = re.search(r"\b(MP3|AAC|OGG|OPUS|FLAC)\b", sInfo, re.I)
            mRate = re.search(r"(\d+)\s*k\b", sInfo, re.I)
            # The info line is a codec and rate ("AAC 128k") or a short description ("reading service"); only the
            # second says anything about the station.
            sAbout = re.sub(r"\b(Local|MP3|AAC|OGG|OPUS|FLAC)\b|\d+\s*k\b|[,]", " ", sInfo, flags=re.I).strip(" ,()")
            sAbout = re.sub(r"\s+", " ", sAbout)
            lsRows.append({"source": "BlindRadio networks", "source_id": "blindradio:%s:%s" % (dNet.get("slug") or nameKey(sNet).replace(" ", "-"), dCh.get("slug") or nameKey(sChannel).replace(" ", "-")),
                           "name": sName, "stream_url": sUrl, "countrycode": sCode, "country": dCountry.get(sCode, "") if sCode else "",
                           "language": dChannelLanguage.get(sChannel, sLang),
                           "languagecode": languageCodesFrom(dChannelLanguage.get(sChannel, sLang)), "codec": mCodec.group(1).upper() if mCodec else "",
                           "bitrate": mRate.group(1) if mRate else "", "hls": "yes" if ".m3u8" in sUrl.lower() else "",
                           "description": sAbout if len(sAbout) > 12 else "",
                           "tags": "\n".join(["BlindRadio networks", sNet])})
    logLine("networks: %d channels read, %d seasonal or television channels left out" % (len(lsRows), iSkipped))
    return lsRows


def iprdRows(dCatalog, dCountry, logLine):
    """IPRD's stations in dEnglishCountries as RadioTrail rows."""
    dCodeOf = {v: k for k, v in dEnglishCountries.items()}
    lsStations = dCatalog.get("stations") if isinstance(dCatalog, dict) else None
    if not isinstance(lsStations, list): raise ValueError("no stations list in IPRD's catalog")
    lsRows = []
    for d in lsStations:
        if not isinstance(d, dict): continue
        sCode = dCodeOf.get(str(d.get("country") or ""))
        if not sCode: continue
        lsUrls = [str(o.get("url") or "").strip() for o in (d.get("streams") or []) if isinstance(o, dict)]
        lsUrls = [s for s in lsUrls if s.lower().startswith(("http://", "https://"))]
        sName = str(d.get("name") or "").strip()
        if not sName or not lsUrls: continue
        dFirst = (d.get("streams") or [{}])[0] if isinstance((d.get("streams") or [{}])[0], dict) else {}
        sFormat = str(dFirst.get("format") or "").strip()
        lsGenres = [str(g).strip() for g in (d.get("genres") or []) if str(g).strip()]
        lsRows.append({"source": "IPRD", "source_id": "iprd:%s" % (d.get("id") or nameKey(sName).replace(" ", "-")),
                       "name": sName, "stream_url": lsUrls[0], "countrycode": sCode, "country": dCountry.get(sCode, d.get("country", "")),
                       "homepage": str(d.get("website") or "").strip(), "genre": ", ".join(lsGenres),
                       "codec": "" if sFormat.lower() in ("", "unknown") else sFormat.upper(),
                       "bitrate": str(dFirst.get("bitrate") or "") if str(dFirst.get("bitrate") or "0") != "0" else "",
                       "hls": "yes" if ".m3u8" in lsUrls[0].lower() else "", "tags": "\n".join(["IPRD"] + lsGenres)})
    logLine("IPRD: %d stations in the countries taken, of %d in its catalog" % (len(lsRows), len(lsStations)))
    return lsRows


def wikidataStreamRows(dCountry, logLine, say):
    """Radio stations with a Wikidata streaming media URL in dEnglishCountries, as rows; [] when Wikidata cannot be
    asked. Each country is its own query, kept thirty days in the kit's cache, so a timeout costs one country."""
    oWiki, oFetch = kitModule("homerWiki"), kitModule("homerFetch")
    if not oWiki or not oFetch:
        logLine("Wikidata streams: the kit's homerWiki or homerFetch is not in DbDo's scripts folder; skipped"); return []
    sProject = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    oCache = oFetch.Cache(os.path.join(sProject, "data", "RadioTrail", "wiki"), fLog=logLine, nDelay=1.0, iTimeout=90, iRetries=1,
                          sUserAgent=oWiki.userAgent("DbDo"))
    lsRows, iFailed = [], 0
    for sCode in sorted(dEnglishCountries):
        sQuery = ("SELECT ?item ?itemLabel ?stream ?site ?langLabel WHERE { ?country wdt:P297 \"%s\" . "
                  "?item wdt:P17 ?country ; wdt:P963 ?stream ; wdt:P31/wdt:P279* wd:Q14350 . "
                  "OPTIONAL { ?item wdt:P856 ?site } OPTIONAL { ?item wdt:P407 ?lang } "
                  "SERVICE wikibase:label { bd:serviceParam wikibase:language \"en\" . } }" % sCode)
        try:
            lRows = sparqlKept(oCache, oWiki, sQuery)
            if not isinstance(lRows, list): raise ValueError("an answer of another shape: " + str(lRows)[:200])
        except Exception as oError:
            iFailed += 1; logLine("Wikidata streams %s FAILED: %s" % (sCode, oError)); continue
        dByItem = {}
        for d in lRows:
            sItem = str(d.get("item", "")).rsplit("/", 1)[-1]
            sStream = str(d.get("stream", "")).strip()
            sName = str(d.get("itemLabel", "")).strip()
            if not re.match(r"^Q\d+$", sItem) or not sStream.lower().startswith(("http://", "https://")) or not sName or re.match(r"^Q\d+$", sName): continue
            dOne = dByItem.setdefault(sItem, {"source": "Wikidata", "source_id": "wikidata:" + sItem, "name": sName, "stream_url": sStream,
                                              "countrycode": sCode, "country": dCountry.get(sCode, ""), "homepage": str(d.get("site", "")).strip(),
                                              "language": "", "languagecode": "", "hls": "yes" if ".m3u8" in sStream.lower() else "", "tags": "Wikidata"})
            sLang = str(d.get("langLabel", "")).strip().lower()
            if sLang and not re.match(r"^q\d+$", sLang) and sLang not in dOne["language"].split(", "):
                dOne["language"] = (dOne["language"] + ", " if dOne["language"] else "") + sLang
                dOne["languagecode"] = languageCodesFrom(dOne["language"])
        logLine("Wikidata streams %s: %d rows, %d stations" % (sCode, len(lRows), len(dByItem)))
        lsRows.extend(dByItem.values())
    say("Wikidata: %d %s with a stream address in the %d countries%s." % (len(lsRows), "station" if len(lsRows) == 1 else "stations", len(dEnglishCountries),
        "" if not iFailed else ", %d %s not answering" % (iFailed, "country" if iFailed == 1 else "countries")))
    return lsRows


def worldLastRead(sDb):
    """The date the world sources were last read, or None."""
    try:
        c = sqlite3.connect("file:%s?mode=ro" % sDb, uri=True)
        try: oLast = c.execute("select content from files where name = 'World sources checked'").fetchone()
        finally: c.close()
        return datetime.date.fromisoformat(str(oLast[0])[:10]) if oLast else None
    except Exception:
        return None


def worldSources(sDb, logLine, say, bForce=False, sLog=""):
    """The world-sources step, as the notes above describe. Returns 0 unless the database itself could not be written."""
    dtLast = worldLastRead(sDb)
    if dtLast and not bForce and (datetime.date.today() - dtLast).days < iWorldDays:
        logLine("World sources were read %d days ago; read again after %d" % ((datetime.date.today() - dtLast).days, iWorldDays)); return 0
    say("World sources: BlindRadio's networks, IPRD and Wikidata, for English-speaking countries Radio Browser covers thinly.")
    c = sqlite3.connect(sDb)
    dCountry = {}
    for sCode, sName, iCount in c.execute("select countrycode, country, count(*) from stations where coalesce(countrycode,'') <> '' and coalesce(country,'') <> '' group by 1, 2 order by 3"):
        dCountry[sCode] = sName  # the most used spelling of each country's name wins, being last
    c.close()
    lsAll, dCounts = [], {}
    try:
        lsNet = networkRows(json.loads(worldGet(sBlindRadioNetworks, logLine)), dCountry, logLine)
        lsAll.extend(lsNet); dCounts["BlindRadio networks"] = len(lsNet)
    except Exception as oError:
        logLine("BlindRadio networks FAILED: %s" % oError); say("BlindRadio's network list did not answer as expected, so it was skipped; the log has why.")
    try:
        lsIprd = iprdRows(json.loads(worldGet(sIprdCatalog, logLine, iTimeout=300)), dCountry, logLine)
        lsAll.extend(lsIprd); dCounts["IPRD"] = len(lsIprd)
    except Exception as oError:
        logLine("IPRD FAILED: %s" % oError); say("IPRD's catalog did not answer as expected, so it was skipped; the log has why.")
    try:
        lsWiki = wikidataStreamRows(dCountry, logLine, say)
        lsAll.extend(lsWiki); dCounts["Wikidata"] = len(lsWiki)
    except Exception as oError:
        logLine("Wikidata streams FAILED: %s" % oError); say("Wikidata's stream addresses could not be read, so they were skipped; the log has why.")
    logLine("world sources read: " + ", ".join("%s %d" % kv for kv in dCounts.items()))
    if not lsAll:
        say("No world source answered, so nothing was changed."); return 0
    # WHAT IS HERE ALREADY. By stream, then by name in the same country; a source's own earlier rows count as here,
    # so a second reading updates them through mergeRows rather than asking their streams again.
    c = sqlite3.connect(sDb)
    dByStream, dByName, setOwnIds = {}, {}, set()
    for iId, sName, sStream, sList, sCode, sSourceId in c.execute("select station_id, name, stream_url, playlist_url, countrycode, source_id from stations"):
        for s in (sStream, sList):
            if s: dByStream.setdefault(streamKey(s), iId)
        if sName: dByName.setdefault((nameKey(sName), sCode or ""), iId)
        if sSourceId: setOwnIds.add(sSourceId)
    lsFill = ("homepage", "genre", "language", "languagecode", "codec", "bitrate", "countrycode", "country")
    lsKnown, lsNew, setSeenStream, setSeenName = [], [], set(), set()
    dFilled = {}
    for dRow in lsAll:
        sStreamKey, tNameKey = streamKey(dRow["stream_url"]), (nameKey(dRow["name"]), dRow.get("countrycode", ""))
        if dRow["source_id"] in setOwnIds: lsKnown.append(dRow); continue
        iId = dByStream.get(sStreamKey) or dByName.get(tNameKey)
        if iId is None:
            # One source after another may name the same station; the first one read keeps it.
            if sStreamKey in setSeenStream or tNameKey in setSeenName: continue
            setSeenStream.add(sStreamKey); setSeenName.add(tNameKey)
            lsNew.append(dRow); continue
        oHave = c.execute("select %s, tags from stations where station_id = ?" % ", ".join(lsFill), (iId,)).fetchone()
        dSet = {k: dRow[k] for k, v in zip(lsFill, oHave[:-1]) if not (v or "").strip() and dRow.get(k)}
        # The source's name goes in the tags only with a fact it gave: being listed elsewhere too is not news.
        if dSet:
            dSet["tags"] = addLines(oHave[-1], [dRow["source"]])
            c.execute("update stations set %s where station_id = ?" % ", ".join(k + " = ?" for k in dSet), list(dSet.values()) + [iId])
            dFilled[dRow["source"]] = dFilled.get(dRow["source"], 0) + 1
    c.commit(); c.close()
    for sSource, iCount in dFilled.items(): logLine("%s: %d stations already here gained what they lacked" % (sSource, iCount))
    # ONLY STREAMS THAT ANSWER COME IN. Each new address is asked once, and twice if it fails, a minute later.
    # ENGLISH ONLY IN THE TEMPLATE (2 December 2026): a candidate the English rule would take out is not asked at all.
    if isTemplate(sDb):
        iBefore = len(lsNew)
        lsNew = [d for d in lsNew if englishVerdict(d)[0]]
        logLine("world sources: %d of %d new candidates left out as not English, before asking their streams" % (iBefore - len(lsNew), iBefore))
    lsAsk = sorted(set(d["stream_url"] for d in lsNew))
    say("World sources: %d stations not here yet; asking whether each stream answers, %d at a time." % (len(lsNew), iProbeThreads))
    setYes = answering(lsAsk, say, "world streams") if lsAsk else set()
    lsRetry = [s for s in lsAsk if s not in setYes]
    if lsRetry:
        time.sleep(60)
        setYes |= answering(lsRetry, say, "world streams, second try")
    lsAdd = [d for d in lsNew if d["stream_url"] in setYes]
    dByCountry, dBySource = {}, {}
    for d in lsAdd:
        dByCountry[d.get("countrycode") or "none"] = dByCountry.get(d.get("countrycode") or "none", 0) + 1
        dBySource[d["source"]] = dBySource.get(d["source"], 0) + 1
    logLine("world sources: %d new, %d answered, %d silent" % (len(lsNew), len(lsAdd), len(lsNew) - len(lsAdd)))
    logLine("world sources added by source: " + ", ".join("%s %d" % kv for kv in sorted(dBySource.items())))
    logLine("world sources added by country: " + ", ".join("%s %d" % kv for kv in sorted(dByCountry.items(), key=lambda kv: -kv[1])))
    for sSkipped in [d for d in lsNew if d["stream_url"] not in setYes][:400]: logLine("silent: %s | %s | %s" % (sSkipped["source"], sSkipped["name"], sSkipped["stream_url"]))
    iCode = mergeRows(sDb, lsKnown + lsAdd, logLine, say, "") if (lsKnown or lsAdd) else 0
    if iCode != 0: return iCode
    c = sqlite3.connect(sDb)
    for sSource in ("BlindRadio networks", "IPRD", "Wikidata"):
        if not c.execute("select 1 from defs where tbl = 'stations' and fld = 'source' and val = ?", (sSource,)).fetchone():
            iOrdinal = (c.execute("select max(ordinal) from defs where tbl = 'stations' and fld = 'source'").fetchone()[0] or 0) + 1
            c.execute("insert into defs (tbl, fld, val, ordinal, src) values ('stations', 'source', ?, ?, 'RadioTrail')", (sSource, iOrdinal))
    c.execute("delete from files where name = 'World sources checked'")
    c.execute("insert into files (name, kind, content) values ('World sources checked', 'date', ?)", (datetime.date.today().isoformat(),))
    # THE CREDITS TRAVEL WITH THE DATA. Both lists are under the MIT license, which asks that its notice go with every
    # copy; a DbDo database is meant to be its own complete package, so the notice is kept in its files table.
    c.execute("delete from files where name = 'credits.md'")
    c.execute("insert into files (name, kind, content) values ('credits.md', 'TEXTMARKDOWN', ?)", (sWorldCredits,))
    c.commit(); c.close()
    iFilledAll = sum(dFilled.values())
    lsTop = ["%s %d" % (dCountryNames.get(k, k), v) for k, v in sorted(dByCountry.items(), key=lambda kv: -kv[1])[:8]]
    say("World sources: %d new %s added whose streams answered, %d not added because they did not; %d %s already here gained what %s lacked." % (
        len(lsAdd), "station" if len(lsAdd) == 1 else "stations", len(lsNew) - len(lsAdd), iFilledAll,
        "station" if iFilledAll == 1 else "stations", "it" if iFilledAll == 1 else "they"))
    if lsTop: say("Most added: " + ", ".join(lsTop) + ".")
    # THE SIZE, SAID (2 December 2026): the template is pushed to GitHub, which refuses a file over 100 MB, and this step
    # brought it from 88.3 MB to about 91 (MB here as push.cmd counts them, 1,048,576 bytes). The size is said, and a
    # warning when the room left is short.
    try:
        nMb = os.path.getsize(sDb) / 1048576.0
        logLine("database size after world sources: %.1f MB" % nMb)
        if nMb >= 97: say("WARNING: the database is now %.1f MB, close to GitHub's limit of 100 MB for one file; push stops over it." % nMb)
        else: say("The database is now %.1f MB, under GitHub's limit of 100 MB for one file." % nMb)
    except Exception as oError:
        logLine("database size could not be read: %s" % oError)
    return 0


sMitTerms = ("Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated "
             "documentation files (the \"Software\"), to deal in the Software without restriction, including without limitation "
             "the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to "
             "permit persons to whom the Software is furnished to do so, subject to the following conditions:\n\n"
             "The above copyright notice and this permission notice shall be included in all copies or substantial portions of "
             "the Software.\n\n"
             "THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO "
             "THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE "
             "AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, "
             "TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE "
             "SOFTWARE.")
sWorldCredits = ("# Where RadioTrail's stations come from\n\n"
                 "- **Radio Browser**: the main catalog, a public directory kept by volunteers.\n"
                 "- **SomaFM**: its own channel list.\n"
                 "- **iHeartRadio**: its United States stations.\n"
                 "- **BlindRadio networks**: the curated network list of [BlindRadio](https://github.com/serrebidev/blindradio), "
                 "a player by a blind developer, each channel on the stream its broadcaster publishes.\n"
                 "- **IPRD**: the [International Public Radio Directory](https://github.com/iprd-org/iprd), for countries "
                 "where English is an official or main broadcast language.\n"
                 "- **Wikidata**: stream addresses, languages, and with Wikipedia, the official records and histories.\n\n"
                 "## BlindRadio's network list\n\nMIT License\n\nCopyright (c) 2026 serrebidev\n\n" + sMitTerms + "\n\n"
                 "## IPRD\n\nMIT License\n\nCopyright (c) 2025 IPRD Contributors\n\n" + sMitTerms + "\n")

# Short English names for the counts said at the end, so a listener hears "India", not "IN".
dCountryNames = {k: v.split(",")[0] for k, v in dEnglishCountries.items()}
dCountryNames.update({"US": "United States", "CA": "Canada", "QA": "Qatar", "JP": "Japan", "RU": "Russia", "none": "no country"})


def mergeRows(sDb, lsRows, logLine, say, sLog):
    """Keyed by the source's own id, rewriting every catalog field and never
    status, rating, notes or tags."""
    sNow = datetime.datetime.now().strftime("%Y-%m-%d")
    # ONE ROW PER SOURCE ID IN A BATCH. The catalog has listed the same station
    # twice across pages while its order shifted under a fetch; the second
    # would then fail the prime's uniqueness and stop the merge (audit of
    # 8 October 2026). The last occurrence wins, and the count is said.
    dSeen = {}
    for dRow in lsRows:
        sKey = dRow.get("source_id", "") or (dRow.get("name", "") + "|" + dRow.get("stream_url", ""))
        dSeen[sKey] = dRow
    if len(dSeen) < len(lsRows):
        iTwice = len(lsRows) - len(dSeen)
        say("%d %s listed more than once by the catalog; one of each is kept." % (iTwice, "station was" if iTwice == 1 else "stations were"))
        logLine("duplicates in batch: %d" % (len(lsRows) - len(dSeen)))
    lsRows = list(dSeen.values())
    c = sqlite3.connect(sDb)
    c.execute("PRAGMA journal_mode=WAL")
    # THE COPY MAY BE OLDER THAN THE TEMPLATE. A copy made before a field was
    # added has no column for it, and an update naming it stops the whole run
    # ("no such column: playlist_url", 5 October 2026, after sixty thousand
    # stations had been fetched). So the columns the copy has are read first;
    # what it lacks is dropped from every row, and said once, with the way to
    # get the new fields.
    lsCols = set(r[1] for r in c.execute("pragma table_info(stations)"))
    lsAll = set()
    for dRow in lsRows: lsAll.update(dRow.keys())
    lsMissing = sorted(k for k in lsAll if k not in lsCols)
    if lsMissing:
        # Cannot happen after the shape check at the start; said plainly if it does.
        say("The copy lacks columns the catalog needs: " + ", ".join(lsMissing) + ". Run fetchStations --fresh.")
        logLine("missing columns: " + ", ".join(lsMissing)); c.close(); return 1
    dHave = {r[0]: r[1] for r in c.execute("select source_id, station_id from stations where source_id is not null and source_id <> ''")}
    # WHAT CHANGED, SAID HONESTLY (2 November 2026, from Quill Radio's catalog requirements: the listener can always
    # answer how old the catalog is and what changed last time). Every station already here used to be rewritten and
    # given a new edited time on every refresh, so "updated" counted the whole table and sorting by edited buried the
    # listener's own recent changes under the refresh. Now a station is rewritten only when a catalog fact really
    # changed; one that did not change only has its last_seen moved. The age of the catalog is said first.
    try:
        sLast = (c.execute("select max(last_seen) from stations where coalesce(source,'') <> 'mine'").fetchone() or [""])[0] or ""
        if sLast:
            iDays = (datetime.datetime.now() - datetime.datetime.fromisoformat(str(sLast)[:19].replace(" ", "T"))).days
            say("The catalog was last refreshed on %s, %s." % (str(sLast)[:10], "today" if iDays <= 0 else ("1 day ago" if iDays == 1 else "%d days ago" % iDays)))
    except Exception as oError:
        logLine("catalog age could not be read: %s" % oError)
    iAdded = iChanged = iSame = 0
    for dRow in lsRows:
        sKey = dRow.get("source_id", "")
        if not sKey: continue
        dRow["last_seen"] = sNow
        # The listener's fields are never in an update, whatever a source
        # handed over: the rule is enforced here, not trusted upstream.
        lsTheirs = ("status", "rating", "notes")
        for sTheirs in lsTheirs: dRow.pop(sTheirs, None)
        if "tags" in dRow:
            sTagsNew = dRow.pop("tags")
            if sKey in dHave:
                sHave = (c.execute("select tags from stations where station_id = ?", (dHave[sKey],)).fetchone() or [""])[0]
                c.execute("update stations set tags = ? where station_id = ?", (addLines(sHave, sTagsNew.split("\n")), dHave[sKey]))
            else:
                dRow["tags"] = sTagsNew
        # What --enrich learned is kept across a catalog refresh too: the
        # catalog never had a slogan or a description to overwrite them with,
        # and its genre is merged into what the probe added rather than
        # replacing it.
        if sKey in dHave:
            dRow.pop("slogan", None); dRow.pop("description", None); dRow.pop("probed", None)
            try:
                sOld = (c.execute("select genre from stations where station_id = ?", (dHave[sKey],)).fetchone() or [""])[0] or ""
                for sWord in [w.strip() for w in sOld.split(",") if w.strip()]:
                    if sWord.lower() not in dRow.get("genre", "").lower():
                        dRow["genre"] = (dRow.get("genre", "") + ", " if dRow.get("genre") else "") + sWord
            except Exception: pass
        if sKey in dHave:
            lsCols = [sCol for sCol in dRow if sCol not in ("source_id", "last_seen")]
            oOld = c.execute("select %s from stations where station_id = ?" % ", ".join('"%s"' % sCol for sCol in lsCols), (dHave[sKey],)).fetchone() if lsCols else ()
            bChanged = any(str(vOld if vOld is not None else "") != str(dRow[sCol] if dRow[sCol] is not None else "") for sCol, vOld in zip(lsCols, oOld or ()))
            if bChanged:
                sSet = ", ".join('"%s" = ?' % k for k in dRow if k != "source_id")
                c.execute('update stations set %s, edited = CURRENT_TIMESTAMP where station_id = ?' % sSet,
                          [v for k, v in dRow.items() if k != "source_id"] + [dHave[sKey]])
                iChanged += 1
            else:
                c.execute("update stations set last_seen = ? where station_id = ?", (sNow, dHave[sKey]))
                iSame += 1
        else:
            # THE PRIME DECIDES WHETHER IT IS HERE (24 November 2026). A station is known by its name and stream address;
            # one another source already brought keeps its record, and this source fills only what it lacks. Inserting it
            # again would break the prime's uniqueness and stop the run.
            oHere = c.execute("select station_id from stations where coalesce(cast(name as text), '') = ? and coalesce(cast(stream_url as text), '') = ?",
                              (str(dRow.get("name") or ""), str(dRow.get("stream_url") or ""))).fetchone()
            if oHere:
                lsFill = [k for k in dRow if k not in ("name", "stream_url", "tags", "last_seen")]
                oOld = c.execute("select %s from stations where station_id = ?" % ", ".join('"%s"' % k for k in lsFill), (oHere[0],)).fetchone() if lsFill else ()
                lsBlank = [k for k, vOld in zip(lsFill, oOld or ()) if vOld in (None, "") and dRow[k] not in (None, "")]
                if lsBlank:
                    c.execute("update stations set %s where station_id = ?" % ", ".join('"%s" = ?' % k for k in lsBlank), [dRow[k] for k in lsBlank] + [oHere[0]])
                    iChanged += 1
                else:
                    iSame += 1
                c.execute("update stations set last_seen = ? where station_id = ?", (sNow, oHere[0]))
                continue
            dRow["status"] = "untried"
            c.execute("insert into stations (%s) values (%s)" % (",".join('"%s"' % k for k in dRow), ",".join("?" * len(dRow))), list(dRow.values()))
            iAdded += 1
    # pick lists from what is now in the table, for F4
    for sFld in ("country", "language", "codec", "source"):
        c.execute("delete from defs where tbl = 'stations' and fld = ? and src = 'fetched'", (sFld,))
        lsVals = [r[0] for r in c.execute("select distinct %s from stations where %s <> '' order by lower(%s)" % (sFld, sFld, sFld))]
        for iOrd, sVal in enumerate(lsVals, 1):
            c.execute("insert or ignore into defs (src, tbl, fld, val, ordinal) values ('fetched','stations',?,?,?)", (sFld, sVal, iOrd))
    c.commit()
    iTotal = c.execute("select count(*) from stations").fetchone()[0]
    c.close()
    say("%d %s added, %d changed and %d unchanged; the database now holds %d. Your status, rating, notes and tags were kept." % (iAdded, "station" if iAdded == 1 else "stations", iChanged, iSame, iTotal))
    # SAID ONCE (12 November 2026): a step that merges and goes on -- iHeartRadio's -- passes no log name, and the
    # run that called it says where the log is and that it finished, so neither is said twice.
    if sLog:
        say("The log is " + sLog)
        logLine("finished " + datetime.datetime.now().isoformat())
    return 0

if __name__ == "__main__":
    sys.exit(main())
