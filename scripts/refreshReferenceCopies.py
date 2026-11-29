"""refreshReferenceCopies.py -- puts back a reference database's working copy when it has drifted from its template.

WHY (28 November 2026). A reference database -- one whose template .inix says FollowTemplate = yes, such as
TalkingBookTopics or DisabilityEmployment -- is read, not edited: DbDo replaces its working copy in
%LOCALAPPDATA%\\DbDo\\data whenever the template is newer. But a working copy changed after the template was built is
newer than the template, so it is kept until the template is next rebuilt. testSay's run of 28 November 2026 deleted a
record from the working copy of TalkingBookTopics -- a stray Delete key and an unasked "Delete the current record?" --
and nothing would have put it back for weeks. This runs in DbDo's build: for each reference template, a working copy
whose tables hold a different number of records from the template's is replaced by the template, the old copy kept
beside it as <name>.db.before-refresh.bak (one, replaced each time). Record counts, not times: DbDo writes to a copy
just by opening it, so a newer copy is usual and says nothing; a missing or added record is what matters.

SAFE BY RULE. A copy with a -wal or -shm file beside it may be open in DbDo, or hold changes not yet in the file, so it
is left alone and the log says so; the build never closes DbDo. A database that is not a reference is never touched:
those are the person's own. The template is copied to <name>.db.new first and swapped in with os.replace, so a failure
leaves the working copy as it was.

Usage: scripts\\refreshReferenceCopies            check and refresh
       scripts\\refreshReferenceCopies --dry-run  say what it would do
Log: logs\\DbDo-refreshReferenceCopies-<yyyyMMdd-HHmmss>.log
"""
import argparse, datetime, os, platform, shutil, sqlite3, sys

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sProject = os.path.dirname(sScriptDir)
sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
sLogPath = os.path.join(sProject, "logs", "DbDo-refreshReferenceCopies-" + sStamp + ".log")


def logLine(sText):
    """One line in the log, time-stamped."""
    try:
        os.makedirs(os.path.dirname(sLogPath), exist_ok=True)
        with open(sLogPath, "a", encoding="utf-8-sig") as fLog:
            fLog.write(datetime.datetime.now().isoformat(timespec="milliseconds") + "  " + sText + "\n")
    except OSError:
        pass


def sayLine(sText):
    """A line for the console and the log."""
    print(sText, flush=True)
    logLine("SAY: " + sText)


def followsTemplate(sInix):
    """Whether a template's .inix says FollowTemplate = yes, in any case and spacing."""
    try:
        with open(sInix, encoding="utf-8-sig") as fIn:
            for sLine in fIn:
                if "=" not in sLine or sLine.lstrip().startswith(";"): continue
                sName, sValue = [s.strip() for s in sLine.split("=", 1)]
                if sName.lower() == "followtemplate": return sValue.lower() == "yes"
    except OSError as oError:
        logLine("not read: " + sInix + ": " + str(oError))
    return False


setDbDoTables = {"defs", "files", "maps"}


def recordCounts(sPath):
    """{table: records} for the ordinary tables of a database, read-only."""
    oDb = sqlite3.connect("file:" + sPath.replace("\\", "/") + "?mode=ro", uri=True)
    try:
        lTables = [r[0] for r in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' "
                                             "AND sql NOT LIKE 'CREATE VIRTUAL%'")]
        dCounts = {}
        for sTable in lTables:
            try: dCounts[sTable] = oDb.execute('SELECT count(*) FROM "' + sTable.replace('"', '""') + '"').fetchone()[0]
            except sqlite3.DatabaseError: dCounts[sTable] = -1
        return dCounts
    finally:
        oDb.close()


def templateFolders():
    """Where templates are: the project's own, and the ones the build keeps for this person in %LOCALAPPDATA%."""
    lFolders = [os.path.join(sProject, "templates")]
    sLocal = os.environ.get("LOCALAPPDATA", "")
    if sLocal: lFolders.append(os.path.join(sLocal, "DbDo", "templates"))
    return [s for s in lFolders if os.path.isdir(s)]


def main():
    oParser = argparse.ArgumentParser(description="Put back reference databases' working copies that have drifted from their templates.")
    oParser.add_argument("--dry-run", action="store_true", help="say what would be done, and do nothing")
    oArgs = oParser.parse_args()
    logLine("refreshReferenceCopies start pid=%d" % os.getpid())
    logLine("env script=%s python=%s platform=%s cwd=%s argv=%s" % (os.path.abspath(__file__), sys.version.split()[0], platform.platform(), os.getcwd(), sys.argv))
    sLocal = os.environ.get("LOCALAPPDATA", "")
    if not sLocal:
        sayLine("Reference copies: no LOCALAPPDATA, so there are no working copies to check.")
        return 0
    sData = os.path.join(sLocal, "DbDo", "data")
    logLine("data folder: " + sData)
    iRefreshed, iChecked, iLeft = 0, 0, 0
    setDone = set()
    for sFolder in templateFolders():
        for sName in sorted(os.listdir(sFolder), key=str.lower):
            if sName.lower() in setDone: continue
            sTemplate = os.path.join(sFolder, sName, sName + ".db")
            sInix = os.path.join(sFolder, sName, sName + ".inix")
            if not (os.path.isfile(sTemplate) and os.path.isfile(sInix)): continue
            if not followsTemplate(sInix):
                logLine(sName + ": not a reference database (no FollowTemplate = yes); never touched")
                continue
            setDone.add(sName.lower())
            sCopy = os.path.join(sData, sName, sName + ".db")
            if not os.path.isfile(sCopy):
                logLine(sName + ": no working copy at " + sCopy)
                continue
            iChecked += 1
            nTemplate, nCopy = os.path.getmtime(sTemplate), os.path.getmtime(sCopy)
            logLine("%s: template %s (%s), copy %s (%s)" % (sName, sTemplate, datetime.datetime.fromtimestamp(nTemplate).isoformat(timespec="seconds"),
                                                             sCopy, datetime.datetime.fromtimestamp(nCopy).isoformat(timespec="seconds")))
            if nCopy <= nTemplate + 2:
                logLine(sName + ": the copy is not newer than its template; DbDo follows the template itself")
                continue
            lsSide = [s for s in (sCopy + "-wal", sCopy + "-shm") if os.path.exists(s)]
            if not lsSide:
                try:
                    dTemplate, dCopy = recordCounts(sTemplate), recordCounts(sCopy)
                except sqlite3.DatabaseError as oError:
                    logLine(sName + ": counts not read: " + str(oError))
                    dTemplate, dCopy = {}, {"(unreadable)": -1}
                # THE DATA TABLES ONLY: DbDo keeps a person's view of a database -- its order, filter and place -- in its own
                # tables, defs, maps and files, and may add one; those changing is use, not drift.
                lDiffer = ["%s %s here, %s in the template" % (s, dCopy.get(s, "none"), dTemplate.get(s, "none"))
                           for s in sorted(dTemplate, key=str.lower) if s.lower() not in setDbDoTables and dTemplate.get(s) != dCopy.get(s)]
                if not lDiffer:
                    logLine(sName + ": every table holds the template's number of records; left as it is")
                    continue
                logLine(sName + ": differs from its template: " + "; ".join(lDiffer))
            lsSide = [s for s in (sCopy + "-wal", sCopy + "-shm") if os.path.exists(s)]
            if lsSide:
                iLeft += 1
                sayLine("Reference copies: %s was changed after its template was built, but it may be open (%s), so it is left; the next build tries again." % (sName, ", ".join(os.path.basename(s) for s in lsSide)))
                continue
            if oArgs.dry_run:
                sayLine("Reference copies: %s would be put back from its template (dry run)." % sName)
                continue
            sNew, sBackup = sCopy + ".new", sCopy + ".before-refresh.bak"
            try:
                shutil.copy2(sTemplate, sNew)
                shutil.copy2(sCopy, sBackup)
                os.replace(sNew, sCopy)
                # The copy is the template's again; it takes the time it was refreshed, which is newer than the template,
                # so it is marked as copied now and the next build sees the two as the same.
                os.utime(sCopy, (nTemplate, nTemplate))
                iRefreshed += 1
                sayLine("Reference copies: put back %s from its template; the changed copy is kept as %s." % (sName, os.path.basename(sBackup)))
            except OSError as oError:
                iLeft += 1
                sayLine("Reference copies: %s could not be put back: %s. The working copy is as it was." % (sName, oError))
                try:
                    if os.path.exists(sNew): os.remove(sNew)
                except OSError:
                    pass
    sayLine("Reference copies: %d checked, %d put back, %d left." % (iChecked, iRefreshed, iLeft))
    logLine("refreshReferenceCopies end exit 0")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as oError:
        import traceback
        logLine("FAILED: " + traceback.format_exc())
        print("Reference copies were not checked: " + str(oError) + ". The log is " + sLogPath, flush=True)
        sys.exit(1)
