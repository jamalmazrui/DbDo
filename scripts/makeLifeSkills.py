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

READINGS, THE FULL TEXT OF OPEN WORKS (14 December 2026, Jamal: "analyze all the text files I uploaded from the directory
C:\docs\psych_doc ... figure out which have qualifying content by topic and intellectual property considerations for
inclusion in LifeSkills.db ... then adjust the DbDo build_release process so that it finds the best markdown for each
source"). His psych_doc folder holds about 1,536 works on positive psychology and related topics, most of them a PDF, some
a Word document or web page, each with a .txt made from it. Each was judged twice: is it about wellbeing, strengths,
stress, coping, habits and the like, and may its full text be shared? Most cannot be: about 790 are worksheets of
PositivePsychology.com, Therapist Aid and Get Self Help, licensed for use with clients and not for sharing; the rest are
mostly journal articles under their publishers' copyright, a university's course and meeting papers, or tools sold by
their makers. LifeSkills is shared under CC BY-SA 4.0 and its database is committed to GitHub, so only works that are open
-- public domain, or licensed CC BY or the like -- are taken in, which also makes each one qualify for Open Knowledge.
Twelve qualify. data\LifeSkills\readings.tsv names each by its file in that folder, with its credits, license, link and
an original summary; notes\LifeSkills\PsychDocsReview.md, on this disk only, gives the verdict on every work.

CLASSICS FROM PROJECT GUTENBERG (19 December 2026, Jamal: "Review all the classics mentioned [in Tom Butler-Bowdon's
50 Self-Help Classics], and if copyright allows, include each in LifeSkills.db", their source text, in the best Markdown).
Of the book's 50 classics and its 50 more, sixteen may be shared everywhere: published before 1931, so public domain in
the United States, by authors and translators dead more than seventy years, so public domain in most other countries
too. Each is read from Project Gutenberg, whose name and license are taken out with its header and footer, as its
license asks of anyone who shares a text without them. A readings.tsv row names its eBook in gutenberg= and, where the
book chose one essay of a collection (Emerson's Self-Reliance), that essay's heading in section=. Left out, and why:
  - Scripture and devotional works, since LifeSkills is secular: the Bible, the Bhagavad-Gita, the Dhammapada, the I
    Ching, Al-Ghazali's Alchemy of Happiness, and Shinn's The Game of Life (left out on 12 December for the same reason).
  - Bertrand Russell's The Conquest of Happiness (1930): public domain in the United States since 1 January 2026, but
    Russell died in 1970, so it stays under copyright until 2041 where copyright lasts seventy years after death, and
    DbDo's library is downloaded everywhere.
  - Alfred Adler's What Life Could Mean to You (1931): public domain in the United States only from 1 January 2027.
  - Ficino's Book of Life: the work is old, but its English translations are recent and under copyright.
  - The other 79, from Carnegie (1936) to Kondo (2014): under copyright. Many already have a free talk, course or
    research source in resources.
The texts are fetched once into the kit's cache through homerFetch and kept, so a rebuild asks Gutenberg nothing.

SIX MORE (19 December 2026, Jamal: "Review all books mentioned in these uploads", Butler-Bowdon's 50 Classics guides
to economics, philosophy, politics, prosperity, psychology, spirituality and success, The Book of Great Books, and
four single titles). Added: Epictetus (Long's selection with the Encheiridion), Aristotle's Nicomachean Ethics
(Chase), Bacon's Essays, Dewey's How We Think, Barnum's Art of Money Getting, and the Habit chapter of William
James's Psychology: Briefer Course, the shorter book holding the chapter the guide praises as one clean section.
Left out, and why:
  - Not on Project Gutenberg, the builder's one source: Seneca's letters, Gracian's Art of Worldly Wisdom, Adler's
    Understanding Human Nature.
  - Its translator died in 1958: Giles's Art of War, under copyright until 2029 where copyright lasts 70 years.
  - Gutenberg's De Officiis interleaves the Latin with the English, so its text would be half Latin.
  - Already here: The Way to Wealth is in the appendix of the Franklin Autobiography edition above.
  - Scripture, devotional and metaphysical works, as before: the spiritual guide's list, and New Thought prosperity
    books such as Wattles's Science of Getting Rich, Allen's Path of Prosperity and Collier's Secret of the Ages.
  - Clason's Richest Man in Babylon (1926): Clason died in 1957, so it stays under copyright until 2028 abroad.
  - Outside LifeSkills' topics: the economics and politics classics, the clinical and laboratory psychology
    (Freud, Pavlov, Piaget and the like), and The Book of Great Books, which is literature.
  - Business memoirs (Carnegie, Bok, Ford): public domain, but stories of one career rather than practice.
  - The rest: under copyright.

The builder finds the folder (named on the command line, in the LifeSkillsDocs environment variable, or C:\docs\psych_doc),
gives every copy of each reading -- its PDF, Word document, web page or EPUB, never the .txt -- to the kit's bestMarkdown,
and keeps the best, its reasons in the log; converted copies are cached outside the project, so a rebuild converts only
what changed. Where the folder is not on this computer, the readings of the database being replaced are carried over
unchanged, so a build elsewhere loses nothing.

THE SOURCES, data\LifeSkills:
    resources.tsv     one source a line: id, title, creator, publisher, topic, format, lens (the kind of evidence),
                      url, summary and the exercise
    paths.tsv         one practice path a line: id, title, topic, outcome and its steps, separated by " ~ "
    readings.tsv      one open work a line: its file in the psych_doc folder or its Project Gutenberg eBook number,
                      the essay to keep when only one is wanted, title, creator, publisher, year, topic, lens, license,
                      license address, link and an original summary
    relations.tsv     which path includes which source, and which sources compare or are another format of one work
    SourceChecks.json what each address showed when it was checked, a playable stream where one was found, and its length

THE TABLES. paths and resources, as DbDo keeps any table: the ids in the lists link them while building and are not kept,
since a key made for machines means nothing to a listener; a path is known by its title, a source by its title, publisher
and format. maps links each path to its sources and each source to the ones it compares with.

    scripts\makeLifeSkills [folder of the readings] [--due]

The log goes to logs\DbDo-makeLifeSkills-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import csv, io, json, os, sys, traceback

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore

sSources = os.path.join(kbCore.sProject, "data", "LifeSkills")
lsSourceFiles = ["resources.tsv", "paths.tsv", "relations.tsv", "readings.tsv", "SourceChecks.json"]
sDocsDefault = r"C:\docs\psych_doc"
lsReadingTypes = ["md", "docx", "doc", "epub", "odt", "rtf", "htm", "html", "pdf"]

dSpecs = {
    "paths": (["title", "topic", "outcome", "steps"], ["title", "topic"], ["title"]),
    "resources": (["title", "creator", "publisher", "topic", "format", "lens", "summary", "exercise", "access", "checked",
                   "stream_url", "transcript_url", "seconds"], ["title", "topic", "format"], ["title", "publisher", "format"]),
    "readings": (["title", "creator", "publisher", "year", "topic", "lens", "license", "summary", "words", "headings", "body", "plain_text"],
                 ["title", "topic", "publisher"], ["title"]),
}
dIds = {"paths": "path_id", "resources": "resource_id", "readings": "reading_id"}
dTypes = {"access": "TEXTMEMO", "checked": "TEXTDATE", "creator": "TEXTLINE", "exercise": "TEXTMEMO", "format": "TEXTLINE",
          "lens": "TEXTLINE", "outcome": "TEXTMEMO", "publisher": "TEXTLINE", "seconds": "INTEGER", "steps": "TEXTMEMO",
          "stream_url": "TEXTLINE", "summary": "TEXTMEMO", "title": "TEXTLINE", "topic": "TEXTLINE", "transcript_url": "TEXTLINE",
          "year": "TEXTLINE", "license": "TEXTLINE", "words": "INTEGER", "headings": "INTEGER", "body": "TEXTMARKDOWN", "plain_text": "TEXTMEMO"}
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
    "Research study": "One study's findings, with its methods and limits; later studies may differ.",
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
    ("readings", ""): "Open works in full: classics of self-help and practical philosophy, and studies, reviews and guidance on wellbeing, strengths and stress, each public domain or openly licensed. Control+Shift+H reads one as a web page.",
    ("readings", "title"): "The work's title.",
    ("readings", "creator"): "Its authors or credited organization.",
    ("readings", "publisher"): "Its journal or publisher. Control+F2 lists them.",
    ("readings", "year"): "The year it was first published, or its era for an ancient work.",
    ("readings", "topic"): "The area it helps with. Control+F2 lists them.",
    ("readings", "lens"): "The kind of evidence it is. Control+F2 lists them.",
    ("readings", "license"): "Why it may be shared: public domain, or its open license. Control+F2 lists them.",
    ("readings", "summary"): "What it found or offers, in a sentence written for this database.",
    ("readings", "words"): "How many words it holds.",
    ("readings", "headings"): "How many headings its Markdown kept, a measure of its structure.",
    ("readings", "body"): "The work as Markdown, from whichever of its files gave the best. Browse HTML shows it.",
    ("readings", "plain_text"): "Its words alone, without Markdown, which the full-text index reads.",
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

; readings holds open works in full -- self-help classics, and studies, reviews and guidance, each public domain or openly licensed. Browse HTML
; (Control+Shift+H) reads one with its headings; Full-text match finds a word in any of them.
[Table:readings]

SelectFields = title, topic, publisher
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


def docsFolder(lsArgs):
    r"""The folder of the readings' files: named on the command line, in the LifeSkillsDocs environment variable, or
    C:\docs\psych_doc; "" when none is on this computer."""
    for sPlace in [s for s in lsArgs if not s.startswith("--")] + [os.environ.get("LifeSkillsDocs", ""), sDocsDefault]:
        if sPlace and os.path.isdir(sPlace): return os.path.abspath(sPlace)
    return ""


def stemKey(sName):
    """A file's name without its extensions or a download's -001, so every copy of one work matches."""
    import re
    sStem = os.path.splitext(sName)[0]
    sStem = re.sub(r"(?i)\.(docx?|pdf|pub|indd|qxd|fm|tex|wpd)$", "", sStem)
    sStem = re.sub(r"(?i)-00\d$", "", sStem)
    return re.sub(r"[^a-z0-9]", "", sStem.lower())


def readingFiles(sFolder, sFile, dByStem):
    """Every copy of one reading in the folder that bestMarkdown can read: the named file and those of the same name
    with another extension. Never the .txt, which keeps no headings or lists."""
    lsOut = [os.path.join(sFolder, s) for s in dByStem.get(stemKey(sFile), [])
             if os.path.splitext(s)[1].lower().lstrip(".") in lsReadingTypes]
    sNamed = os.path.join(sFolder, sFile)
    if os.path.isfile(sNamed) and sNamed not in lsOut: lsOut.insert(0, sNamed)
    return lsOut


def oldReadings(oKb):
    """The readings of the database being replaced, by title, for a build on a computer without the folder."""
    import sqlite3
    if not os.path.isfile(oKb.sTarget): return {}
    try:
        oOld = sqlite3.connect(oKb.sTarget)
        oOld.row_factory = sqlite3.Row
        dOut = {r["title"]: dict(r) for r in oOld.execute("SELECT * FROM readings")}
        oOld.close()
        return dOut
    except Exception as oError:
        oKb.log("CARRY the replaced database's readings could not be read: %s" % oError)
        return {}


def gutenbergCache(oKb):
    """The kit's polite fetcher, keeping Project Gutenberg's pages beside the converted copies, outside the project."""
    import docCollection, homerFetch
    oCache = homerFetch.Cache(os.path.join(docCollection.cacheFolder(), "gutenberg"), fLog=oKb.log, nDelay=2.0)
    oCache.bTrustKept = True   # a public-domain text does not change in a way that matters; ask once
    return oCache


def gutenbergFile(oKb, oCache, sNumber):
    """The eBook's HTML with Project Gutenberg's header, footer and name taken out, written as pg<n>.htm in the cache
    for bestMarkdown; "" when it could not be had. Pictures go, except a drop capital, which becomes its letter."""
    import re
    sUrl = "https://www.gutenberg.org/cache/epub/%s/pg%s-images.html" % (sNumber, sNumber)
    dResult = oCache.fetch(sUrl)
    oKb.log("GUTENBERG %s: %s, HTTP %s %s" % (sUrl, dResult.get("status"), dResult.get("code"), dResult.get("error", "")))
    if not dResult.get("body"): return ""
    sHtml = dResult["body"].decode("utf-8", "replace")
    sHtml = re.sub(r"(?is)<section[^>]*pg-boilerplate[^>]*>.*?</section>", "", sHtml)
    oStart = re.search(r"\*\*\*\s*START OF (THE|THIS) PROJECT GUTENBERG[^*]*\*\*\*", sHtml, re.I)
    if oStart:
        oBody = re.search(r"(?i)<body[^>]*>", sHtml)
        oClose = re.search(r"(?i)</(pre|p|div|span)>", sHtml[oStart.end():])
        iFrom = oStart.end() + (oClose.end() if oClose else 0)
        sHtml = (sHtml[:oBody.end()] if oBody else "") + sHtml[iFrom:]
    oEnd = re.search(r"\*\*\*\s*END OF (THE|THIS) PROJECT GUTENBERG", sHtml, re.I)
    if oEnd:
        iOpen = max(sHtml.rfind("<pre", 0, oEnd.start()), sHtml.rfind("<p", 0, oEnd.start()), sHtml.rfind("<div", 0, oEnd.start()))
        sHtml = sHtml[:iOpen if iOpen > 0 else oEnd.start()] + "</body></html>"
    def imageText(oMatch):
        oAlt = re.search(r'(?i)alt\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', oMatch.group(0))
        # AN EMPTY ALT IS NO LETTER (19 December 2026): Franklin's Autobiography has pictures with alt="", which
        # gave the match None and stopped the whole LifeSkills build.
        sAlt = ((oAlt.group(1) if oAlt.group(1) is not None else oAlt.group(2)) or "") if oAlt else ""
        oCap = re.match(r"(?i)\s*(capital|drop[- ]?cap|initial|illuminated)\W*(?:letter\W*)?([A-Z])\b", sAlt)
        return oCap.group(2) if oCap else ""
    sHtml = re.sub(r"(?is)<img\b[^>]*>", imageText, sHtml)
    # The page's own title and generator tag still named Project Gutenberg (first build, 19 December 2026).
    sHtml = re.sub(r"(?is)<title>.*?</title>", "", sHtml)
    sHtml = re.sub(r"(?is)<meta[^>]*gutenberg[^>]*>", "", sHtml)
    lsLeft = re.findall(r"(?i)[^<>]{0,60}project gutenberg[^<>]{0,60}", sHtml)
    if lsLeft: oKb.log("GUTENBERG %s: %s still naming Project Gutenberg, kept as the book's own text: %s" % (sNumber, kbCore.plural(len(lsLeft), "line"), " | ".join(s.strip() for s in lsLeft[:3])))
    sPath = os.path.join(oCache.sFolder, "pg%s.htm" % sNumber)
    io.open(sPath, "w", encoding="utf-8").write(sHtml)
    return sPath


def sectionOf(sMarkdown, sSection):
    """Only the essay a classic is known by, from its heading to the next heading as high or higher; the whole text when
    no heading matches."""
    import re
    fnKey = lambda s: re.sub(r"[^a-z]", "", s.lower())
    lsLines = sMarkdown.splitlines()
    for i, sLine in enumerate(lsLines):
        oHead = re.match(r"(#{1,6})\s+(.*)", sLine)
        if oHead and fnKey(oHead.group(2)) == fnKey(sSection):
            iLevel, lsOut = len(oHead.group(1)), [sLine]
            for sNext in lsLines[i + 1:]:
                oNext = re.match(r"(#{1,6})\s", sNext)
                if oNext and len(oNext.group(1)) <= iLevel: break
                lsOut.append(sNext)
            return "\n".join(lsOut).strip() + "\n"
    return sMarkdown


def addReadings(oKb, oDb, sFolder):
    """The readings, each with its best Markdown; answers how many were kept."""
    import re
    lReadings = readRows("readings.tsv")
    dOld = oldReadings(oKb)
    bGutenberg = any(d.get("gutenberg") for d in lReadings)
    sPandoc, oCache = "", None
    if sFolder or bGutenberg:
        import bestMarkdown, conversion, docCollection
        sPandoc = bestMarkdown.pandocPath()
        if not sPandoc: raise ValueError("Pandoc was not found, so the readings could not be converted; the kit's installPandoc puts it on this computer")
        bestMarkdown.prepare(oKb.log)
        oKb.log("READINGS from %s; bestMarkdown %s; pandoc %s; cache %s" % (sFolder or "Project Gutenberg only", bestMarkdown.sVersion, sPandoc, docCollection.cacheFolder()))
        if bGutenberg: oCache = gutenbergCache(oKb)
    dByStem = {}
    if sFolder:
        for sName in os.listdir(sFolder): dByStem.setdefault(stemKey(sName), []).append(sName)
    else:
        iFiled = sum(1 for d in lReadings if not d.get("gutenberg"))
        oKb.say("LifeSkills: the readings' folder is not on this computer, so %s carried over from the database being replaced."
                % kbCore.plural(iFiled, "reading is", "readings are"))
    iKept, iWords, iClassics = 0, 0, 0
    for dRow in lReadings:
        dValues = {s: dRow[s] for s in ("title", "creator", "publisher", "year", "topic", "lens", "license", "summary", "url") if dRow.get(s)}
        sGutenberg = (dRow.get("gutenberg") or "").strip()
        lsFiles = []
        if sGutenberg:
            sFile = gutenbergFile(oKb, oCache, sGutenberg)
            lsFiles = [sFile] if sFile else []
            if not lsFiles: oKb.say("  LifeSkills: Project Gutenberg's eBook %s could not be had, so %s keeps its last text, if any." % (sGutenberg, dRow["title"]))
        elif sFolder:
            lsFiles = readingFiles(sFolder, dRow["file"], dByStem)
            if not lsFiles:
                oKb.log("MISSING %s: no file named %s, or a copy of it, is in %s" % (dRow["title"], dRow["file"], sFolder))
                oKb.say("  LifeSkills: %s was not found in %s, so it was left out." % (dRow["file"], sFolder))
                continue
        if lsFiles:
            dBest = bestMarkdown.pick(lsFiles, fnLog=oKb.log, sCacheDir=docCollection.cacheFolder(), sPandoc=sPandoc)
            sBody = dBest["markdown"]
            if sBody and dRow.get("section"):
                sWhole = sBody
                sBody = sectionOf(sBody, dRow["section"])
                oKb.log("SECTION %s: %s kept of %s" % (dRow["title"], kbCore.plural(len(sBody.split()), "word"), kbCore.plural(len(sWhole.split()), "word")))
                if sBody == sWhole: oKb.say("  LifeSkills: no heading %s was found in %s, so the whole book was kept." % (dRow["section"], dRow["title"]))
            if not sBody:
                oKb.log("NO BODY %s: %s" % (dRow["title"], dBest["why"]))
                oKb.say("  LifeSkills: no Markdown could be made for %s, so it was left out; the log says why." % dRow["title"])
                continue
            sPlain = bestMarkdown.plainWords(sBody)
            dValues.update({"body": sBody, "plain_text": sPlain, "words": len(sPlain.split()), "headings": len(re.findall(r"(?m)^#{1,6} ", sBody))})
            oKb.log("READING %s: body from .%s of %s; %s, %s; %s" % (dRow["title"], conversion.typeOf(dBest["path"]), kbCore.plural(len(lsFiles), "copy", "copies"),
                    kbCore.plural(dValues["words"], "word"), kbCore.plural(dValues["headings"], "heading"), dBest.get("why", "")))
            if sGutenberg: iClassics += 1
        else:
            dPrevious = dOld.get(dRow["title"])
            if not dPrevious or not dPrevious.get("body"):
                oKb.log("NOT CARRIED %s: the replaced database has no text for it" % dRow["title"])
                continue
            dValues.update({s: dPrevious[s] for s in ("body", "plain_text", "words", "headings")})
        sLicense = dRow["license"] + ((" (%s)" % dRow["license_url"]) if dRow.get("license_url") else "")
        if sGutenberg: sLicense += ". The text was transcribed by Project Gutenberg's volunteers, eBook %s" % sGutenberg
        dValues["tags"] = "\n".join((dRow["topic"], dRow["lens"], dRow["license"]))
        dValues["notes"] = "## What it found or offers\n\n%s\n\n## Credits\n\n%s, %s%s.\n\n## Why it may be shared\n\n%s. It also qualifies for Open Knowledge: free to read, copy and build on." % (
            dRow["summary"], dRow["creator"], dRow["publisher"], (", " + dRow["year"]) if dRow.get("year") else "", sLicense)
        oDb.execute('INSERT INTO readings (%s) VALUES (%s)' % (", ".join('"%s"' % k for k in dValues), ", ".join("?" for k in dValues)), list(dValues.values()))
        iKept += 1
        iWords += dValues["words"] or 0
    if oCache: oCache.save()
    oKb.say("LifeSkills: %s in full (%s from Project Gutenberg), %s." % (kbCore.plural(iKept, "open reading"), kbCore.plural(iClassics, "classic"), kbCore.plural(iWords, "word")))
    return iKept


def build(oKb, sFolder=""):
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
    iReadings = addReadings(oKb, oDb, sFolder)
    oKb.describe(oDb, dDescriptions)
    for sTable, lsFields in (("paths", ["topic"]), ("resources", ["format", "lens", "publisher", "topic"]), ("readings", ["lens", "license", "publisher", "topic"])):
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
        "notice": "LifeSkills, by Jamal Mazrui: its paths, summaries and exercises are original, shared under CC BY-SA 4.0. Each source belongs to its publisher; the database holds only its title, credits and link. The readings are the exception: each is public domain or openly licensed, and holds its full text under the license named with it.",
        "source": "Jamal Mazrui's LifeSkills catalogue",
        "sourceUrl": "https://github.com/JamalMazrui/DbDo",
    })
    oKb.index(oDb, "resources", "resource_id", ["title", "creator", "topic", "summary", "exercise", "tags"], "bm25(10.0, 5.0, 4.0, 2.0, 2.0, 1.0)",
              ["listen*", "money", "stress"], ["title"])
    if iReadings:
        oKb.index(oDb, "readings", "reading_id", ["title", "creator", "topic", "summary", "plain_text", "tags"], "bm25(10.0, 5.0, 4.0, 3.0, 1.0, 2.0)",
                  ["optimism", "stress", "coping"], ["title"])
    oKb.index(oDb, "paths", "path_id", ["title", "topic", "outcome", "steps"], "bm25(10.0, 4.0, 2.0, 1.0)", ["goal", "obstacle"], ["title"])
    oDb.commit()
    for sName, sText in sorted(dCompanions.items()):
        sPath = os.path.join(oKb.sTemplate, sName)
        if sName.endswith(".sql") and not oDb.execute("\n".join(s for s in sText.splitlines() if not s.startswith("--"))).fetchall():
            raise ValueError("the saved search %s finds nothing in the new database" % sName)
        io.open(sPath, "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    iResources = oDb.execute("SELECT count(*) FROM resources").fetchone()[0]
    iPaths = oDb.execute("SELECT count(*) FROM paths").fetchone()[0]
    return oKb.finish(oDb, "%s, %s and %s" % (kbCore.plural(iPaths, "practice path"), kbCore.plural(iResources, "free source"),
                                              kbCore.plural(iReadings, "open reading")))


def main(lsArgs):
    oKb = kbCore.Builder("LifeSkills", "LifeSkills", __file__)
    oKb.lsSources = [os.path.join(sSources, s) for s in lsSourceFiles]
    sFolder = docsFolder(lsArgs)
    lsKit = []
    if sFolder:
        # A READING'S FILE IS A SOURCE TOO: a newer copy in the folder, or a change to the kit's bestMarkdown, rebuilds.
        dByStem = {}
        for sName in os.listdir(sFolder): dByStem.setdefault(stemKey(sName), []).append(sName)
        for dRow in readRows("readings.tsv"):
            if dRow.get("file"): oKb.lsSources += readingFiles(sFolder, dRow["file"], dByStem)
        try:
            import bestMarkdown, conversion
            lsKit = [bestMarkdown.__file__, conversion.__file__]
        except ImportError:
            pass
    if "--due" in [s.lower() for s in lsArgs] and not oKb.isDue(lsKit):
        print("LifeSkills.db is current.")
        return 0
    oKb.startLog()
    oKb.log("settings: readings folder %s; %s" % (sFolder or "not on this computer, so readings carry over", kbCore.plural(len(oKb.lsSources), "source file")))
    try:
        return build(oKb, sFolder)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("LifeSkills.db was not built: %s" % oError)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
