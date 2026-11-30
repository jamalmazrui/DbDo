r"""makeWCAGBook.py -- RETIRED 29 November 2026 (Jamal: WCAG.db is to hold only the latest official version and the W3C's own
supporting documents, so makeWCAG now builds it from the W3C's wcag repository). Kept for rollback; nothing runs it.
To roll back, copy this file over makeWCAG.py. It built DbDo's WCAG template from WCAG in a Book: every WCAG 2.2 success criterion with its Understanding
document, the guidelines, the glossary and the book's other sections, searched by full text.

WHY (29 November 2026, Jamal: "Add public WCAG.md with fts"). WCAG in a Book, Jamal's compendium of the W3C's WCAG 2.2
guidance (his wcag_in_a_book project on GitHub, built by its wcag_in_a_book.py), is one Markdown file of about 100,000
words. As a database, each criterion becomes a record you can filter by level or version, link to its guideline and to
the glossary terms it uses, and find by any word. It ships with DbDo: the W3C Document License lets the W3C text be
copied with its notice, which each record's url and the database's description keep.

WHAT IT MAKES. templates\WCAG\WCAG.db, the Homer way (the homer-db skill), with kbCore's Builder, as DisabilityEmployment:

    criteria    the 87 success criteria, one a row, in WCAG's order (seq): number, name, level (A, AA or AAA), version
                (the WCAG version that added it: 2.0, 2.1 or 2.2), guideline, principle, the criterion's own words, the
                In brief goal, what to do and why it matters, and the whole Understanding document; url opens it at W3C.
    guidelines  the 13 guidelines, with their words and how many criteria each holds.
    terms       the glossary: each term WCAG defines, with its definition and how many criteria use it.
    sections    the book's front matter and Part Two: ARIA, ATAG, UAAG, ACT, contrast formulas, WCAG2ICT, laws and
                conformance statements.
    maps        part_of (criterion to guideline), uses_term (criterion to each glossary term in its own words) and
                refers_to (criterion to each other criterion its Understanding document names).

Full-text indexes on criteria, terms and sections. Each table starts with its own letter (criteria, guidelines, sections,
terms), so typing it in Open Table reaches it. The version of each criterion is not in the book; it is WCAG's own
record (WCAG 2.1 added 17 criteria to 2.0's 61, and 2.2 added 9), kept in lAdded21 and lAdded22 below.

WHERE. The book's wcag_in_a_book.md: in a folder named on the command line, the wcag_in_a_book environment variable, or
wcag_in_a_book at a drive's root (Jamal's project folder). With none, the database is kept as it is.

    scripts\makeWCAG [folder] [--due]

--due returns at once when the database is newer than this script, kbCore and the book. Log:
logs\DbDo-makeWCAG-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import os, re, sys, traceback

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

# KBCORE FIRST (29 November 2026): kbCore puts the kit's exec\Python on the path, where bestMarkdown lives. Imported the
# other way round, the first build stopped with exit code 1 before its log was open.
import kbCore
import bestMarkdown

sBook = "wcag_in_a_book.md"
lAdded21 = ["1.3.4", "1.3.5", "1.3.6", "1.4.10", "1.4.11", "1.4.12", "1.4.13", "2.1.4", "2.2.6", "2.3.3", "2.5.1", "2.5.2", "2.5.3",
            "2.5.4", "2.5.5", "2.5.6", "4.1.3"]
lAdded22 = ["2.4.11", "2.4.12", "2.4.13", "2.5.7", "2.5.8", "3.2.6", "3.3.7", "3.3.8", "3.3.9"]
dLevels = {"A": "The lowest level: content must meet these, or some people cannot use it at all.",
           "AA": "The middle level, which most laws and policies require along with Level A.",
           "AAA": "The highest level; W3C does not recommend requiring it for whole sites, since some content cannot meet it."}
dVersions = {"2.0": "In WCAG from the first, 2008.", "2.1": "Added by WCAG 2.1, 2018.", "2.2": "Added by WCAG 2.2, 2023."}
lsSamples = ["\"keyboard trap\"", "contrast", "NEAR(focus visible, 5)", "captions OR subtitles", "\"target size\""]
dTypes = {"number": "TEXTLINE", "name": "TEXTLINE", "level": "TEXTLINE", "version": "TEXTLINE", "guideline": "TEXTLINE", "principle": "TEXTLINE",
          "criterion": "TEXTMARKDOWN", "goal": "TEXTLINE", "what_to_do": "TEXTLINE", "why": "TEXTLINE", "understanding": "TEXTMARKDOWN",
          "plain_text": "TEXTMEMO", "words": "INTEGER", "seq": "INTEGER", "text": "TEXTMARKDOWN", "criteria": "INTEGER", "term": "TEXTLINE",
          "definition": "TEXTMEMO", "title": "TEXTLINE", "part": "TEXTLINE", "body": "TEXTMARKDOWN"}


def sourceFiles(sFolder):
    sPath = os.path.join(sFolder, sBook)
    return [sPath] if os.path.isfile(sPath) else []


def localLinks(sMarkdown):
    """A link to a place in the book, such as [Info and Relationships](#131-info-and-relationships), as its words, since
    a record has no book around it; links to the web are kept."""
    return re.sub(r"\[([^\]]+)\]\(#[^)]*\)", r"\1", sMarkdown)


def shifted(sMarkdown, iBy):
    """Headings raised iBy levels, so a record's own sections start at level two."""
    return re.sub(r"(?m)^(#{%d,6}) " % (iBy + 2), lambda o: "#" * (len(o.group(1)) - iBy) + " ", sMarkdown)


def tidyBody(sMarkdown, iBy):
    return re.sub(r"\n{3,}", "\n\n", shifted(localLinks(sMarkdown), iBy)).strip()


def briefOf(sBrief):
    """The In brief section's goal, what to do and why it matters."""
    dBrief = {}
    for sLabel, sKey in (("Goal", "goal"), ("What to do", "what_to_do"), ("Why it's important", "why")):
        oMatch = re.search(r"\*\*%s\*\*\s*\n:\s*(.+)" % re.escape(sLabel), sBrief)
        dBrief[sKey] = oMatch.group(1).strip() if oMatch else None
    return dBrief


def parseBook(sText, oKb):
    """The book as principles, guidelines, criteria, chapters and terms."""
    sText = sText.replace("\r\n", "\n")
    lsLines = sText.split("\n")
    iPartOne = next(i for i, s in enumerate(lsLines) if s.startswith("## Part One"))
    iPartTwo = next(i for i, s in enumerate(lsLines) if s.startswith("## Part Two"))
    iGlossary = next(i for i, s in enumerate(lsLines) if s.startswith("## Appendix") and "Glossary" in s)
    lChapters, lGuidelines, lCriteria, lTerms = [], [], [], []

    # FRONT MATTER: each level-two section after the title page, as a chapter.
    iFront = next(i for i, s in enumerate(lsLines) if s.startswith("## Attribution"))
    lStarts = [i for i in range(iFront, iPartOne) if lsLines[i].startswith("## ")] + [iPartOne]
    for iStart, iEnd in zip(lStarts, lStarts[1:]):
        lChapters.append({"title": lsLines[iStart][3:].strip(), "part": "front matter", "body": tidyBody("\n".join(lsLines[iStart + 1:iEnd]), 1)})

    # PART ONE: principles (##), guidelines (###), criteria (####) and their Understanding sections (#####).
    sPrinciple, dGuideline, dCriterion = "", None, None
    dPrinciples = {}
    iLine = iPartOne + 1
    lBlock = []

    def closeCriterion():
        if dCriterion is None: return
        sAll = "\n".join(lBlock)
        oBrief = re.search(r"(?m)^##### In brief\s*$", sAll)
        sOwn = sAll[:oBrief.start()] if oBrief else sAll
        sRest = sAll[oBrief.end():] if oBrief else ""
        oNext = re.search(r"(?m)^##### ", sRest)
        sBrief = sRest[:oNext.start()] if oNext else sRest
        sUnderstanding = sRest[oNext.start():] if oNext else ""
        oUrl = re.search(r"\[Understanding [\d.]+\]\((https://[^)]+)\)", sOwn)
        sOwn = re.sub(r"(?m)^\*Source:.*\*\s*$", "", sOwn)
        dCriterion.update(briefOf(sBrief))
        dCriterion["url"] = oUrl.group(1) if oUrl else None
        dCriterion["criterion"] = tidyBody(sOwn, 3)
        dCriterion["understanding"] = tidyBody(sUnderstanding, 3)
        sPlain = bestMarkdown.plainWords(dCriterion["criterion"] + "\n\n" + dCriterion["understanding"])
        dCriterion["plain_text"] = sPlain
        dCriterion["words"] = len(sPlain.split())
        lCriteria.append(dict(dCriterion))

    while iLine < iPartTwo:
        sLine = lsLines[iLine]
        oPrinciple = re.match(r"## Principle (\d): (.+)", sLine)
        oGuideline = re.match(r"### Guideline (\d\.\d+): (.+)", sLine)
        oCriterion = re.match(r"#### (\d\.\d+\.\d+) (.+?) \(Level (A{1,3})\)\s*$", sLine)
        if oPrinciple or oGuideline or oCriterion:
            closeCriterion(); dCriterion = None; lBlock = []
        if oPrinciple:
            sPrinciple = oPrinciple.group(2).strip()
            iNext = iLine + 1
            lsWords = []
            while not lsLines[iNext].startswith("### "):
                if lsLines[iNext].strip() and not lsLines[iNext].startswith("*["): lsWords.append(lsLines[iNext].strip())
                iNext += 1
            dPrinciples[sPrinciple] = " ".join(lsWords)
        elif oGuideline:
            iNext = iLine + 1
            lsWords = []
            while not lsLines[iNext].startswith("#### "):
                if lsLines[iNext].strip() and not lsLines[iNext].startswith("*["): lsWords.append(lsLines[iNext].strip())
                iNext += 1
            dGuideline = {"number": oGuideline.group(1), "name": oGuideline.group(2).strip(), "principle": sPrinciple,
                          "text": " ".join(lsWords), "url": "https://www.w3.org/TR/WCAG22/#guideline" + oGuideline.group(1).replace(".", "")}
            lGuidelines.append(dGuideline)
        elif oCriterion:
            sNumber = oCriterion.group(1)
            dCriterion = {"seq": len(lCriteria) + 1, "number": sNumber, "name": oCriterion.group(2).strip(), "level": oCriterion.group(3),
                          "version": "2.2" if sNumber in lAdded22 else ("2.1" if sNumber in lAdded21 else "2.0"),
                          "guideline": "%s %s" % (dGuideline["number"], dGuideline["name"]), "principle": sPrinciple,
                          "tags": "obsolete" if "obsolete" in oCriterion.group(2).lower() else None}
        elif dCriterion is not None:
            lBlock.append(sLine)
        iLine += 1
    closeCriterion()

    # PART TWO: each level-three section, as a chapter.
    lStarts = [i for i in range(iPartTwo, iGlossary) if lsLines[i].startswith("### ")] + [iGlossary]
    for iStart, iEnd in zip(lStarts, lStarts[1:]):
        lChapters.append({"title": lsLines[iStart][4:].strip(), "part": "Part Two", "body": tidyBody("\n".join(lsLines[iStart + 1:iEnd]), 1)})

    # GLOSSARY: **term** then a definition line starting ": ".
    lsGloss = lsLines[iGlossary + 1:]
    for iAt, sLine in enumerate(lsGloss):
        oTerm = re.match(r"\*\*(.+?)\*\*\s*$", sLine)
        if not oTerm: continue
        sDefinition = ""
        for sNext in lsGloss[iAt + 1:iAt + 4]:
            if sNext.startswith(": "):
                sDefinition = sNext[2:].strip(); break
        if sDefinition: lTerms.append({"term": oTerm.group(1).strip(), "definition": re.sub(r" +([,.;:)])", r"\1", sDefinition)})

    for dChapter in lChapters:
        sPlain = bestMarkdown.plainWords(dChapter["body"])
        dChapter["plain_text"] = sPlain
        dChapter["words"] = len(sPlain.split())
    oKb.log("PARSED %s, %s, %s, %s, %s" % (kbCore.plural(len(dPrinciples), "principle"), kbCore.plural(len(lGuidelines), "guideline"),
            kbCore.plural(len(lCriteria), "criterion", "criteria"), kbCore.plural(len(lChapters), "section"), kbCore.plural(len(lTerms), "glossary term")))
    return dPrinciples, lGuidelines, lCriteria, lChapters, lTerms


def termRule(sTerm):
    """A glossary term as it may appear in a criterion's words: whole words, case-blind, plural or not."""
    sBody = re.escape(sTerm).replace("\\ ", r"\s+")
    return re.compile(r"(?i)(?<![\w-])" + sBody + r"(?:s|es)?(?![\w-])")


def insert(oDb, sTable, dRow, lsFields):
    lsUsed = [s for s in lsFields if s in dRow]
    oDb.execute('INSERT INTO "%s" (%s) VALUES (%s)' % (sTable, ", ".join('"%s"' % s for s in lsUsed), ", ".join("?" * len(lsUsed))), [dRow[s] for s in lsUsed])


def build(oKb, sFolder):
    sPath = os.path.join(sFolder, sBook)
    with open(sPath, encoding="utf-8-sig") as fBook: sText = fBook.read()
    oKb.log("BOOK %s, %s characters" % (sPath, "{:,}".format(len(sText))))
    dPrinciples, lGuidelines, lCriteria, lChapters, lTerms = parseBook(sText, oKb)
    lChapters = asKnowledgeBase(lChapters, oKb)
    if len(lCriteria) != 87 or len(lGuidelines) != 13:
        raise RuntimeError("expected 87 criteria and 13 guidelines, found %d and %d; the book's headings may have changed" % (len(lCriteria), len(lGuidelines)))
    lsMissing = [d["number"] for d in lCriteria if not (d.get("goal") and d.get("url"))]
    if lsMissing: oKb.log("CHECK criteria without an In brief goal or an Understanding url: " + ", ".join(lsMissing))

    oDb = oKb.newDatabase()
    lsCriteria = ["seq", "number", "name", "level", "version", "guideline", "principle", "criterion", "goal", "what_to_do", "why", "understanding", "words", "plain_text"]
    oKb.table(oDb, "criteria", "criterion_id", lsCriteria, ["number", "name", "level"], ["number"], dTypes, ["level", "version", "guideline"])
    oKb.table(oDb, "guidelines", "guideline_id", ["number", "name", "principle", "text", "criteria"], ["number", "name"], ["number"], dTypes, ["principle"])
    oKb.table(oDb, "terms", "term_id", ["term", "definition", "criteria"], ["term"], ["term"], dTypes)
    oKb.table(oDb, "sections", "section_id", ["seq", "title", "part", "body", "words", "plain_text"], ["title"], ["title"], dTypes, ["part"])
    for dRow in lCriteria: insert(oDb, "criteria", dRow, lsCriteria + ["tags", "url"])
    for iSeq, dRow in enumerate(lChapters, 1):
        dRow["seq"] = iSeq
        insert(oDb, "sections", dRow, ["seq", "title", "part", "body", "words", "plain_text"])

    # LINKS. part_of: each criterion to its guideline. uses_term: a glossary term in the criterion's own words, the
    # longest terms first, so "keyboard interface" is not also taken for a shorter term inside it. refers_to: another
    # criterion named in the Understanding document, as "Success Criterion 1.4.3" or "1.4.3 Contrast".
    dCriteriaByNumber = {d["number"]: d for d in lCriteria}
    iUses, iRefers = 0, 0
    for dGuideline in lGuidelines:
        lsIn = [d for d in lCriteria if d["guideline"].split(" ")[0] == dGuideline["number"]]
        dGuideline["criteria"] = len(lsIn)
        insert(oDb, "guidelines", dGuideline, ["number", "name", "principle", "text", "criteria", "url"])
        for d in lsIn:
            oDb.execute("INSERT INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES ('criteria', ?, 'part_of', 'guidelines', ?)", (d["number"], dGuideline["number"]))
    lRules = sorted(((dTerm["term"], termRule(dTerm["term"])) for dTerm in lTerms), key=lambda t: -len(t[0]))
    dTermCounts = {}
    for d in lCriteria:
        sOwn = bestMarkdown.plainWords(d["criterion"])
        for sTerm, oRule in lRules:
            if oRule.search(sOwn):
                sOwn = oRule.sub(" ", sOwn)
                oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES ('criteria', ?, 'uses_term', 'terms', ?)", (d["number"], sTerm))
                dTermCounts[sTerm] = dTermCounts.get(sTerm, 0) + 1; iUses += 1
        setNamed = set(re.findall(r"(?<![\d.])(\d\.\d{1,2}\.\d{1,2})(?![\d.])", d["understanding"] or "")) - {d["number"]}
        for sOther in sorted(setNamed):
            if sOther not in dCriteriaByNumber: continue
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES ('criteria', ?, 'refers_to', 'criteria', ?)", (d["number"], sOther))
            iRefers += 1
    for dTerm in lTerms:
        dTerm["criteria"] = dTermCounts.get(dTerm["term"], 0)
        insert(oDb, "terms", dTerm, ["term", "definition", "criteria"])
    oKb.log("LINKS %s part_of, %s uses_term, %s refers_to; %s used by no criterion's own words"
            % (len(lCriteria), iUses, iRefers, kbCore.plural(sum(1 for t in lTerms if not t["criteria"]), "glossary term")))

    # PICK LISTS, each with WCAG's own words for its values: the principles' statements, the levels and the versions.
    sSource = os.path.splitext(os.path.basename(oKb.sScript))[0]
    for sTbl in ("criteria", "guidelines"):
        for iOrdinal, (sName, sWords) in enumerate(sorted(dPrinciples.items()), 1):
            oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, ?, 'principle', ?, ?, ?)", (sSource, sTbl, sName, iOrdinal, sWords))
    for iOrdinal, (sLevel, sWords) in enumerate(sorted(dLevels.items()), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, 'criteria', 'level', ?, ?, ?)", (sSource, sLevel, iOrdinal, sWords))
    for iOrdinal, (sVersion, sWords) in enumerate(sorted(dVersions.items()), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, 'criteria', 'version', ?, ?, ?)", (sSource, sVersion, iOrdinal, sWords))
    for iOrdinal, (sPart, sWords) in enumerate([("beyond WCAG", "The W3C accessibility work around WCAG: ARIA, ATAG, UAAG, ACT, the contrast formulas, WCAG2ICT, laws and conformance."),
                                                ("overview", "How WCAG 2.2 is organized: principles, guidelines and success criteria.")], 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, 'sections', 'part', ?, ?, ?)", (sSource, sPart, iOrdinal, sWords))
    for iOrdinal, (sKind, sWords) in enumerate([("part_of", "The criterion (subject) belongs to the guideline (object)."),
                                                ("refers_to", "The criterion's Understanding document (subject) names the other criterion (object)."),
                                                ("uses_term", "The criterion's own words (subject) use the glossary term (object), whose definition applies.")], 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, 'maps', 'kind', ?, ?, ?)", (sSource, sKind, iOrdinal, sWords))

    oKb.describe(oDb, {
        ("*", ""): "WCAG 2.2 in a database: each success criterion with its W3C Understanding document, the guidelines, the glossary and sections on the W3C accessibility work around WCAG, searched by full text. Compiled by Jamal Mazrui. W3C text Copyright 2023-2026 World Wide Web Consortium, reproduced under the W3C Document License.",
        ("criteria", ""): "The 87 WCAG 2.2 success criteria, one a row, in WCAG's order; maps links each to its guideline, the glossary terms in its words, and the criteria its Understanding document names.",
        ("criteria", "seq"): "The criterion's place in WCAG's own order, so 1.4.10 comes after 1.4.9.",
        ("criteria", "number"): "The criterion's number: principle, guideline and criterion, such as 2.4.7.",
        ("criteria", "name"): "The criterion's short name, such as Focus Visible.",
        ("criteria", "level"): "The conformance level: A, AA or AAA. F4 says what each means.",
        ("criteria", "version"): "The WCAG version that added the criterion: 2.0, 2.1 or 2.2. A filter on 2.2 finds what is new.",
        ("criteria", "guideline"): "The guideline the criterion is under, by number and name.",
        ("criteria", "principle"): "The principle the criterion is under: Perceivable, Operable, Understandable or Robust.",
        ("criteria", "criterion"): "The success criterion's own words, the normative requirement.",
        ("criteria", "goal"): "In brief: what the criterion is for.",
        ("criteria", "what_to_do"): "In brief: what an author does to meet it.",
        ("criteria", "why"): "In brief: who it helps, and how.",
        ("criteria", "understanding"): "The W3C Understanding document: intent, benefits, examples and resources. Control+Shift+H shows it as a web page.",
        ("criteria", "words"): "How many words the criterion and its Understanding document hold.",
        ("criteria", "plain_text"): "The criterion and its Understanding document as words alone, which the full-text index reads.",
        ("criteria", "tags"): "obsolete for 4.1.1 Parsing, removed in WCAG 2.2 and kept for reports against 2.0 or 2.1.",
        ("criteria", "url"): "The Understanding document at W3C.",
        ("guidelines", ""): "The 13 WCAG 2.2 guidelines, one a row; Shift+W on one says its criteria.",
        ("guidelines", "number"): "The guideline's number, such as 1.4.",
        ("guidelines", "name"): "The guideline's name, such as Distinguishable.",
        ("guidelines", "principle"): "The principle the guideline is under.",
        ("guidelines", "text"): "The guideline's own words.",
        ("guidelines", "criteria"): "How many success criteria the guideline holds.",
        ("guidelines", "url"): "The guideline in the WCAG 2.2 Recommendation at W3C.",
        ("terms", ""): "The WCAG 2.2 glossary, one term a row; where a criterion uses a defined term, the definition applies, and Shift+W says which criteria use it.",
        ("terms", "term"): "The term WCAG defines.",
        ("terms", "definition"): "WCAG's definition, with its notes and examples.",
        ("terms", "criteria"): "How many criteria use the term in their own words.",
        ("sections", ""): "How WCAG is organized, and the W3C accessibility work around it, one section a row.",
        ("sections", "seq"): "The section's place in the knowledge base.",
        ("sections", "title"): "The section's title.",
        ("sections", "part"): "What the section covers: overview, or beyond WCAG.",
        ("sections", "body"): "The section, as Markdown. Control+Shift+H shows it as a web page.",
        ("sections", "words"): "How many words the section holds.",
        ("sections", "plain_text"): "The section as words alone, which the full-text index reads."})
    oKb.index(oDb, "criteria", "criterion_id", ["number", "name", "criterion", "goal", "what_to_do", "why", "plain_text", "tags"],
              "bm25(5.0, 10.0, 5.0, 3.0, 3.0, 3.0, 1.0, 1.0)", lsSamples, ["number", "name"])
    oKb.index(oDb, "terms", "term_id", ["term", "definition"], "bm25(10.0, 1.0)", ["focus", "\"keyboard interface\""], ["term"])
    oKb.index(oDb, "sections", "section_id", ["title", "plain_text"], "bm25(10.0, 1.0)", ["ARIA", "contrast"], ["title"])
    iWords = sum(d["words"] for d in lCriteria) + sum(d["words"] for d in lChapters)
    return oKb.finish(oDb, "%s, %s, %s, %s; %s words" % (kbCore.plural(len(lCriteria), "criterion", "criteria"), kbCore.plural(len(lGuidelines), "guideline"),
                      kbCore.plural(len(lTerms), "glossary term"), kbCore.plural(len(lChapters), "section"), "{:,}".format(iWords)))


# WCAG IN A DATABASE, NOT A BOOK (29 November 2026, Jamal: "Although that was the name of the book version and the repo, in
# DbDo, I just want to refer to WCAG.db -- WCAG in a database or knowledgebase"). The source is still the book's Markdown,
# but what DbDo shows names no book: the sections about the book itself (its attribution, preface and project page) are
# left out, since the database's own description carries the W3C license; the parts are named for what they hold; and a
# sentence that says "this book" says "this knowledge base".
lsBookOnlySections = ["About", "Attribution and License", "Preface"]
dPartNames = {"front matter": "overview", "Part Two": "beyond WCAG"}


def asKnowledgeBase(lChapters, oKb):
    lKept = []
    for dChapter in lChapters:
        if dChapter["title"] in lsBookOnlySections:
            oKb.log("SECTION left out, it is about the book: %s" % dChapter["title"])
            continue
        dChapter["part"] = dPartNames.get(dChapter["part"], dChapter["part"])
        dChapter["body"] = re.sub(r"\bThis book\b", "This knowledge base", re.sub(r"\bthis book\b", "this knowledge base", dChapter["body"]))
        lKept.append(dChapter)
    oKb.log("SECTIONS kept: %d of %d" % (len(lKept), len(lChapters)))
    return lKept


def main(lsArgs):
    oKb = kbCore.Builder("WCAG", "wcag_in_a_book", __file__)
    sFolder = oKb.sourceFolder(lsArgs, sourceFiles)
    if not sFolder:
        # NOT AN ERROR (29 November 2026). WCAG.db ships built, so a computer without its source simply keeps it; the old
        # line named the source folder as though something were wrong. The log of the build says which folders were tried.
        print("WCAG.db is kept as it ships; its source is not on this computer.")
        return 0
    if "--due" in lsArgs and not oKb.isDue():
        print("WCAG.db is current.")
        return 0
    oKb.startLog()
    oKb.log("SOURCE %s" % sFolder)
    try:
        return build(oKb, sFolder)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("WCAG.db was not built: %s" % oError)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
