"""undoWalkRecord.py -- takes back the county row a build's tutorial walk added to the person's own AmericanPlaces.

WHAT HAPPENED (13 December 2026). The build filmed Tutorial 4, Track Job Leads. Its walk pressed Control+Shift+O and
Enter to open JobTrail, but Enter took the first template in the list, AmericanPlaces, and the walk went on to add a
record: "Record added, 3223 of 3223" in counties. That was the person's own working copy, in
%LOCALAPPDATA%\\DbDo\\data\\AmericanPlaces, since the walk ran on their real per-user folder. Kit 1.462.0 now runs every
build walk in a sandbox, and the tutorial now chooses JobTrail by name; this script undoes what the walk did.

WHAT IT REMOVES, AND ONLY THAT. A row of counties whose county_id the shipped template does not have, with no geoid and
no population. Every real county has its Census geoid; the walk typed no numbers. More than three such rows would mean
something else is going on, so then nothing is removed and the log says so. The person's copy is backed up beside itself
first, as AmericanPlaces.db.before-undoWalkRecord. It runs once: notes\\undoWalkRecord.done records that it ran.

    python scripts\\undoWalkRecord.py        run by build.cmd; logs to logs\\DbDo-undoWalkRecord-<stamp>.log
"""

import datetime, os, platform, shutil, sqlite3, subprocess, sys, traceback

iMostRows = 3

sHere = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
sLogPath = os.path.join(sHere, "logs", "DbDo-undoWalkRecord-" + sStamp + ".log")
sDone = os.path.join(sHere, "notes", "undoWalkRecord.done")


def logLine(sText):
    os.makedirs(os.path.dirname(sLogPath), exist_ok=True)
    with open(sLogPath, "a", encoding="utf-8-sig") as fOut: fOut.write(datetime.datetime.now().strftime("%H:%M:%S ") + sText + "\n")


def sayLine(sText):
    logLine("SAY " + sText)
    print(sText, flush=True)


def markDone(sWhy):
    os.makedirs(os.path.dirname(sDone), exist_ok=True)
    with open(sDone, "w", encoding="utf-8-sig") as fOut: fOut.write(datetime.datetime.now().isoformat(timespec="seconds") + " " + sWhy + "\n")
    logLine("marked done: " + sDone)


def dbDoRunning():
    try:
        oRun = subprocess.run(["tasklist", "/fi", "imagename eq DbDo.exe", "/nh"], capture_output=True, text=True, timeout=30)
        logLine("tasklist exit %d: %s" % (oRun.returncode, oRun.stdout.strip()[:200]))
        return "dbdo.exe" in oRun.stdout.lower()
    except Exception as oError:
        logLine("tasklist did not run: %s" % oError)
        return False


def main():
    logLine("undoWalkRecord: %s; Python %s; %s; cwd %s; command line %s" % (os.path.abspath(__file__), sys.version.split()[0], platform.platform(), os.getcwd(), " ".join(sys.argv)))
    if os.path.isfile(sDone):
        logLine("already done: " + open(sDone, encoding="utf-8-sig").read().strip())
        return 0
    sTemplate = os.path.join(sHere, "templates", "AmericanPlaces", "AmericanPlaces.db")
    sCopy = os.path.join(os.environ.get("LOCALAPPDATA", ""), "DbDo", "data", "AmericanPlaces", "AmericanPlaces.db")
    logLine("settings: template %s; the person's copy %s; at most %d rows" % (sTemplate, sCopy, iMostRows))
    if not os.path.isfile(sCopy):
        markDone("no copy of AmericanPlaces in the data folder, so nothing to take back"); return 0
    if not os.path.isfile(sTemplate):
        logLine("no template to compare with at %s; tried again next build" % sTemplate); return 0
    if dbDoRunning():
        sayLine("DbDo is open, so the walk's AmericanPlaces row waits to be taken back until a build when it is closed.")
        return 0
    with sqlite3.connect(sTemplate) as oTemplate:
        setIds = set(r[0] for r in oTemplate.execute("select county_id from counties"))
    logLine("template counties: %d" % len(setIds))
    oCopy = sqlite3.connect(sCopy)
    try:
        lsColumns = [r[1] for r in oCopy.execute("pragma table_info(counties)")]
        lRows = [r for r in oCopy.execute("select * from counties where (geoid is null or trim(geoid) = '') and population is null")]
        iId = lsColumns.index("county_id")
        lRows = [r for r in lRows if r[iId] not in setIds]
        for r in lRows: logLine("candidate: " + "; ".join("%s=%r" % (c, v) for c, v in zip(lsColumns, r)))
        if not lRows:
            markDone("no row of counties the walk could have added"); return 0
        if len(lRows) > iMostRows:
            sayLine("AmericanPlaces has %d county rows with no geoid or population that the template lacks; more than a walk added, so none was removed. The log lists them." % len(lRows))
            markDone("%d candidate rows, more than %d; none removed" % (len(lRows), iMostRows)); return 0
        sBackup = sCopy + ".before-undoWalkRecord"
        shutil.copy2(sCopy, sBackup)
        logLine("backed up to " + sBackup)
        with oCopy:
            for r in lRows: oCopy.execute("delete from counties where county_id = ?", (r[iId],))
        sayLine("Took back %s the build's tutorial walk added to your AmericanPlaces; your copy before it is beside it as AmericanPlaces.db.before-undoWalkRecord." %
                ("the county row" if len(lRows) == 1 else "the %d county rows" % len(lRows)))
        markDone("removed %d row(s): county_id %s" % (len(lRows), ", ".join(str(r[iId]) for r in lRows)))
        return 0
    finally:
        oCopy.close()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        logLine("ERROR: " + traceback.format_exc())
        print("undoWalkRecord stopped on an error; its log in logs says why.", flush=True)
        sys.exit(0)
