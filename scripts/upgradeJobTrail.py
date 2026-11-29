"""upgradeJobTrail.py -- brings a JobTrail database up to the current design, adding and never removing.

WHY (29 November 2026, Jamal: "See if there are learnings from DisabilityEmployment.db for design (and configuration)
of JobTrail.db ... a friendly job search database/app for Windows screen reader users who are blind or low vision").
Reading the DisabilityEmployment publications for what a blind job seeker has to keep track of gave these additions:

    jobs.disclosure     whether and when you told this employer about your disability. The ADA lets you ask for an
                        accommodation at any point (JAN, Dos and Don'ts of Disclosure), a Schedule A application must
                        include a letter (The ABCs of Schedule A for Applicants), and a self-identification form is a
                        third way; each employer can differ, so it belongs to the job.
    jobs.commute        how you would get there. JAN's Employees with Blindness lists transportation assistance,
                        ridesharing, flexible schedules and telework among the usual accommodations, and paratransit
                        is booked a day or more ahead, so it decides which interview times you can accept.
    pick list values    accommodations from the same JAN list (qualified reader, screen reading software, braille,
                        sighted guide, transportation assistance, flexible schedule, an accessible application form);
                        accommodation outcomes (granted, alternative offered, denied), since the interactive process
                        is a back and forth; step kinds concern and job_fair; contact roles benefits counselor,
                        reference and selective placement coordinator; document kinds schedule_a_letter and
                        accommodation_request; story tags for explaining how you work without sight.
    maps used_for       a story told for a job, so Shift+W on a job lists the stories you used there.
    full-text indexes   jobs_fts, actions_fts, stories_fts and contacts_fts, as DisabilityEmployment has pubs_fts,
                        so Full-Text Match in Filter Records finds a word in a posting, a story or a note.

THE RULES IT KEEPS. A pick list is alphabetical and its ordinals follow the alphabet (JobTrail.inix), so a set that
gains a value is renumbered. A field description lives in templates\\fieldDescriptions.inix, written by
describeFields, not here. A sample record is changed only when it is still the shipped sample (its employer or name
is the sample's), so your own records are never touched. Everything happens in one transaction: a failure leaves
the database as it was. A database already current is not written at all, so the build can run this every time.

YOUR OWN COPY TOO. With --working, the working copy in %LOCALAPPDATA%\\DbDo\\data\\JobTrail is upgraded as well, the
old copy kept beside it as JobTrail.db.before-upgrade.bak, and it gets each saved search the template
carries and it does not (one you have is never replaced); a copy with a -wal or -shm file beside it may be open in
DbDo, so it is left for the next build and the log says so.

Usage: scripts\\upgradeJobTrail                 the template, templates\\JobTrail\\JobTrail.db
       scripts\\upgradeJobTrail --working       the template and your working copy
       scripts\\upgradeJobTrail <path.db>       one database
       scripts\\upgradeJobTrail --dry-run       say what would change, change nothing
Log: logs\\DbDo-upgradeJobTrail-<yyyyMMdd-HHmmss>.log. Exit code 0, or 1 when the template or a database named could not be
upgraded; a working copy that could not be is reported and logged, and the exit code stays 0.
"""
import argparse, datetime, os, platform, shutil, sqlite3, sys

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sProject = os.path.dirname(sScriptDir)
sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
sLogPath = os.path.join(sProject, "logs", "DbDo-upgradeJobTrail-" + sStamp + ".log")
sTemplateDb = os.path.join(sProject, "templates", "JobTrail", "JobTrail.db")
sUnit = chr(31)
dTally = {}

# New jobs fields: (name, type, the field it follows).
lNewJobFields = [("commute", "TEXTLINE", "location"), ("disclosure", "TEXTLINE", "hiring_path")]

# Pick list values: (table, field, value, description). Alphabetical order is made when the set is renumbered.
lValues = [
    ("jobs", "commute", "not needed", "The job is remote, so there is no trip to make."),
    ("jobs", "commute", "paratransit", "Booked a day or more ahead, so interview times need room on either side."),
    ("jobs", "commute", "public transit", "Bus, train or light rail."),
    ("jobs", "commute", "ride from someone", "A family member, friend or coworker drives."),
    ("jobs", "commute", "rideshare", "A taxi or a ride-hailing app; worth adding to what the job costs you."),
    ("jobs", "commute", "walk", "Close enough to walk with a cane or a guide dog."),
    ("jobs", "disclosure", "after the offer", "Told once the offer was made; the employer may then ask medical questions it could not ask before."),
    ("jobs", "disclosure", "after starting", "Told once on the job, often when asking for an accommodation."),
    ("jobs", "disclosure", "at the interview", "Told in the interview itself, or it was plain to see there."),
    ("jobs", "disclosure", "in the application", "Said in a cover letter, a resume or an answer on the form."),
    ("jobs", "disclosure", "not disclosed", "Not told. Under the ADA you can still ask for an accommodation at any point."),
    ("jobs", "disclosure", "Schedule A letter", "A federal application with the letter that says you have a disability; it need not say more."),
    ("jobs", "disclosure", "self-identification form", "The voluntary form many employers and federal contractors give applicants, kept apart from the application."),
    ("jobs", "disclosure", "to arrange the interview", "Told only to ask for an accommodation for the interview or a test."),
    ("actions", "accommodation", "accessible application form", "Where the employer's online form or system is the barrier."),
    ("actions", "accommodation", "braille", "A document, label or test in braille."),
    ("actions", "accommodation", "flexible schedule", "Hours that fit transit or paratransit times."),
    ("actions", "accommodation", "qualified reader", "A person who reads aloud what a screen reader cannot."),
    ("actions", "accommodation", "screen reading software", "On the computer you would use at the interview, the test or the job."),
    ("actions", "accommodation", "sighted guide", "Someone to guide you through a building or an event."),
    ("actions", "accommodation", "transportation assistance", "Help getting to an interview or to work."),
    ("actions", "kind", "concern", "A question or barrier you may want to raise or report, such as a medical question before an offer. An EEOC charge usually has to be filed within 180 days, or 300 in many states."),
    ("actions", "kind", "job_fair", "A job fair, in person or online."),
    ("actions", "outcome", "accommodation denied", "Refused; note the reason given, in writing if you can."),
    ("actions", "outcome", "accommodation granted", "Given as asked."),
    ("actions", "outcome", "alternative offered", "Something else was offered; note whether it works for you."),
    ("contacts", "role", "benefits counselor", "Explains how pay from a job affects disability benefits, such as a WIPA counselor."),
    ("contacts", "role", "reference", "Someone who will speak for your work."),
    ("contacts", "role", "selective placement coordinator", "The person at a federal agency who handles Schedule A hiring."),
    ("docs", "kind", "accommodation_request", "A written request for an accommodation, kept with the reply."),
    ("docs", "kind", "schedule_a_letter", "The letter that says you have a disability, for Schedule A federal hiring."),
    ("stories", "tags", "explained how I do a task without sight", "For the question an interviewer may not ask aloud."),
    ("stories", "tags", "worked around an inaccessible tool", "Shows problem solving with technology."),
    ("maps", "kind", "used_for", "A story told for a job, so the job lists the stories you used there."),
]

# Full-text indexes: (table, key, columns), as DisabilityEmployment's pubs_fts.
lIndexes = [
    ("jobs", "job_id", ["employer", "title", "posting", "notes", "tags"]),
    ("actions", "action_id", ["summary", "detail", "details", "accommodation", "notes", "tags"]),
    ("stories", "story_id", ["name", "challenge", "action", "result", "takeaway", "notes", "tags"]),
    ("contacts", "contact_id", ["first_name", "last_name", "enterprise", "job", "role", "notes", "tags"]),
]

# Sample records the upgrade fills in, only while they are still the shipped samples.
lSampleJobs = [
    ("Example Widgets Company (sample employer)", "Accessibility Analyst", "public transit", "to arrange the interview"),
    ("Sample Health Network (illustration only)", "Records Coordinator", "paratransit", "Schedule A letter"),
    ("Illustration City Library (fictional)", "Digital Services Assistant", "walk", "not disclosed"),
    ("Demo Data Cooperative (made up)", "Data Quality Specialist", "not needed", "self-identification form"),
]
lSampleDocs = [("Sample Schedule A letter", "schedule_a_letter", "2026-09",
                "Illustrative record. A short letter from a doctor or a vocational rehabilitation counselor saying you have a disability; it need not say more.")]
lSampleActions = [("2026-09-05", "concern", "The skills test for Data Quality Specialist would not work with a screen reader",
                   "email", "note written the same day", "Demo Data Cooperative (made up)", "Data Quality Specialist",
                   "Illustrative record. The kind of barrier worth writing down the same day, in case you raise it later.")]
lSampleMaps = [
    ("docs", "Sample Schedule A letter" + sUnit + "2026-09", "sent_for", "jobs",
     "Sample Health Network (illustration only)" + sUnit + "Records Coordinator", "Illustrative link. Sent with the Schedule A application."),
    ("stories", "Sample story: the tool that did not fit", "used_for", "jobs",
     "Example Widgets Company (sample employer)" + sUnit + "Accessibility Analyst", "Illustrative link. Told at the first interview."),
]


def logLine(sText):
    """One line in the log, time-stamped."""
    try:
        os.makedirs(os.path.dirname(sLogPath), exist_ok=True)
        with open(sLogPath, "a", encoding="utf-8-sig") as fLog:
            fLog.write(datetime.datetime.now().isoformat(timespec="milliseconds") + "  " + sText + "\n")
    except OSError:
        pass
    return True


def sayLine(sText):
    """A line for the console and the log."""
    print(sText, flush=True)
    logLine("SAY: " + sText)
    return True


def quoted(sName):
    return '"' + sName.replace('"', '""') + '"'


def plural(iCount, sOne, sMany=""):
    return "%d %s" % (iCount, sOne if iCount == 1 else (sMany or sOne + "s"))


def columnsOf(oDb, sTable):
    """Every column, generated ones included, in order."""
    return [r[1] for r in oDb.execute("PRAGMA table_xinfo(%s)" % quoted(sTable))]


def editedTriggerSql(oDb, sTable, sKey):
    """The trigger that sets edited when any field a person edits changes, as checkTemplates makes it."""
    lsSkip = {sKey, "added", "edited", "look", "prime", "marked"}
    lsFields = [s for s in columnsOf(oDb, sTable) if s not in lsSkip]
    sOf = ", ".join(quoted(s) for s in lsFields)
    sWhen = " OR ".join("OLD.%s IS NOT NEW.%s" % (quoted(s), quoted(s)) for s in lsFields)
    return ('CREATE TRIGGER %s AFTER UPDATE OF %s ON %s FOR EACH ROW WHEN %s BEGIN UPDATE %s SET edited = CURRENT_TIMESTAMP WHERE %s = NEW.%s; END'
            % (quoted("trg_" + sTable + "_edited"), sOf, quoted(sTable), sWhen, quoted(sTable), quoted(sKey), quoted(sKey)))


def addJobFields(oDb, lsDone):
    """Remakes jobs with each new field after the one it follows, keeping every record, index and trigger."""
    lsHave = columnsOf(oDb, "jobs")
    lMissing = [t for t in lNewJobFields if t[0] not in lsHave]
    if not lMissing: return False
    sCreate = oDb.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'jobs'").fetchone()[0]
    for sName, sType, sAfter in lMissing:
        sMarker = "%s TEXTLINE, " % sAfter
        if sMarker not in sCreate: raise RuntimeError("jobs has no '%s' to put %s after" % (sAfter, sName))
        sCreate = sCreate.replace(sMarker, sMarker + "%s %s, " % (sName, sType), 1)
    lsOthers = [r[0] for r in oDb.execute("SELECT sql FROM sqlite_master WHERE tbl_name = 'jobs' AND type IN ('index', 'trigger') AND sql IS NOT NULL")]
    lsCopied = [s for s in columnsOf(oDb, "jobs") if s not in ("look", "prime")]
    sCopied = ", ".join(quoted(s) for s in lsCopied)
    iBefore = oDb.execute("SELECT count(*) FROM jobs").fetchone()[0]
    iMaps = oDb.execute("SELECT count(*) FROM maps").fetchone()[0]
    oDb.execute("CREATE TEMP TABLE jobs_keep AS SELECT %s FROM jobs" % sCopied)
    oDb.execute("DROP TABLE jobs")
    oDb.execute(sCreate)
    oDb.execute("INSERT INTO jobs (%s) SELECT %s FROM temp.jobs_keep" % (sCopied, sCopied))
    oDb.execute("DROP TABLE temp.jobs_keep")
    for sSql in lsOthers:
        if "trg_jobs_edited" in sSql: continue
        if "_fts_" in sSql: continue
        oDb.execute(sSql)
    oDb.execute(editedTriggerSql(oDb, "jobs", "job_id"))
    iAfter = oDb.execute("SELECT count(*) FROM jobs").fetchone()[0]
    iMapsAfter = oDb.execute("SELECT count(*) FROM maps").fetchone()[0]
    if iAfter != iBefore or iMapsAfter != iMaps:
        raise RuntimeError("jobs had %d records and maps %d; now %d and %d" % (iBefore, iMaps, iAfter, iMapsAfter))
    dTally["new field"] = dTally.get("new field", 0) + len(lMissing)
    lsDone.append("jobs gained %s; its %s, indexes and triggers kept" % (", ".join(t[0] for t in lMissing), plural(iAfter, "record")))
    return True


def addValues(oDb, lsDone):
    """Adds each missing pick-list value, then renumbers each set that grew, in alphabetical order."""
    dGrown = {}
    for sTbl, sFld, sVal, sDescrip in lValues:
        if oDb.execute("SELECT 1 FROM defs WHERE tbl = ? AND fld = ? AND val = ?", (sTbl, sFld, sVal)).fetchone(): continue
        oDb.execute("INSERT INTO defs (tbl, fld, val, ordinal, descrip, src, notes, tags) VALUES (?, ?, ?, 0, ?, '', '', '')", (sTbl, sFld, sVal, sDescrip))
        dGrown.setdefault((sTbl, sFld), []).append(sVal)
        dTally["pick-list value"] = dTally.get("pick-list value", 0) + 1
    for (sTbl, sFld), lsAdded in sorted(dGrown.items()):
        lRows = oDb.execute("SELECT def_id, val FROM defs WHERE tbl = ? AND fld = ? AND val IS NOT NULL", (sTbl, sFld)).fetchall()
        for iOrdinal, (iId, sVal) in enumerate(sorted(lRows, key=lambda t: t[1].lower()), 1):
            oDb.execute("UPDATE defs SET ordinal = ? WHERE def_id = ?", (iOrdinal, iId))
        lsDone.append("%s.%s gained %s: %s; %s now" % (sTbl, sFld, plural(len(lsAdded), "value"), ", ".join(lsAdded), plural(len(lRows), "value")))
    return bool(dGrown)


def addSamples(oDb, lsDone):
    """Fills the new fields of the shipped sample jobs, and adds the sample letter and links, once."""
    bChanged = False
    for sEmployer, sTitle, sCommute, sDisclosure in lSampleJobs:
        oCursor = oDb.execute("UPDATE jobs SET commute = ?, disclosure = ? WHERE employer = ? AND title = ? AND commute IS NULL AND disclosure IS NULL",
                              (sCommute, sDisclosure, sEmployer, sTitle))
        if oCursor.rowcount: dTally["sample change"] = dTally.get("sample change", 0) + 1; bChanged = True; lsDone.append("sample job %s: commute %s, disclosure %s" % (sTitle, sCommute, sDisclosure))
    bSamples = oDb.execute("SELECT count(*) FROM jobs WHERE employer LIKE '%(sample employer)'").fetchone()[0] > 0
    if not bSamples: return bChanged
    for sName, sKind, sVersion, sNotes in lSampleDocs:
        if oDb.execute("SELECT 1 FROM docs WHERE name = ?", (sName,)).fetchone(): continue
        oDb.execute("INSERT INTO docs (name, kind, version, notes, tags) VALUES (?, ?, ?, ?, 'sample')", (sName, sKind, sVersion, sNotes))
        dTally["sample change"] = dTally.get("sample change", 0) + 1; bChanged = True; lsDone.append("sample document " + sName)
    for sDate, sKind, sSummary, sMethod, sEvidence, sEmployer, sTitle, sNotes in lSampleActions:
        if oDb.execute("SELECT 1 FROM actions WHERE action_date = ? AND kind = ? AND summary = ?", (sDate, sKind, sSummary)).fetchone(): continue
        oJob = oDb.execute("SELECT job_id FROM jobs WHERE employer = ? AND title = ?", (sEmployer, sTitle)).fetchone()
        if not oJob: continue
        oDb.execute("INSERT INTO actions (action_date, kind, summary, method, evidence, done, counts, job_id, notes, tags) VALUES (?, ?, ?, ?, ?, 0, 0, ?, ?, 'sample')",
                    (sDate, sKind, sSummary, sMethod, sEvidence, oJob[0], sNotes))
        dTally["sample change"] = dTally.get("sample change", 0) + 1; bChanged = True; lsDone.append("sample step " + sSummary)
    for sTbl1, sPrime1, sKind, sTbl2, sPrime2, sNotes in lSampleMaps:
        if oDb.execute("SELECT 1 FROM maps WHERE tbl1 = ? AND prime1 = ? AND kind = ? AND tbl2 = ? AND prime2 = ?", (sTbl1, sPrime1, sKind, sTbl2, sPrime2)).fetchone(): continue
        if not oDb.execute("SELECT 1 FROM %s WHERE prime = ?" % quoted(sTbl1), (sPrime1,)).fetchone(): continue
        if not oDb.execute("SELECT 1 FROM %s WHERE prime = ?" % quoted(sTbl2), (sPrime2,)).fetchone(): continue
        oDb.execute("INSERT INTO maps (tbl1, prime1, kind, tbl2, prime2, notes, tags) VALUES (?, ?, ?, ?, ?, ?, 'sample')", (sTbl1, sPrime1, sKind, sTbl2, sPrime2, sNotes))
        dTally["sample change"] = dTally.get("sample change", 0) + 1; bChanged = True; lsDone.append("sample link: %s %s %s" % (sTbl1, sKind, sTbl2))
    return bChanged


def addCarriedFiles(oDb, sDb, lsDone):
    """A copy other than the template gets each saved search, script or report the template carries and it does not, by
    name; a file it already carries is never replaced, since you may have changed it. settings.inix is left out: a
    working copy's settings are its own."""
    if os.path.abspath(sDb) == os.path.abspath(sTemplateDb) or not os.path.isfile(sTemplateDb): return False
    if not oDb.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'files'").fetchone(): return False
    oTemplate = sqlite3.connect("file:" + sTemplateDb.replace("\\", "/") + "?mode=ro", uri=True)
    try:
        lRows = oTemplate.execute("SELECT name, kind, content FROM files WHERE lower(name) <> 'settings.inix'").fetchall()
    finally:
        oTemplate.close()
    bChanged = False
    for sName, sKind, sContent in lRows:
        if oDb.execute("SELECT 1 FROM files WHERE lower(name) = lower(?)", (sName,)).fetchone(): continue
        oDb.execute("INSERT INTO files (name, kind, content) VALUES (?, ?, ?)", (sName, sKind, sContent))
        dTally["carried file"] = dTally.get("carried file", 0) + 1; bChanged = True; lsDone.append("carried file " + sName)
    return bChanged


def indexColumns(oDb, sFts):
    """The columns of an existing index, or None when there is none."""
    if not oDb.execute("SELECT 1 FROM sqlite_master WHERE name = ?", (sFts,)).fetchone(): return None
    return [r[1] for r in oDb.execute("PRAGMA table_info(%s)" % quoted(sFts))]


def addIndexes(oDb, lsDone):
    """Makes each full-text index that is missing or covers other columns; a sound current one is left alone."""
    sys.path.insert(0, sScriptDir)
    import homerFts
    if not homerFts.available(oDb):
        lsDone.append("no full-text indexes: this Python's SQLite has no FTS5")
        return False
    bChanged = False
    for sTable, sKey, lsColumns in lIndexes:
        sFts = sTable + "_fts"
        lsHave = indexColumns(oDb, sFts)
        bTriggers = oDb.execute("SELECT count(*) FROM sqlite_master WHERE type = 'trigger' AND name LIKE ?", ("trg_" + sFts + "_%",)).fetchone()[0] == 3
        if lsHave == lsColumns and bTriggers and not homerFts.integrityProblem(oDb, sFts): continue
        homerFts.createIndex(oDb, sTable, sKey, lsColumns, sPrefix="")
        sProblem = homerFts.integrityProblem(oDb, sFts)
        if sProblem: raise RuntimeError("%s is not sound: %s" % (sFts, sProblem))
        lsDone.append("%s on %s, %s" % (sFts, ", ".join(lsColumns), plural(oDb.execute("SELECT count(*) FROM %s" % quoted(sTable)).fetchone()[0], "record")))
        dTally["full-text index"] = dTally.get("full-text index", 0) + 1
        bChanged = True
    return bChanged


def tallyText():
    """What changed, counted: 2 new fields, 34 pick-list values."""
    dMany = {"full-text index": "full-text indexes"}
    return ", ".join(plural(i, s, dMany.get(s, "")) for s, i in sorted(dTally.items()))


def upgrade(sDb, bDry, bPack):
    """Upgrades one database; answers 0, or 1 when it could not."""
    logLine("DATABASE %s (%s bytes)" % (sDb, "{:,}".format(os.path.getsize(sDb))))
    sName = os.path.basename(sDb)
    for sSide in ("-wal", "-shm"):
        if os.path.exists(sDb + sSide):
            sayLine("%s may be open in DbDo (%s is beside it), so it is left for the next build." % (sDb, sName + sSide))
            return 0
    oDb = sqlite3.connect(sDb, isolation_level=None)
    lsDone = []
    dTally.clear()
    try:
        oDb.execute("BEGIN IMMEDIATE")
        bChanged = addJobFields(oDb, lsDone)
        bChanged = addValues(oDb, lsDone) or bChanged
        bChanged = addSamples(oDb, lsDone) or bChanged
        bChanged = addIndexes(oDb, lsDone) or bChanged
        bChanged = addCarriedFiles(oDb, sDb, lsDone) or bChanged
        for sDone in lsDone: logLine(("WOULD " if bDry else "DONE ") + sDone)
        if bDry or not bChanged:
            oDb.execute("ROLLBACK")
            sayLine("%s: %s." % (sDb, "already current" if not bChanged else "would change " + tallyText() + "; the log lists each"))
            return 0
        sProblem = oDb.execute("PRAGMA integrity_check").fetchone()[0]
        if sProblem != "ok": raise RuntimeError("integrity check: " + sProblem)
        oDb.execute("COMMIT")
        oDb.execute("VACUUM")
    except Exception as oError:
        try: oDb.execute("ROLLBACK")
        except sqlite3.Error: pass
        logLine("ERROR %s: %s: %s" % (sDb, type(oError).__name__, oError))
        sayLine("%s could not be upgraded, and is as it was: %s" % (sDb, oError))
        return 1
    finally:
        oDb.close()
    if bPack:
        try:
            import kbCore
            kbCore.packFiles(sDb, logLine)
        except Exception as oError:
            logLine("PACK not done here (%s); the build's describeFields packs the template's files" % oError)
    sayLine("%s upgraded: %s; the log lists each." % (sDb, tallyText()))
    return 0


def main():
    oParser = argparse.ArgumentParser(description="Brings a JobTrail database up to the current design.")
    oParser.add_argument("lsDbs", nargs="*", help="databases to upgrade; the template when none")
    oParser.add_argument("--working", action="store_true", help="also the working copy in %%LOCALAPPDATA%%\\DbDo\\data\\JobTrail")
    oParser.add_argument("--dry-run", dest="bDry", action="store_true", help="say what would change, change nothing")
    oArgs = oParser.parse_args()
    logLine("ENV script %s; Python %s; SQLite %s; %s; cwd %s" % (os.path.abspath(__file__), sys.version.split()[0], sqlite3.sqlite_version, platform.platform(), os.getcwd()))
    logLine("ENV command line: " + " ".join(sys.argv))
    logLine("SETTINGS dry run %s; working copy %s; databases %s" % (oArgs.bDry, oArgs.working, oArgs.lsDbs or [sTemplateDb]))
    lTargets = [(os.path.abspath(s), False, True) for s in oArgs.lsDbs] or [(sTemplateDb, True, True)]
    if oArgs.working:
        sWorking = os.path.join(os.environ.get("LOCALAPPDATA", ""), "DbDo", "data", "JobTrail", "JobTrail.db")
        if os.environ.get("LOCALAPPDATA") and os.path.isfile(sWorking): lTargets.append((sWorking, False, False))
        else: logLine("No working copy at %s; nothing to do there" % sWorking)
    iExit = 0
    for sDb, bPack, bCounts in lTargets:
        if not os.path.isfile(sDb):
            sayLine("No database at %s." % sDb); iExit = 1; continue
        if not bPack and not oArgs.bDry:
            sBak = sDb + ".before-upgrade.bak"
            if not os.path.exists(sBak):
                shutil.copy2(sDb, sBak); logLine("KEPT %s" % sBak)
        # YOUR COPY NEVER STOPS THE BUILD: a template that cannot be upgraded is a fault in DbDo, and stops it; your own
        # working copy, which may hold anything you made, is reported and logged, and the build goes on.
        iResult = upgrade(sDb, oArgs.bDry, bPack)
        if bCounts: iExit = max(iExit, iResult)
    logLine("EXIT %d" % iExit)
    return iExit


if __name__ == "__main__":
    sys.exit(main())
