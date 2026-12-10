r"""makeBlindVibeCoding.py -- builds templates\BlindVibeCoding\BlindVibeCoding.db: a toolbox for blind vibe coders, the
people who build apps with AI by ear and by touch. It holds prompts to send, agent skills to install, configuration files
to copy, guidelines that explain why, resources to learn from, and workflows that put them in order.

WHY (10 December 2026, Jamal: "help me design another public db ... a feature set that helps a blind vibe coder. It
could include AI prompts, skills, and other config files. Everything must be sharable as intellectual property ... It can
work in combination with the kit ... Perhaps include the a11yskills and homerskills in some way as well"). His book Blind
Vibe Coding teaches the method, and his Blind Vibe Coding directory lists what others publish; this database is the
working kit between them: the actual text to paste, the files to drop in a project, and the steps, all searchable,
linked, and copied with one key.

THE NAME. BlindVibeCoding, after the book and the directory it serves, so a reader who knows one finds the others; DbDo's
other directory databases (BlindSkills, TechTraining) follow the same rule. It is offered in DbDoLibrary as a recommended
database, not shipped: the shipped set stays for every DbDo user, and this one serves the readers of the book.

WHAT MAY BE SHARED. Every record is shareable:
    prompts       Jamal's own prompts, curated (personal details removed, typing slips fixed, his wording kept), and
                  prompts written for this database. CC BY-SA 4.0.
    configs       original files written for this database: AGENTS.md, CLAUDE.md, Copilot instructions, ACCESSIBILITY.md,
                  .editorconfig, .gitattributes, Visual Studio Code settings, a prompt template, the Camel Type style guide
                  and a skill skeleton. CC BY-SA 4.0.
    guidelines    the Blind Vibe Coding directory's nonvisual development checklist and the Homer kit's working rules,
                  each with why. CC BY-SA 4.0.
    workflows     original step-by-step routes through the other tables. CC BY-SA 4.0.
    skills        the Homer Skills with their full text, read from the kit at build time (MIT), and the other skills of the
                  Accessibility Skills for AI Agents directory by their facts, one-line description and link only: their
                  full text stays with their publishers, under their own licenses.
    resources     the Blind Vibe Coding directory's 64 entries: his own descriptions, with each resource only named and
                  linked.

THE SOURCES, data\BlindVibeCoding:
    prompts\*.md        one prompt a file: a header of fields between lines of three hyphens, then the prompt itself
    configs\*.md        one configuration file a file, the same way; the body is the file's exact text
    guidelines.md       one guideline a level 2 heading, its fields as "- name: value" lines
    workflows.md        one workflow a level 2 heading, its fields, then numbered steps; {table: title} in a step names a
                        record, which the build links and the step says by title
    a11yskills.json     the skills of the Accessibility Skills for AI Agents page other than the Homer Skills, drawn from
                        that page on 10 December 2026
    resources.json      the entries of the Blind Vibe Coding page, drawn from it on 10 December 2026
The Homer Skills come from the kit itself, %HomerDev%\.claude\skills\*\SKILL.md, so each build carries their current text.

THE TABLES. Keyed as DbDo keys any table; each is known by its title (a skill by its title and publisher). maps links them:
    uses       a workflow to each record a step names; the link's notes say which step
    applies    a prompt or configuration file to each guideline it puts into practice
    holds      a resource that is a collection of skills to the skills it holds

    scripts\makeBlindVibeCoding [--due]

The log goes to logs\DbDo-makeBlindVibeCoding-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import glob, io, json, os, re, sys, traceback

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore

sName = "BlindVibeCoding"
sSources = os.path.join(kbCore.sProject, "data", sName)
sSkillFolder = os.path.join(kbCore.sKit, ".claude", "skills")
sHomerRepo = "https://github.com/JamalMazrui/HomerDev"
sHomerPublisher = "HomerDev"

dSpecs = {
    "configs": (["title", "file_name", "kind", "tool", "purpose", "body", "words"], ["title", "kind"], ["title"]),
    "guidelines": (["title", "area", "guidance", "why", "source"], ["title", "area"], ["title"]),
    "prompts": (["title", "task", "platform", "language", "origin", "purpose", "body", "adapt", "words"], ["title", "task"], ["title"]),
    "resources": (["title", "category", "type", "publisher", "cost", "date", "level", "platforms", "evidence", "description",
                   "transcript_url", "page_url"], ["title", "category"], ["title"]),
    "skills": (["title", "name", "collection", "topic", "publisher", "license", "tier", "invocation", "description", "body",
                "words", "repository", "repository_url"], ["title", "publisher"], ["title", "publisher"]),
    "workflows": (["title", "level", "goal", "steps"], ["title", "level"], ["title"]),
}
dIds = {"configs": "config_id", "guidelines": "guideline_id", "prompts": "prompt_id", "resources": "resource_id", "skills": "skill_id",
        "workflows": "workflow_id"}
dTypes = {"adapt": "TEXTMEMO", "area": "TEXTLINE", "body": "TEXTMARKDOWN", "category": "TEXTLINE", "collection": "TEXTLINE",
          "cost": "TEXTMEMO", "date": "TEXTLINE", "description": "TEXTMEMO", "evidence": "TEXTLINE", "file_name": "TEXTLINE",
          "goal": "TEXTMEMO", "guidance": "TEXTMEMO", "invocation": "TEXTLINE", "kind": "TEXTLINE", "language": "TEXTLINE",
          "level": "TEXTLINE", "license": "TEXTLINE", "name": "TEXTLINE", "origin": "TEXTLINE", "page_url": "TEXTLINE",
          "platform": "TEXTLINE", "platforms": "TEXTLINE", "publisher": "TEXTLINE", "purpose": "TEXTMEMO", "repository": "TEXTLINE",
          "repository_url": "TEXTLINE", "source": "TEXTLINE", "steps": "TEXTMEMO", "task": "TEXTLINE", "tier": "TEXTLINE",
          "title": "TEXTLINE", "tool": "TEXTLINE", "topic": "TEXTLINE", "transcript_url": "TEXTLINE", "type": "TEXTLINE",
          "why": "TEXTMEMO", "words": "INTEGER"}
# A configuration file's body is its exact text (JSON, .editorconfig), not Markdown, so it is not rendered as Markdown.
dTableTypes = {"configs": {"body": "TEXTMEMO"}}
dKinds = {
    "applies": "The prompt or configuration file puts this guideline into practice.",
    "holds": "The resource is a collection of skills, and this skill is one of them.",
    "uses": "A step of the workflow uses this record; the link's notes say which step.",
}
# The collections among the resources, each with the publisher of the skills it holds (None: all of them).
dCollections = {"Accessibility Agents": "Community Access", "Accessibility Skills by Mike Gifford": "Mike Gifford",
                "Accessibility Skills for AI Agents": None, "Homer Skills": sHomerPublisher}
dDescriptions = {
    ("*", ""): "A toolbox for blind vibe coders, people who build apps with AI by ear and by touch: prompts to send, agent skills to install, configuration files to copy, guidelines that say why, resources to learn from, and workflows that put them in order. Start in workflows.",
    ("configs", ""): "Files to drop into a project, such as AGENTS.md and editor settings, each with its exact text. Copy the body into a file of the name given.",
    ("guidelines", ""): "Practices for building apps by ear, each with why it matters. Enter on a guideline lists the prompts and files that put it into practice.",
    ("prompts", ""): "Prompts to paste into an AI assistant, each with its purpose and how to adapt it.",
    ("resources", ""): "Guides, tools, courses, communities, podcasts and research about building apps with AI as a screen reader user, from the Blind Vibe Coding directory.",
    ("skills", ""): "Agent skills about accessibility: the Homer Skills with their full text, and others by their description and link.",
    ("workflows", ""): "Step-by-step routes through the other tables, from a first app to a long project. Enter goes to the records a workflow uses.",
    ("configs", "title"): "What the file is for.",
    ("configs", "file_name"): "The name to save it under, with its folder when one is needed.",
    ("configs", "kind"): "The kind of file, such as agent instructions or editor settings. Control+F2 lists them.",
    ("configs", "tool"): "The tools that read the file.",
    ("configs", "purpose"): "What the file does for you, in a sentence.",
    ("configs", "body"): "The file's exact text, to copy into a file of its name.",
    ("configs", "words"): "How many words the file holds.",
    ("guidelines", "title"): "The guideline, in a few words.",
    ("guidelines", "area"): "The part of the work it is about, such as planning or checking. Control+F2 lists them.",
    ("guidelines", "guidance"): "What to do.",
    ("guidelines", "why"): "Why it matters.",
    ("guidelines", "source"): "Where the guideline comes from: the Blind Vibe Coding checklist or the Homer Development Kit.",
    ("prompts", "title"): "The prompt's name.",
    ("prompts", "task"): "The kind of work it asks for. Control+F2 lists them.",
    ("prompts", "platform"): "The platform it is written for, or Any.",
    ("prompts", "language"): "The programming language it asks for, when it names one.",
    ("prompts", "origin"): "Whether it is Jamal Mazrui's own prompt or was written for this database.",
    ("prompts", "purpose"): "What the prompt gets you, in a sentence.",
    ("prompts", "body"): "The prompt itself, to paste into an AI assistant. Fill in the parts in square brackets.",
    ("prompts", "adapt"): "How to change it for your own work.",
    ("prompts", "words"): "How many words the prompt holds.",
    ("resources", "title"): "The resource's title.",
    ("resources", "category"): "Its group in the Blind Vibe Coding directory. Control+F2 lists them.",
    ("resources", "type"): "What it is, such as software, a podcast or a paper.",
    ("resources", "publisher"): "Who publishes it.",
    ("resources", "cost"): "What it costs.",
    ("resources", "date"): "When it was published or last updated.",
    ("resources", "level"): "Beginner, Intermediate or Advanced. Control+F2 lists them.",
    ("resources", "platforms"): "The platforms it covers.",
    ("resources", "evidence"): "The kind of evidence found about its use with a screen reader, or about the accessibility of what it builds.",
    ("resources", "description"): "What it offers, as the directory describes it.",
    ("resources", "transcript_url"): "A transcript, when there is one.",
    ("resources", "page_url"): "A web page about it, when its title links straight to a recording or file.",
    ("skills", "title"): "The skill's title.",
    ("skills", "name"): "The skill's name, which is also its folder's name.",
    ("skills", "collection"): "Homer Skills, kept here in full, or the Accessibility Skills for AI Agents directory, kept here by link.",
    ("skills", "topic"): "Its subject group. Control+F2 lists them.",
    ("skills", "publisher"): "Who publishes it. Control+F2 lists them.",
    ("skills", "license"): "The license it is shared under.",
    ("skills", "tier"): "Its role in its collection, such as specialist or helper, when it says.",
    ("skills", "invocation"): "How it is started, when it says.",
    ("skills", "description"): "When to use it, as its header says.",
    ("skills", "body"): "Its full instructions, for the Homer Skills; the others are linked in url.",
    ("skills", "words"): "How many words its instructions hold, when they are here.",
    ("skills", "repository"): "The repository it comes from.",
    ("skills", "repository_url"): "The address of that repository.",
    ("workflows", "title"): "The workflow's name.",
    ("workflows", "level"): "Beginner, Intermediate or Advanced.",
    ("workflows", "goal"): "What the workflow gets done.",
    ("workflows", "steps"): "The steps, numbered, one to a line.",
}

dCompanions = {
    sName + ".inix": """; BlindVibeCoding.inix -- how this database opens, and how each table is heard.
;
; BLINDVIBECODING. A toolbox for blind vibe coders, people who build apps with AI by ear and by touch. The window opens on
; workflows: step-by-step routes from a first app in a chat window to a long project. Shift+W says a workflow whole;
; Enter goes to the prompts, skills, files, guidelines and resources it uses, and Backspace comes back.
;
; prompts holds text to paste into an AI assistant, and configs holds files to drop into a project: go to the body field
; and copy it. skills holds agent skills, the Homer Skills in full; guidelines says why each practice matters; resources
; holds the Blind Vibe Coding directory. Filter Records (Control+F) offers Full-text match on prompts, skills,
; resources and configs.
;
; scripts\\makeBlindVibeCoding in DbDo's development folder builds this database and writes this file.

[Database]
; A REFERENCE DATABASE: rebuilt from its lists, so the copy DbDo opens follows each newer build.
FollowTemplate = yes

InitialTable = workflows

[Table:configs]

SelectFields = title, file_name, kind
OrderFields = kind, title

[Table:guidelines]

SelectFields = title, area
OrderFields = area, title

[Table:prompts]

SelectFields = title, task, platform
OrderFields = task, title

[Table:resources]

SelectFields = title, category, level
OrderFields = category, title

[Table:skills]

SelectFields = title, publisher, topic
OrderFields = topic, title

[Table:workflows]

SelectFields = title, level
""",
    "report.inix": """; Report definitions for the BlindVibeCoding template. Run them with Run Report (Alt+Shift+R).

FileTask = report

; Every prompt, by the kind of work it asks for, ready to copy.
[prompt_book]
@table = prompts
@sort = task, title
header = \"\"\"
# Blind Vibe Coding Prompts
\"\"\"
detail = \"\"\"
## $title

$purpose

$body

How to adapt it: $adapt
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "prompt" : "prompts" }}.**
\"\"\"

; Every workflow, with its steps.
[workflow_guide]
@table = workflows
@sort = level, title
header = \"\"\"
# Blind Vibe Coding Workflows
\"\"\"
detail = \"\"\"
## $title

$goal

$steps
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "workflow" : "workflows" }}.**
\"\"\"

; The guidelines, by area, with why each matters.
[guideline_card]
@table = guidelines
@sort = area, title
header = \"\"\"
# Guidelines for Blind Vibe Coding
\"\"\"
detail = \"\"\"
## $title

$guidance

Why: $why
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "guideline" : "guidelines" }}.**
\"\"\"
""",
    "Beginner-Resources.sql": """-- Beginner-Resources.sql -- the resources for someone who uses a screen reader well but has not programmed.

SELECT title, category, platforms, cost
FROM resources
WHERE level LIKE '%Beginner%'
ORDER BY category, title;
""",
    "Find-Keyboard.sql": """-- Find-Keyboard.sql -- the skills that mention the keyboard, best match first, with the passage.
-- Change the word after MATCH to search for another.

SELECT s.title, s.publisher, snippet(skills_fts, -1, '', '', ' ... ', 18) AS passage
FROM skills_fts JOIN skills s ON s.skill_id = skills_fts.rowid
WHERE skills_fts MATCH 'keyboard'
ORDER BY rank, s.title;
""",
    "Homer-Skills.sql": """-- Homer-Skills.sql -- the Homer Skills, whose full text is here, longest first.

SELECT title, words, description
FROM skills
WHERE coalesce(body, '') <> ''
ORDER BY words DESC, title;
""",
    "Prompts-with-Answers.sql": """-- Prompts-with-Answers.sql -- prompts that answer the AI's questions in advance, a habit worth copying.

SELECT title, task, words
FROM prompts
WHERE body LIKE '%Q. %' AND body LIKE '%A. %'
ORDER BY words DESC, title;
""",
    "Workflow-Steps.sql": """-- Workflow-Steps.sql -- each workflow's steps with the records they use, in order.

SELECT w.title AS workflow, m.notes AS step, m.tbl2 AS kind,
  coalesce((SELECT title FROM prompts WHERE prime = m.prime2 AND m.tbl2 = 'prompts'),
           (SELECT title FROM skills WHERE prime = m.prime2 AND m.tbl2 = 'skills'),
           (SELECT title FROM configs WHERE prime = m.prime2 AND m.tbl2 = 'configs'),
           (SELECT title FROM guidelines WHERE prime = m.prime2 AND m.tbl2 = 'guidelines'),
           (SELECT title FROM resources WHERE prime = m.prime2 AND m.tbl2 = 'resources')) AS uses
FROM workflows w JOIN maps m ON m.tbl1 = 'workflows' AND m.prime1 = w.prime AND m.kind = 'uses'
ORDER BY w.title, CAST(substr(m.notes, 6) AS INTEGER), m.tbl2;
""",
    "Windows-Prompts.dbdo": """; Windows-Prompts.dbdo -- the prompts written for Windows, by task.

table = prompts
where = platform = 'Windows'
order = task, title
""",
}


def readText(sPath):
    return io.open(sPath, encoding="utf-8-sig").read().replace("\r\n", "\n")


def splitHeader(sText):
    """A file's fields, from the header between its first two lines of three hyphens, and the text after it."""
    dFields = {}
    if not sText.startswith("---\n"): return dFields, sText.strip()
    iEnd = sText.index("\n---\n", 4)
    for sLine in sText[4:iEnd].splitlines():
        if ":" in sLine:
            sKey, sValue = sLine.split(":", 1)
            dFields[sKey.strip()] = sValue.strip()
    return dFields, sText[iEnd + 5:].strip()


def unquote(sValue):
    if len(sValue) >= 2 and sValue[0] == sValue[-1] and sValue[0] in "\"'": sValue = sValue[1:-1].replace('\\"', '"')
    return sValue


def readHeadings(sPath):
    """The records of a guidelines or workflows file: a title, its "- name: value" fields, and its numbered lines."""
    lRecords, dRecord = [], None
    for sLine in readText(sPath).splitlines():
        if sLine.startswith("## "):
            dRecord = {"title": sLine[3:].strip(), "steps": []}
            lRecords.append(dRecord)
        elif dRecord is None: continue
        elif re.match(r"^- [a-z_]+: ", sLine):
            sKey, sValue = sLine[2:].split(":", 1)
            dRecord[sKey.strip()] = sValue.strip()
        elif re.match(r"^\d+\. ", sLine): dRecord["steps"].append(re.sub(r"^\d+\. ", "", sLine).strip())
    return lRecords


def wordCount(sText):
    return len(re.findall(r"\w+", sText or ""))


def insert(oDb, sTable, dValues):
    dValues = {k: v for k, v in dValues.items() if v not in (None, "")}
    return oDb.execute('INSERT INTO "%s" (%s) VALUES (%s) RETURNING prime' % (
        sTable, ", ".join('"%s"' % k for k in dValues), ", ".join("?" for k in dValues)), list(dValues.values())).fetchone()[0]


def homerSkills(oKb):
    """Each Homer Skill's fields, from its SKILL.md in the kit."""
    lsPaths = sorted(glob.glob(os.path.join(sSkillFolder, "*", "SKILL.md")))
    if not lsPaths: raise ValueError("no Homer Skills were found in %s; set HomerDev to the kit's folder" % sSkillFolder)
    lRows = []
    for sPath in lsPaths:
        dHead, sBody = splitHeader(readText(sPath))
        sSkill = unquote(dHead.get("name", "")) or os.path.basename(os.path.dirname(sPath))
        lRows.append({"title": sSkill, "name": sSkill, "collection": "Homer Skills", "topic": "Homer Development Kit", "publisher": sHomerPublisher,
                      "license": unquote(dHead.get("license", "")) or "MIT", "description": unquote(dHead.get("description", "")), "body": sBody,
                      "words": wordCount(sBody), "repository": "JamalMazrui/HomerDev", "repository_url": sHomerRepo,
                      "url": "%s/tree/main/.claude/skills/%s" % (sHomerRepo, sSkill)})
    oKb.log("HOMER SKILLS %d from %s" % (len(lRows), sSkillFolder))
    return lRows


def build(oKb):
    lPromptFiles = sorted(glob.glob(os.path.join(sSources, "prompts", "*.md")))
    lConfigFiles = sorted(glob.glob(os.path.join(sSources, "configs", "*.md")))
    lGuidelines = readHeadings(os.path.join(sSources, "guidelines.md"))
    lWorkflows = readHeadings(os.path.join(sSources, "workflows.md"))
    lOtherSkills = json.loads(readText(os.path.join(sSources, "a11yskills.json")))
    lResources = json.loads(readText(os.path.join(sSources, "resources.json")))
    lHomer = homerSkills(oKb)
    oKb.log("SOURCES %d prompts, %d configs, %d guidelines, %d workflows, %d Homer Skills, %d other skills, %d resources" % (
        len(lPromptFiles), len(lConfigFiles), len(lGuidelines), len(lWorkflows), len(lHomer), len(lOtherSkills), len(lResources)))
    oDb = oKb.newDatabase()
    for sTable, (lsFields, lsLook, lsPrime) in sorted(dSpecs.items()):
        dAll = dict(dTypes)
        dAll.update(dTableTypes.get(sTable, {}))
        oKb.table(oDb, sTable, dIds[sTable], lsFields, lsLook, lsPrime, dAll)
    dPrimes, lApplies = {}, []

    def remember(sTable, sTitle, sPrime):
        if (sTable, sTitle.lower()) in dPrimes: raise ValueError("two %s are titled %s" % (sTable, sTitle))
        dPrimes[sTable, sTitle.lower()] = sPrime

    for sTable, lsFiles in (("prompts", lPromptFiles), ("configs", lConfigFiles)):
        for sPath in lsFiles:
            dHead, sBody = splitHeader(readText(sPath))
            if not dHead.get("title"): raise ValueError("%s has no title in its header" % sPath)
            if sTable == "prompts":
                dValues = {"title": dHead["title"], "task": dHead.get("task"), "platform": dHead.get("platform"), "language": dHead.get("language"),
                           "origin": dHead.get("origin"), "purpose": dHead.get("purpose"), "body": sBody, "adapt": dHead.get("adapt"),
                           "words": wordCount(sBody), "tags": "\n".join(s for s in (dHead.get("task"), dHead.get("platform"), dHead.get("language")) if s),
                           "notes": "## Purpose\n\n%s\n\n## How to adapt it\n\n%s\n\nThe prompt itself is in the body field." % (dHead.get("purpose", ""), dHead.get("adapt", ""))}
            else:
                dValues = {"title": dHead["title"], "file_name": dHead.get("file_name"), "kind": dHead.get("kind"), "tool": dHead.get("tool"),
                           "purpose": dHead.get("purpose"), "body": sBody, "words": wordCount(sBody), "tags": dHead.get("kind"),
                           "notes": "## Purpose\n\n%s\n\n## How to use it\n\nCopy the body field into a file named %s. It is read by %s." % (
                               dHead.get("purpose", ""), dHead.get("file_name", ""), dHead.get("tool", ""))}
            remember(sTable, dHead["title"], insert(oDb, sTable, dValues))
            for sGuideline in [s.strip() for s in dHead.get("applies", "").split(";") if s.strip()]: lApplies.append((sTable, dHead["title"], sGuideline))
    for dRow in lGuidelines:
        remember("guidelines", dRow["title"], insert(oDb, "guidelines", {
            "title": dRow["title"], "area": dRow.get("area"), "guidance": dRow.get("guidance"), "why": dRow.get("why"), "source": dRow.get("source"),
            "tags": dRow.get("area"), "notes": "## What to do\n\n%s\n\n## Why\n\n%s" % (dRow.get("guidance", ""), dRow.get("why", ""))}))
    for dRow in lHomer + lOtherSkills:
        sTitle = dRow["title"]
        dValues = {"title": sTitle, "name": dRow.get("name"), "collection": dRow.get("collection") or "Accessibility Skills for AI Agents",
                   "topic": dRow.get("topic") or dRow.get("group"), "publisher": dRow["publisher"], "license": dRow.get("license"),
                   "tier": dRow.get("tier"), "invocation": dRow.get("invocation"), "description": dRow.get("description"), "body": dRow.get("body"),
                   "words": dRow.get("words"), "repository": dRow.get("repository"), "repository_url": dRow.get("repository_url"), "url": dRow.get("url"),
                   "tags": "\n".join(s for s in (dRow.get("topic") or dRow.get("group"), dRow["publisher"]) if s),
                   "notes": "## When to use it\n\n%s\n\n## Where to get it\n\nFrom %s, under the %s license. %s" % (
                       dRow.get("description", ""), dRow.get("repository", ""), dRow.get("license", ""),
                       "Its full text is in the body field." if dRow.get("body") else "Control+Shift+U opens its source.")}
        remember("skills", "%s, %s" % (sTitle, dRow["publisher"]), insert(oDb, "skills", dValues))
    for dRow in lResources:
        remember("resources", dRow["title"], insert(oDb, "resources", {
            "title": dRow["title"], "category": dRow.get("category"), "type": dRow.get("type"), "publisher": dRow.get("publisher"),
            "cost": dRow.get("cost"), "date": dRow.get("date"), "level": dRow.get("level"), "platforms": dRow.get("platforms"),
            "evidence": dRow.get("evidence"), "description": dRow.get("description"), "transcript_url": dRow.get("transcript"),
            "page_url": dRow.get("web_page"), "url": dRow.get("url"), "tags": "\n".join(s for s in (dRow.get("category"), dRow.get("level")) if s),
            "notes": "## What it offers\n\n%s\n\n## Cost\n\n%s\n\n## Evidence\n\n%s" % (dRow.get("description", ""), dRow.get("cost", ""), dRow.get("evidence") or "None found either way.")}))
    lsMissing = []

    def link(sFrom, sFromTitle, sKind, sTo, sToTitle, sNote=None):
        tFrom, tTo = (sFrom, sFromTitle.lower()), (sTo, sToTitle.lower())
        if tFrom not in dPrimes or tTo not in dPrimes:
            lsMissing.append("%s %s -> %s %s" % (sFrom, sFromTitle, sTo, sToTitle))
            return False
        oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES (?, ?, ?, ?, ?, ?)",
                    (sFrom, dPrimes[tFrom], sKind, sTo, dPrimes[tTo], sNote))
        return True

    for sTable, sTitle, sGuideline in lApplies: link(sTable, sTitle, "applies", "guidelines", sGuideline)
    for sResource, sPublisher in sorted(dCollections.items()):
        for dRow in lHomer + lOtherSkills:
            if sPublisher is None or dRow["publisher"] == sPublisher:
                link("resources", sResource, "holds", "skills", "%s, %s" % (dRow["title"], dRow["publisher"]))
    def spoken(oMatch):
        """A record named in a step, as the step says it: its title, less a skill's publisher."""
        sTitle = oMatch.group(2).strip()
        return "\"%s\"" % (sTitle.rsplit(",", 1)[0] if oMatch.group(1) == "skills" else sTitle)

    for dRow in lWorkflows:
        sSteps = "\n".join("%d. %s" % (iStep, re.sub(r"\{(\w+): ([^}]+)\}", spoken, sStep)) for iStep, sStep in enumerate(dRow["steps"], 1))
        remember("workflows", dRow["title"], insert(oDb, "workflows", {
            "title": dRow["title"], "level": dRow.get("level"), "goal": dRow.get("goal"), "steps": sSteps, "tags": dRow.get("level"),
            "notes": "## Goal\n\n%s\n\n## Steps\n\n%s\n\nEnter goes to the records these steps use." % (dRow.get("goal", ""), sSteps)}))
        for iStep, sStep in enumerate(dRow["steps"], 1):
            for sTable, sTitle in re.findall(r"\{(\w+): ([^}]+)\}", sStep): link("workflows", dRow["title"], "uses", sTable, sTitle.strip(), "Step %d" % iStep)
    if lsMissing: raise ValueError("a link names a record that is not in the lists: " + "; ".join(lsMissing))
    oKb.describe(oDb, dDescriptions)
    for sTable, lsFields in (("configs", ["kind"]), ("guidelines", ["area", "source"]), ("prompts", ["task", "platform", "origin"]),
                             ("resources", ["category", "level"]), ("skills", ["collection", "publisher", "topic"]), ("workflows", ["level"])):
        for sField in lsFields:
            lsValues = sorted({r[0] for r in oDb.execute('SELECT "%s" FROM "%s" WHERE coalesce("%s", \'\') <> \'\'' % (sField, sTable, sField))}, key=str.lower)
            for iOrdinal, sValue in enumerate(lsValues, 1):
                oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal) VALUES ('makeBlindVibeCoding', ?, ?, ?, ?)", (sTable, sField, sValue, iOrdinal))
    for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeBlindVibeCoding', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
    oKb.facts(oDb, {
        "license": "CC BY-SA 4.0",
        "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
        "notice": "BlindVibeCoding, by Jamal Mazrui: its prompts, configuration files, guidelines, workflows and descriptions are shared under CC BY-SA 4.0. The Homer Skills are included in full under the MIT license. Every other skill and resource belongs to its publisher under its own license; the database holds only its facts, its description and its link.",
        "source": "Jamal Mazrui's Blind Vibe Coding collection",
        "sourceUrl": "https://github.com/JamalMazrui/DbDo",
    })
    oKb.index(oDb, "prompts", "prompt_id", ["title", "task", "purpose", "body", "adapt"], "bm25(10.0, 4.0, 3.0, 1.0, 2.0)", ["screen reader", "log*", "axe"], ["title"])
    oKb.index(oDb, "skills", "skill_id", ["title", "name", "topic", "publisher", "description", "body"], "bm25(10.0, 8.0, 3.0, 2.0, 4.0, 1.0)",
              ["keyboard", "NVDA", "installer"], ["title", "publisher"])
    oKb.index(oDb, "resources", "resource_id", ["title", "publisher", "category", "description"], "bm25(10.0, 3.0, 2.0, 2.0)", ["Claude", "NVDA", "podcast"], ["title"])
    oKb.index(oDb, "configs", "config_id", ["title", "file_name", "kind", "purpose", "body"], "bm25(10.0, 6.0, 3.0, 3.0, 1.0)", ["agent", "encoding"], ["title"])
    oDb.commit()
    for sFile, sText in sorted(dCompanions.items()):
        if sFile.endswith(".sql") and not oDb.execute("\n".join(s for s in sText.splitlines() if not s.startswith("--"))).fetchall():
            raise ValueError("the saved search %s finds nothing in the new database" % sFile)
        io.open(os.path.join(oKb.sTemplate, sFile), "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    dCounts = {s: oDb.execute('SELECT count(*) FROM "%s"' % s).fetchone()[0] for s in dSpecs}
    iMaps = oDb.execute("SELECT count(*) FROM maps").fetchone()[0]
    oKb.log("COUNTS %s; %s" % (", ".join("%s %d" % t for t in sorted(dCounts.items())), kbCore.plural(iMaps, "link")))
    return oKb.finish(oDb, "%s, %s, %s, %s, %s and %s" % (
        kbCore.plural(dCounts["workflows"], "workflow"), kbCore.plural(dCounts["prompts"], "prompt"), kbCore.plural(dCounts["skills"], "skill"),
        kbCore.plural(dCounts["configs"], "configuration file"), kbCore.plural(dCounts["guidelines"], "guideline"), kbCore.plural(dCounts["resources"], "resource")))


def main(lsArgs):
    oKb = kbCore.Builder(sName, sName, __file__)
    # A CHANGE TO ANY SOURCE REBUILDS IT, the Homer Skills in the kit included, so the database carries their current text.
    oKb.lsSources = sorted(glob.glob(os.path.join(sSources, "*.*")) + glob.glob(os.path.join(sSources, "prompts", "*.md"))
                           + glob.glob(os.path.join(sSources, "configs", "*.md")) + glob.glob(os.path.join(sSkillFolder, "*", "SKILL.md")))
    if "--due" in [s.lower() for s in lsArgs] and not oKb.isDue():
        print("%s.db is current." % sName)
        return 0
    oKb.startLog()
    try:
        return build(oKb)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("%s.db was not built: %s" % (sName, oError))
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
