r"""makeLifeSkills.py -- builds templates\LifeSkills\LifeSkills.db: free, secular practice in planning, learning,
communicating, deciding, money, stress and follow-through. Short practice paths lead to public sources, each with an
original summary and an exercise that needs nothing bought.

WHY (3 December 2026, Jamal: "extend and offer this in DbDoLibrary"). ChatGPT made the first LifeSkills.db for him that
day: 33 sources and 8 paths, chosen to take the usable part of the success literature -- Carnegie, Hill, Nightingale,
Covey, Bennett -- and set it beside talks, open courses and research reviews, each labelled with the kind of evidence it
is. This script builds it the DbDo way, from the curated lists in data\LifeSkills, and extends it with nine sources and
two paths, each address read on 3 December 2026: the books that named the shelf (Smiles's Self-Help, Franklin's
Autobiography, Marcus Aurelius's Meditations), money (the Consumer Financial Protection Bureau's Your Money, Your Goals),
stress (the National Institute of Mental Health's fact sheet and Kelly McGonigal's talk), and Duckworth's, Dweck's and
the Labor Department's O*NET Interest Profiler for habits, learning and careers. Talks whose research is disputed say so.

EXTENDED 12 December 2026 (Jamal: "see if there are valid updates to LifeSkills.db", with a shelf of success, career and
self-help books from his Bookshare library). Those books are licensed to him alone, so none is linked or quoted; the
public-domain ones (Hill's Law of Success, Collier's Secret of the Ages, Shinn's two books) have no stable free host or
are not secular. What the shelf did show is four topics LifeSkills lacked -- job interviews, career change, the inner
critic and self-determination -- so four paths and six free sources cover them: the Labor Department's CareerOneStop
(interviews, career changers, social media), the NHS's reframing technique, the University of Kansas Self-Determination
Inventory, and Scott Barry Kaufman's test of Maslow's self-actualization.

THE SOURCES, data\LifeSkills:
    resources.tsv     one source a line: id, title, creator, publisher, topic, format, lens (the kind of evidence),
                      url, summary and the exercise
    paths.tsv         one practice path a line: id, title, topic, outcome and its steps, separated by " ~ "
    relations.tsv     which path includes which source, and which sources compare or are another format of one work
    SourceChecks.json what each address showed when it was checked, a playable stream where one was found, and its length

THE TABLES. paths and resources, as DbDo keeps any table: the ids in the lists link them while building and are not kept,
since a key made for machines means nothing to a listener; a path is known by its title, a source by its title, publisher
and format. maps links each path to its sources and each source to the ones it compares with.

    scripts\makeLifeSkills [--due]

The log goes to logs\DbDo-makeLifeSkills-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import csv, io, json, os, sys, traceback

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore

sSources = os.path.join(kbCore.sProject, "data", "LifeSkills")
lsSourceFiles = ["resources.tsv", "paths.tsv", "relations.tsv", "SourceChecks.json"]

dSpecs = {
    "paths": (["title", "topic", "outcome", "steps"], ["title", "topic"], ["title"]),
    "resources": (["title", "creator", "publisher", "topic", "format", "lens", "summary", "exercise", "access", "checked",
                   "stream_url", "transcript_url", "seconds"], ["title", "topic", "format"], ["title", "publisher", "format"]),
}
dIds = {"paths": "path_id", "resources": "resource_id"}
dTypes = {"access": "TEXTMEMO", "checked": "TEXTDATE", "creator": "TEXTLINE", "exercise": "TEXTMEMO", "format": "TEXTLINE",
          "lens": "TEXTLINE", "outcome": "TEXTMEMO", "publisher": "TEXTLINE", "seconds": "INTEGER", "steps": "TEXTMEMO",
          "stream_url": "TEXTLINE", "summary": "TEXTMEMO", "title": "TEXTLINE", "topic": "TEXTLINE", "transcript_url": "TEXTLINE"}
dKinds = {
    "alternate_format": "The same work in another format, such as a volunteer audio reading.",
    "compares_with": "A second source to set beside this one: another view, or the evidence behind it.",
    "includes": "The path uses this source; the link's notes say for which step.",
}
dLenses = {
    "Government guidance": "Public guidance from a government agency.",
    "Historical advice": "A classic of its era: useful practice, with examples and assumptions of its time.",
    "Personal example": "One person's experience, told as a story; try it and see whether it fits you.",
    "Practical philosophy": "An argument about how to think or choose, rather than a finding.",
    "Practitioner advice": "Advice from someone who teaches or coaches it; its value is in trying it.",
    "Research interpretation": "A researcher's reading of studies for a general audience; later work may differ.",
    "Research synthesis": "A review that combines many studies, with their limits.",
    "Research-informed practice": "A technique built on research, put in practical form.",
    "Secular philosophy": "Ethical reflection that needs no religious belief.",
    "University instruction": "A free lesson or course from a university or open textbook.",
}
dDescriptions = {
    ("*", ""): "Free, secular practice in planning, learning, communicating, deciding, money, stress and follow-through. Start in paths: each is a few steps, linked to free public sources, each with a summary and an exercise that needs nothing bought.",
    ("paths", ""): "Short practice sequences. Shift+W says a path and its sources; Enter goes to them.",
    ("resources", ""): "Free public sources: books, talks, courses, fact sheets, tools and research reviews, each with an original summary, an exercise, and the kind of evidence it is.",
    ("paths", "title"): "The path's name.",
    ("paths", "topic"): "The area it practices. Control+F2 lists them.",
    ("paths", "outcome"): "What the path helps you do.",
    ("paths", "steps"): "The steps, numbered, one to a line.",
    ("resources", "title"): "The source's title.",
    ("resources", "creator"): "Its author, speaker or credited organization.",
    ("resources", "publisher"): "Who publishes this version. Control+F2 lists them.",
    ("resources", "topic"): "The area it helps with. Control+F2 lists them.",
    ("resources", "format"): "Book, talk, course, fact sheet, tool and the like. Control+F2 lists them.",
    ("resources", "lens"): "The kind of evidence it is, such as practitioner advice or a research synthesis. Control+F2 lists them.",
    ("resources", "summary"): "What it offers, in a few sentences written for this database.",
    ("resources", "exercise"): "One thing to try, needing nothing bought.",
    ("resources", "access"): "What was found when its address was checked, and any limit.",
    ("resources", "checked"): "When its address was last checked.",
    ("resources", "stream_url"): "A playable public stream, when one was found. Play Media (Control+P) plays it.",
    ("resources", "transcript_url"): "The publisher's transcript, when there is one.",
    ("resources", "seconds"): "The length of the talk or recording, in seconds.",
}

dCompanions = {
    "LifeSkills.inix": """; LifeSkills.inix -- how this database opens, and how each table is heard.
;
; LIFESKILLS. Free, secular practice in planning, learning, communicating, deciding, money, stress and follow-through.
; The window opens on paths: a few steps each, such as Plan one month or Set a money goal. Shift+W says a path whole and
; ends with its sources; Enter goes to them, and Backspace comes back. The question mark says a record's notes, and
; Control+Shift+H shows them as a web page.
;
; resources holds the sources, each with a summary, an exercise needing nothing bought, and its lens: the kind of
; evidence it is, from historical advice to a research synthesis (Control+F2 on lens lists them). Control+Shift+U opens
; a source; Play Media (Control+P) plays one with a stream. Filter Records (Control+F) offers Full-text match on both tables.
;
; scripts\\makeLifeSkills in DbDo's development folder builds this database and writes this file.

[Database]
; A REFERENCE DATABASE: rebuilt from its lists, so the copy DbDo opens follows each newer build.
FollowTemplate = yes

InitialTable = paths

[Table:paths]

SelectFields = title, topic

[Table:resources]

SelectFields = title, topic, format
OrderFields = topic, title
""",
    "report.inix": """; Report definitions for the LifeSkills template. Run them with Run Report (Alt+Shift+R).

FileTask = report

; Every practice path, with its steps.
[practice_paths]
@table = paths
@sort = title
header = \"\"\"
# LifeSkills Practice Paths
\"\"\"
detail = \"\"\"
## $title

$outcome

$steps
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "path" : "paths" }}.**
\"\"\"

; The sources you have marked, with what to try.
[marked_sources]
@table = resources
@filter = marked = 1
@sort = topic, title
header = \"\"\"
# My Marked Sources
\"\"\"
detail = \"\"\"
## $title

- By: $creator, $publisher
- Try: $exercise
- [Open it]($url)
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "source" : "sources" }}.**
\"\"\"
""",
    "Compare-Planning.sql": """-- Compare-Planning.sql -- the sources on goals and priorities, side by side by the kind of evidence each is.

SELECT title, lens, exercise
FROM resources
WHERE topic = 'Goals and priorities'
ORDER BY lens, title;
""",
    "Find-Listening.sql": """-- Find-Listening.sql -- sources that mention listening, best match first, with the passage.
-- Change the word after MATCH to search for another.

SELECT r.title, r.topic, snippet(resources_fts, -1, '', '', ' ... ', 18) AS passage
FROM resources_fts JOIN resources r ON r.resource_id = resources_fts.rowid
WHERE resources_fts MATCH 'listen*'
ORDER BY rank, r.title;
""",
    "Government-Guidance.sql": """-- Government-Guidance.sql -- the free guidance from government agencies.

SELECT title, publisher, topic
FROM resources
WHERE lens = 'Government guidance'
ORDER BY topic, title;
""",
    "With-Playback.sql": """-- With-Playback.sql -- the sources Play Media (Control+P) plays.

SELECT title, format, stream_url
FROM resources
WHERE coalesce(stream_url, '') <> ''
ORDER BY title;
""",
    "Research-and-Practice.dbdo": """; Research-and-Practice.dbdo -- the research reviews and the techniques built on them, by topic.

table = resources
where = lens IN ('Research synthesis', 'Research-informed practice')
order = topic, title
""",
}


def readRows(sName):
    with io.open(os.path.join(sSources, sName), encoding="utf-8-sig", newline="") as oFile:
        return list(csv.DictReader(oFile, delimiter="|"))


def build(oKb):
    dChecks = json.loads(io.open(os.path.join(sSources, "SourceChecks.json"), encoding="utf-8-sig").read())
    lResources, lPaths, lRelations = readRows("resources.tsv"), readRows("paths.tsv"), readRows("relations.tsv")
    oKb.log("SOURCES %d resources, %d paths, %d relations, %d checks" % (len(lResources), len(lPaths), len(lRelations), len(dChecks)))
    oDb = oKb.newDatabase()
    dAllTypes = dict(dTypes)
    for sTable, (lsFields, lsLook, lsPrime) in dSpecs.items(): oKb.table(oDb, sTable, dIds[sTable], lsFields, lsLook, lsPrime, dAllTypes)
    oDb.execute('CREATE INDEX "idx_resources_topic" ON resources (topic, title)')
    dPrimes = {}
    for dRow in lResources:
        dCheck = dChecks.get(dRow["id"]) or {}
        if not dCheck.get("usable"):
            oKb.log("SKIPPED %s: its check does not say it is usable" % dRow["id"])
            continue
        dValues = {"title": dRow["title"], "creator": dRow["creator"], "publisher": dRow["publisher"], "topic": dRow["topic"],
                   "format": dRow["format"], "lens": dRow["lens"], "summary": dRow["summary"], "exercise": dRow["try_it"],
                   "access": dCheck.get("access"), "checked": dCheck.get("date"), "stream_url": dCheck.get("stream_url"),
                   "transcript_url": dCheck.get("transcript_url"), "seconds": dCheck.get("seconds"), "url": dRow["url"],
                   "tags": "\n".join((dRow["topic"], dRow["lens"], dRow["publisher"])),
                   "notes": "## What it offers\n\n%s\n\n## Try it\n\n%s\n\n## Kind of evidence\n\n%s: %s\n\n## Access\n\n%s" % (
                       dRow["summary"], dRow["try_it"], dRow["lens"], dLenses.get(dRow["lens"], ""), dCheck.get("access", ""))}
        dValues = {k: v for k, v in dValues.items() if v not in (None, "")}
        dPrimes["resources", dRow["id"]] = oDb.execute('INSERT INTO resources (%s) VALUES (%s) RETURNING prime' % (
            ", ".join('"%s"' % k for k in dValues), ", ".join("?" for k in dValues)), list(dValues.values())).fetchone()[0]
    for dRow in lPaths:
        lsSteps = [s.strip() for s in dRow["steps"].split(" ~ ") if s.strip()]
        sSteps = "\n".join("%d. %s" % (i, s) for i, s in enumerate(lsSteps, 1))
        dValues = {"title": dRow["title"], "topic": dRow["topic"], "outcome": dRow["outcome"], "steps": sSteps, "tags": dRow["topic"],
                   "notes": "## Outcome\n\n%s\n\n## Steps\n\n%s\n\nShift+W names the sources this path uses; Enter goes to them." % (dRow["outcome"], sSteps)}
        dPrimes["paths", dRow["code"]] = oDb.execute('INSERT INTO paths (%s) VALUES (%s) RETURNING prime' % (
            ", ".join('"%s"' % k for k in dValues), ", ".join("?" for k in dValues)), list(dValues.values())).fetchone()[0]
    lsMissing = []
    for dRow in lRelations:
        tOne, tTwo = (dRow["table"], dRow["code"]), ("resources", dRow["resource"])
        if tOne not in dPrimes or tTwo not in dPrimes:
            lsMissing.append("%s %s -> %s" % (dRow["table"], dRow["code"], dRow["resource"]))
            continue
        oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES (?, ?, ?, ?, ?, ?)",
                    (tOne[0], dPrimes[tOne], dRow["kind"], "resources", dPrimes[tTwo], dRow["note"] or None))
    if lsMissing: raise ValueError("a relation names a path or source that is not in the lists: " + "; ".join(lsMissing))
    oKb.describe(oDb, dDescriptions)
    for sTable, lsFields in (("paths", ["topic"]), ("resources", ["format", "lens", "publisher", "topic"])):
        for sField in lsFields:
            lsValues = sorted({r[0] for r in oDb.execute('SELECT "%s" FROM "%s" WHERE coalesce("%s", \'\') <> \'\'' % (sField, sTable, sField))}, key=str.lower)
            for iOrdinal, sValue in enumerate(lsValues, 1):
                oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeLifeSkills', ?, ?, ?, ?, ?)",
                            (sTable, sField, sValue, iOrdinal, dLenses.get(sValue) if sField == "lens" else None))
    for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeLifeSkills', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
    oKb.facts(oDb, {
        "license": "CC BY-SA 4.0",
        "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
        "notice": "LifeSkills, by Jamal Mazrui: its paths, summaries and exercises are original, shared under CC BY-SA 4.0. Each source belongs to its publisher; the database holds only its title, credits and link.",
        "source": "Jamal Mazrui's LifeSkills catalogue",
        "sourceUrl": "https://github.com/JamalMazrui/DbDo",
    })
    oKb.index(oDb, "resources", "resource_id", ["title", "creator", "topic", "summary", "exercise", "tags"], "bm25(10.0, 5.0, 4.0, 2.0, 2.0, 1.0)",
              ["listen*", "money", "stress"], ["title"])
    oKb.index(oDb, "paths", "path_id", ["title", "topic", "outcome", "steps"], "bm25(10.0, 4.0, 2.0, 1.0)", ["goal", "obstacle"], ["title"])
    oDb.commit()
    for sName, sText in sorted(dCompanions.items()):
        sPath = os.path.join(oKb.sTemplate, sName)
        if sName.endswith(".sql") and not oDb.execute("\n".join(s for s in sText.splitlines() if not s.startswith("--"))).fetchall():
            raise ValueError("the saved search %s finds nothing in the new database" % sName)
        io.open(sPath, "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    iResources = oDb.execute("SELECT count(*) FROM resources").fetchone()[0]
    iPaths = oDb.execute("SELECT count(*) FROM paths").fetchone()[0]
    return oKb.finish(oDb, "%s and %s" % (kbCore.plural(iPaths, "practice path"), kbCore.plural(iResources, "free source")))


def main(lsArgs):
    oKb = kbCore.Builder("LifeSkills", "LifeSkills", __file__)
    oKb.lsSources = [os.path.join(sSources, s) for s in lsSourceFiles]
    if "--due" in [s.lower() for s in lsArgs] and not oKb.isDue():
        print("LifeSkills.db is current.")
        return 0
    oKb.startLog()
    try:
        return build(oKb)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("LifeSkills.db was not built: %s" % oError)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
