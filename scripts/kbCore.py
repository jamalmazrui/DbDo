r"""kbCore.py -- what every knowledge-base builder in DbDo's scripts shares.

WHY (27 November 2026). Two builders each carried the same hundred lines: finding the source folder, deciding whether a
rebuild is due, the log, building beside the old file and swapping it in, the defs sentences, the full-text index with
its sample searches, and the size lines. Those lines live here once, and each builder holds only what its collection
needs. The knowledge-base checklist in the kit's homer-db skill is the standard each builder is held to; this module
does the parts of it that never differ.

    import kbCore
    oKb = kbCore.Builder("DisabilityEmployment", "DisabilityEmployment", __file__)   # database, source folder, script
    sFolder = oKb.sourceFolder(lsArgs, lambda s: [...source files...])
    if bDue and not oKb.isDue(): return 0
    oKb.startLog(); oDb = oKb.newDatabase(); ... tables and rows ...
    oKb.describe(oDb, dDescriptions); oKb.index(oDb, "pubs", "pub_id", ["title", "body"], "bm25(10.0, 1.0)", lsSamples, ["title"])
    oKb.finish(oDb, sSummary)

PUBLIC FROM 28 November 2026, when DisabilityEmployment, a shipped template, came to be built with it.
"""

import datetime, hashlib, io, os, platform, re, sqlite3, string, sys, time, urllib.parse

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

sKit = os.environ.get("HomerDev") or r"C:\HomerDev"
for sPath in (os.path.join(sKit, "scripts"), os.path.join(sKit, "exec", "Python")):
    if os.path.isdir(sPath) and sPath not in sys.path: sys.path.append(sPath)

import homerFts
import makeMusicTrail as trail

sProject = os.path.dirname(sHere)
iSampleHits = 3


def plural(iCount, sOne, sMany=""):
    return "%s %s" % ("{:,}".format(iCount), sOne if iCount == 1 else (sMany or sOne + "s"))


def fileUrl(sPath, sId=""):
    """A file:/// address for a file on this computer, with its anchor."""
    sUrl = "file:///" + urllib.parse.quote(os.path.abspath(sPath).replace("\\", "/").lstrip("/"), safe="/:")
    return sUrl + ("#" + sId if sId else "")


def logSizes(oDb, fnLog):
    """Where a database's room goes: each table and index from dbstat; where this SQLite has no dbstat, as the Python on
    Jamal's machine has not (27 November 2026), each text field of 100 KB or more, summed from its values."""
    try:
        for sName, iBytes in oDb.execute("SELECT name, sum(pgsize) FROM dbstat GROUP BY name ORDER BY 2 DESC LIMIT 12").fetchall():
            fnLog("SIZE %s: %s KB" % (sName, "{:,}".format(iBytes // 1024)))
        return True
    except Exception as oError:
        fnLog("SIZE: dbstat is not in this SQLite (%s); the larger fields instead" % oError)
    lsTables = [r[0] for r in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite%' AND name NOT LIKE '%fts%'")]
    lSizes = []
    for sTable in lsTables:
        for oColumn in oDb.execute('PRAGMA table_info("%s")' % sTable).fetchall():
            iBytes = oDb.execute('SELECT coalesce(sum(length(CAST("%s" AS BLOB))), 0) FROM "%s"' % (oColumn[1], sTable)).fetchone()[0]
            if iBytes >= 1024 * 100: lSizes.append((iBytes, "%s.%s" % (sTable, oColumn[1])))
    for iBytes, sName in sorted(lSizes, reverse=True)[:12]: fnLog("SIZE %s: %s KB" % (sName, "{:,}".format(iBytes // 1024)))
    return False


def packFiles(sDb, fnLog):
    """THE .db IS THE WHOLE PACKAGE (28 November 2026, Jamal: "it should always be possible to share a DbDo .db file that
    contains all ingredients for benefiting from that file as a self contained package"). The full-text index is already
    a table inside the file; this packs the template folder's settings (.inix, carried as settings.inix), saved searches
    (.sql), scripts and reports into the file's files table, with describeFields' own packCarried, the same code DbDo's
    build uses, so a builder run alone still makes a database that can be handed to anyone. Answers how many it carried;
    -1 when the kit's column types are not on this computer, in which case the build's describeFields packs them."""
    try:
        import describeFields
        describeFields.logLine = lambda sText: fnLog("PACK " + sText)
        iWritten = describeFields.packCarried(sDb, os.path.basename(os.path.dirname(sDb)), False)
        oDb = sqlite3.connect(sDb)
        lsCarried = [r[0] for r in oDb.execute("SELECT name FROM files ORDER BY name")] if oDb.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'files'").fetchone() else []
        oDb.close()
        fnLog("PACKED %s now carries %s: %s" % (os.path.basename(sDb), plural(len(lsCarried), "file"), ", ".join(lsCarried) or "none"))
        return iWritten
    except Exception as oError:
        fnLog("PACK not done here (%s); DbDo's build packs the template's files with describeFields" % oError)
        return -1


class Builder:
    def __init__(self, sName, sFolderName, sScript):
        self.sName = sName
        self.sFolderName = sFolderName
        self.sScript = os.path.abspath(sScript)
        self.sTemplate = os.path.join(sProject, "templates", sName)
        self.sTarget = os.path.join(self.sTemplate, sName + ".db")
        self.lsSources = []
        self.fLog = None
        self.sLogPath = ""
        self.nStart = time.time()
        self.nBeat = time.time()
        self.sCode = ""

    def log(self, sText):
        if self.fLog is None: return False
        self.fLog.write(datetime.datetime.now().strftime("%H:%M:%S") + " " + sText + "\n")
        self.fLog.flush()
        return True

    def say(self, sText):
        print(sText, flush=True)
        return self.log("SAY " + sText)

    def heartbeat(self, sText, bForce=False):
        """A console line at least every ten seconds, or when asked."""
        if bForce or time.time() - self.nBeat >= 10:
            self.say(sText)
            self.nBeat = time.time()
        return True

    def startLog(self):
        sLogs = os.path.join(sProject, "logs")
        os.makedirs(sLogs, exist_ok=True)
        # NAMED FOR THE DATABASE, NOT THE SCRIPT: one script may build several, in the same second.
        self.sLogPath = os.path.join(sLogs, "DbDo-make%s-%s.log" % (self.sName, datetime.datetime.now().strftime("%Y%m%d-%H%M%S")))
        self.fLog = open(self.sLogPath, "w", encoding="utf-8-sig", newline="\r\n")
        self.log("%s started; Python %s at %s on %s; SQLite %s" % (os.path.basename(self.sScript), platform.python_version(), sys.executable,
                 platform.platform(), sqlite3.sqlite_version))
        self.log("script %s; core %s; cwd %s; command line %s" % (self.sScript, os.path.abspath(__file__), os.getcwd(), " ".join(sys.argv)))
        self.log("target %s" % self.sTarget)
        self.nStart = time.time()
        return self.sLogPath

    def sourceFolder(self, lsArgs, fnFiles):
        """The source folder: named, from the environment variable of the folder's name, or at a drive's root; "" when
        none. fnFiles gives a folder's source files; a folder with none is passed over."""
        lsPlaces = [s for s in lsArgs if not s.startswith("--")]
        if os.environ.get(self.sFolderName): lsPlaces.append(os.environ[self.sFolderName])
        lsPlaces += [sDrive + ":\\" + self.sFolderName for sDrive in string.ascii_uppercase]
        for sPlace in lsPlaces:
            if os.path.isdir(sPlace):
                lsFiles = fnFiles(sPlace)
                if lsFiles:
                    self.lsSources = lsFiles
                    return os.path.abspath(sPlace)
        return ""

    def codeFingerprint(self, lsExtra=None):
        """A SHA-256 over the builder, this core and the kit modules named in lsExtra, by their contents."""
        oHash = hashlib.sha256()
        for sPath in [self.sScript, os.path.abspath(__file__)] + list(lsExtra or []):
            if os.path.isfile(sPath):
                oHash.update(os.path.basename(sPath).lower().encode("utf-8") + b"\0")
                with open(sPath, "rb") as oFile: oHash.update(hashlib.sha256(oFile.read()).digest())
        return oHash.hexdigest()

    def stampPath(self):
        """data\\kbBuilds.inix: the code fingerprint each database was last built with, kept on this disk only."""
        return os.path.join(sProject, "data", "kbBuilds.inix")

    def readStamps(self):
        """Every database's recorded build, from data\\kbBuilds.inix: {name: {key: value}}."""
        dStamps, sCurrent = {}, ""
        sPath = self.stampPath()
        if not os.path.isfile(sPath): return dStamps
        for sLine in io.open(sPath, "rb").read().decode("utf-8-sig", "replace").splitlines():
            oSection = re.match(r"^\[(.+)\]$", sLine.strip())
            if oSection:
                sCurrent = oSection.group(1)
                dStamps.setdefault(sCurrent, {})
            elif sCurrent and "=" in sLine:
                sKey, sValue = sLine.split("=", 1)
                dStamps[sCurrent][sKey.strip()] = sValue.strip()
        return dStamps

    def recordBuild(self):
        """Records the code fingerprint this database was just built with, keeping the other databases' lines."""
        dStamps = self.readStamps()
        dStamps[self.sName] = {"built": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "code": self.sCode or self.codeFingerprint()}
        lsLines = ["; The code each knowledge base was last built with, by content, so a builder delivered with an older file",
                   "; date still rebuilds its database. Kept by scripts\\kbCore.py, on this disk only."]
        for sName in sorted(dStamps, key=str.lower):
            lsLines += ["", "[%s]" % sName] + ["%s=%s" % t for t in sorted(dStamps[sName].items())]
        sPath = self.stampPath()
        os.makedirs(os.path.dirname(sPath), exist_ok=True)
        io.open(sPath + ".writing", "wb").write(b"\xef\xbb\xbf" + ("\r\n".join(lsLines) + "\r\n").encode("utf-8"))
        os.replace(sPath + ".writing", sPath)
        self.log("BUILT WITH code %s, recorded in %s" % (dStamps[self.sName]["code"], sPath))
        return True

    def hasFact(self, sFact):
        """True when the built database's defs carry the database-level fact named, such as license."""
        try:
            oDb = sqlite3.connect("file:%s?mode=ro" % self.sTarget.replace("\\", "/"), uri=True)
            try: return oDb.execute("SELECT count(*) FROM defs WHERE fld = ? AND coalesce(tbl, '') IN ('', '*') AND coalesce(val, '') <> ''", (sFact,)).fetchone()[0] > 0
            finally: oDb.close()
        except sqlite3.Error:
            return False

    def isDue(self, lsExtra=None):
        r"""True when the database is missing; when its builder, this core or a kit module named in lsExtra (the kit's
        bestMarkdown, whose choices make the bodies) differs in content from what it was last built with; when its
        builder writes the database's facts and the database has none; or when a source file is newer than it.

        BY CONTENT, NOT DATE (30 November 2026). makeWCAG gained WCAG's license and notice facts, and the build did not
        rebuild WCAG: the script came out of a zip carrying the date it was packed, older than the database the build
        before had rewritten, so comparing dates said nothing had changed. The code is now compared by its SHA-256 with
        what data\kbBuilds.inix recorded at the last build. A database with no record yet is not rebuilt for that alone,
        since a knowledge base can take many minutes: the date rule decides, as before, and the record starts now. A
        builder that writes facts (it calls facts()) rebuilds a database that lacks them. The source files, which can be
        thousands, are still compared by date."""
        self.sCode = self.codeFingerprint(lsExtra)
        if not os.path.isfile(self.sTarget): return True
        nBuilt = os.path.getmtime(self.sTarget)
        bByDate = any(os.path.isfile(s) and os.path.getmtime(s) > nBuilt for s in [self.sScript, os.path.abspath(__file__)] + list(lsExtra or []) + list(self.lsSources))
        sRecorded = self.readStamps().get(self.sName, {}).get("code", "")
        try: bWritesFacts = "oKb.facts(" in io.open(self.sScript, encoding="utf-8-sig", errors="replace").read()
        except OSError: bWritesFacts = False
        if bWritesFacts and not self.hasFact("license"): return True
        if sRecorded: return sRecorded != self.sCode or any(os.path.isfile(s) and os.path.getmtime(s) > nBuilt for s in self.lsSources)
        if not bByDate: self.recordBuild()
        return bByDate

    def newDatabase(self):
        """A new file beside the old one, with defs and maps as every template has them."""
        os.makedirs(self.sTemplate, exist_ok=True)
        self.sNew = self.sTarget + ".building"
        for sPath in (self.sNew, self.sNew + "-journal"):
            if os.path.exists(sPath): os.remove(sPath)
        oDb = sqlite3.connect(self.sNew)
        oDb.execute("PRAGMA journal_mode = DELETE")
        for sStatement in [x for x in trail.systemDdl() if not x.startswith("CREATE TABLE views")]: oDb.execute(sStatement)
        return oDb

    def table(self, oDb, sTable, sId, lsFields, lsLook, lsPrime, dTypes, lsIndexed=None):
        """A user table in the Trail conventions, with an index on each field named in lsIndexed."""
        for sStatement in trail.tableDdl(sTable, sId, lsFields, lsLook, lsPrime, dTypes): oDb.execute(sStatement)
        for sField in lsIndexed or []: oDb.execute('CREATE INDEX "idx_%s_%s" ON "%s" ("%s")' % (sTable, sField, sTable, sField))
        return True

    def describe(self, oDb, dDescriptions):
        """The database's, each table's and each field's sentence, in its own defs, for Shift+F1."""
        sSource = os.path.splitext(os.path.basename(self.sScript))[0]
        for (sTbl, sFld), sSentence in sorted(dDescriptions.items()):
            oDb.execute("INSERT INTO defs (src, tbl, fld, val, descrip) VALUES (?, ?, ?, ?, ?)", (sSource, sTbl, sFld or None, None, sSentence))
        oDb.commit()
        return len(dDescriptions)

    def facts(self, oDb, dFacts):
        """The database's standard facts (29 November 2026, the library plan): one defs row each, naming no table, whose
        field is the fact's name and whose value is the fact -- license, licenseUrl, notice, source, sourceUrl. The kit's
        publishLibrary reads them, and a database without license and source cannot be published. The version fact is
        not written here: the build stamps it on the prepared copy, so a rebuild alone never changes it."""
        for sName, sValue in sorted(dFacts.items()):
            if sValue: oDb.execute("INSERT INTO defs (src, tbl, fld, val) VALUES (?, NULL, ?, ?)", ("facts", sName, sValue))
        oDb.commit()
        self.log("FACTS " + "; ".join("%s=%s" % t for t in sorted(dFacts.items())))
        return len(dFacts)

    def index(self, oDb, sTable, sId, lsColumns, sRank, lsSamples, lsShown):
        """The full-text index, its rank, and each sample search's count and first hits in the log."""
        if not homerFts.available(oDb):
            self.say("This Python's SQLite has no FTS5, so the database has no full-text index.")
            return ""
        # THE HOMER INDEX FROM THE START (7 December 2026): notes and tags are indexed whenever the table has them, as
        # homerFts.conform would make them at the template check, with weights 1 and 2 after the builder's own.
        lsHave = [r[1] for r in oDb.execute('PRAGMA table_info("%s")' % sTable)]
        lsExtra = [s for s in ("notes", "tags") if s in lsHave and s not in lsColumns]
        if lsExtra:
            lsColumns = list(lsColumns) + lsExtra
            sRank = sRank.rstrip().rstrip(")") + "".join(", 1.0" if s == "notes" else ", 2.0" for s in lsExtra) + ")"
        sFts = homerFts.createIndex(oDb, sTable, sId, lsColumns, sPrefix="")
        oDb.execute("INSERT INTO %s (%s, rank) VALUES ('rank', '%s')" % (sFts, sFts, sRank))
        homerFts.optimize(oDb, sFts)
        sProblem = homerFts.integrityProblem(oDb, sFts)
        self.log("FTS %s: %s" % (sFts, sProblem or "sound"))
        if sProblem: self.say("The full-text index is not sound: %s" % sProblem)
        sShown = ", ".join("t.\"%s\"" % s for s in lsShown)
        for sMatch in lsSamples:
            try:
                iHits = oDb.execute("SELECT count(*) FROM %s WHERE %s MATCH ?" % (sFts, sFts), (sMatch,)).fetchone()[0]
                lTop = oDb.execute("SELECT %s FROM %s JOIN \"%s\" t ON t.\"%s\" = %s.rowid WHERE %s MATCH ? ORDER BY %s.rank LIMIT %d"
                                   % (sShown, sFts, sTable, sId, sFts, sFts, sFts, iSampleHits), (sMatch,)).fetchall()
                self.log("SEARCH %s: %s; first %s" % (sMatch, plural(iHits, "match", "matches"), "; ".join(": ".join(str(x) for x in t) for t in lTop)))
            except Exception as oError:
                self.log("SEARCH %s failed: %s" % (sMatch, oError))
        oDb.commit()
        return sFts

    def finish(self, oDb, sSummary):
        """VACUUM, the size of each table, the new file swapped in, and the totals said."""
        oDb.commit()
        oDb.close()
        # DbDo'S OWN REPAIRS BEFORE THE SWAP (28 November 2026), as a magazine-archive builder does: the build's checkTemplates
        # --repair otherwise found defs out of its order and without its lookup index after every rebuild, and rewrote the
        # file. Done here, once, on the new copy, so the database a builder leaves is the one that ships.
        try:
            import checkTemplates as templateCheck
            templateCheck.sLogPath = self.sLogPath
            iRepairs, iErrors = len(templateCheck.lRepairs), len(templateCheck.lErrors)
            templateCheck.repair(self.sName, self.sNew)
            for sRepair in templateCheck.lRepairs[iRepairs:]: self.log("REPAIR " + sRepair)
            for sError in templateCheck.lErrors[iErrors:]: self.log("REPAIR FAILED " + sError)
        except Exception as oError:
            self.log("REPAIR not done here (%s); the build's checkTemplates --repair does it" % oError)
        oDb = sqlite3.connect(self.sNew)
        oDb.execute("VACUUM")
        logSizes(oDb, self.log)
        oDb.close()
        if os.path.exists(self.sTarget): os.remove(self.sTarget)
        os.replace(self.sNew, self.sTarget)
        packFiles(self.sTarget, self.log)
        self.recordBuild()
        iBytes = os.path.getsize(self.sTarget)
        iSourceBytes = sum(os.path.getsize(s) for s in self.lsSources if os.path.isfile(s))
        self.log("SIZE file: %s KB; %d seconds; the source files hold %s KB, so the database is %.1f times their size" % (
            "{:,}".format(iBytes // 1024), int(time.time() - self.nStart), "{:,}".format(iSourceBytes // 1024), iBytes / float(max(iSourceBytes, 1))))
        self.say("%s.db: %s, %s MB." % (self.sName, sSummary, "{:,.1f}".format(iBytes / 1e6)))
        self.say("Log: " + self.sLogPath)
        return 0
