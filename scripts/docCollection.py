r"""docCollection.py -- a database of a collection of publications, one a record, each with its best Markdown.

WHY (28 November 2026). Jamal keeps several collections of free publications, each a GitHub repository where a
publication is kept as published -- a PDF, a Word document, an EPUB -- and as an .htm made from it by Word or Pandoc,
all named by its title. DbDo makes each one a database: Browse HTML (Control+Shift+H) reads a
publication with its headings and lists, Control+Shift+U opens it as published, and one full-text search reaches every
word of the collection. DisabilityEmployment is built with this module and ships with DbDo; a builder names its
collection, its folder and its sample searches, and this does the rest.

THE BEST MARKDOWN, NOT THE FIRST (28 November 2026, Jamal: "put the best markdown in the textmarkdown field, whether you
get it from a pdf, docx, or .htm file ... preserve structure but not visual frills"). The first builds read only the
.htm, and the .htm proved the weakest copy of many publications: Word's reading of a PDF drops text boxes and the pages
after them, and its filtered web page turns a bulleted list into lines that start with a Symbol-font dot. Now every copy
of a publication goes to the kit's bestMarkdown, which converts each, takes out the frills, measures what each kept --
its words, headings, lists and tables, and its defects -- and keeps the best. Its reasons go to the log, a line a
publication, so a doubtful choice can be checked. Converted copies are cached under %LOCALAPPDATA%\DbDo\cache, so a
rebuild converts only what changed; Word documents (.doc) need Word, by the kit's own route, and are passed over, and
said so, where it is absent.

THE TITLE AND THE AUTHOR. A file's name is its title, as each collection's ReadMe says -- except a name that is not a
title (no space in it, or a scan's or download's code, such as pg37134-images), where the .htm's own title is used, if
it has one. A title ending ", by <name>" gives the author: "Common Sense, by Thomas Paine" is Common Sense by Thomas
Paine. Word's lock files (~$...) and the ReadMe are not publications.

    pubs    one row a publication: title, author, headings, words, body (Markdown), plain_text (the words alone, for
            the index), tags (the federal agencies its text names, by short name, one a line), url (the publication as
            published, from the collection's public GitHub repository when the file is committed there, else on this
            computer)

The index, pubs_fts, is over title, author, tags and plain_text; a title counts ten, an author five, an agency three,
the text one.

ONE RECORD A WORK; LINKS BETWEEN EDITIONS (29 November 2026, Jamal: "avoiding redundancy, maximizing the value of the set
of tables and their relationships (via mappings)"). A publication downloaded twice keeps two file names -- the Job
Accommodation Network adds a code, so "Employees with Lyme Disease" came back as "Employees with Lyme Diseased" -- and
both were kept as records. Now a publication whose text is the same as one already kept (nine tenths of its five-word
runs found there, at much the same length) is left out as a repeat, and the log names both. A publication that shares
half or more of its text with another, without being the same -- a newer edition, or a part printed on its own -- is
kept, and maps links the two with the kind shares_text_with, so either leads to the other.

A COLLECTION'S OWN ADDITIONS. A builder's dSpec may give fnKind(title, text), which sorts each publication into a
kind kept in a kind column after author, and fnExtend(oKb, oDb), which adds tables and maps of its own once pubs is
filled; DisabilityEmployment adds its conditions this way.
"""

import os, re, subprocess, sys, tempfile, urllib.parse

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore
import bestMarkdown
import conversion

dTypes = {"title": "TEXTLINE", "author": "TEXTLINE", "headings": "INTEGER", "words": "INTEGER", "body": "TEXTMARKDOWN", "plain_text": "TEXTMEMO"}
# The copy a person opens with Control+Shift+U: the publication as published, best first.
lsPublished = ["pdf", "docx", "doc", "epub"]

# The agencies a publication may name, as its text spells them; tags are the short names people use.
dAgencies = {"Consumer Financial Protection Bureau": "CFPB", "consumerfinance.gov": "CFPB", "Federal Trade Commission": "FTC",
             "Food and Drug Administration": "FDA", "Federal Deposit Insurance Corporation": "FDIC", "Department of Agriculture": "USDA",
             "Department of Labor": "Labor", "Environmental Protection Agency": "EPA", "Office of Personnel Management": "OPM",
             "National Institutes of Health": "NIH", "Department of Health and Human Services": "HHS", "Social Security Administration": "SSA",
             "Department of Veterans Affairs": "VA", "Federal Reserve": "Federal Reserve", "Department of Housing and Urban Development": "HUD",
             "Forest Service": "Forest Service", "National Park Service": "National Park Service", "General Services Administration": "GSA",
             "Centers for Disease Control": "CDC", "Department of Education": "Education", "Federal Emergency Management Agency": "FEMA",
             "Internal Revenue Service": "IRS", "Consumer Product Safety Commission": "CPSC", "Federal Communications Commission": "FCC",
             "Department of Energy": "Energy", "Securities and Exchange Commission": "SEC", "Department of Justice": "Justice",
             "Equal Employment Opportunity Commission": "EEOC", "National Council on Disability": "NCD",
             "Office of Disability Employment Policy": "ODEP", "Rehabilitation Services Administration": "RSA"}


nSameText, nSharedText = 0.9, 0.5   # of the shorter's five-word runs found in the other


def textPrint(sPlain):
    """A sample of a text's five-word runs, an eighth of them chosen by their hash, so two texts compare fast."""
    import zlib
    lsWords = re.findall(r"[a-z0-9]+", (sPlain or "").lower())
    setRuns = {" ".join(lsWords[i:i + 5]) for i in range(max(0, len(lsWords) - 4))}
    return {s for s in setRuns if zlib.crc32(s.encode()) % 8 == 0}


def sharedShare(setA, setB):
    """How much of the shorter text's sample is in the other's."""
    if not setA or not setB: return 0.0
    return len(setA & setB) / float(min(len(setA), len(setB)))


def cacheFolder():
    return os.path.join(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir(), "DbDo", "cache", "bestMarkdown")


def isCached(sPath):
    """True when bestMarkdown's cache already holds this file's Markdown or its failure."""
    try:
        sCache = bestMarkdown.cachePath(cacheFolder(), sPath)
        return os.path.isfile(sCache + ".md") or os.path.isfile(sCache + ".fail")
    except Exception:
        return False


def isPublication(sName):
    sLower = sName.lower()
    sStem, sExt = os.path.splitext(sLower)
    # A LICENSE IS NOT A PUBLICATION (29 November 2026): AccessICT keeps its license.htm beside the documents, as the ReadMe is.
    return (sExt.lstrip(".") in bestMarkdown.lsCandidateTypes + ["html"] and not sStem.startswith("readme") and sStem != "license"
            and not sName.startswith("~$"))


def sourceFiles(sFolder):
    """Every file of every publication at the top of the folder: not the ReadMe, not a Word lock file."""
    try: lsNames = os.listdir(sFolder)
    except OSError: return []
    return [os.path.join(sFolder, s) for s in sorted(lsNames, key=str.lower) if isPublication(s) and os.path.isfile(os.path.join(sFolder, s))]


def publications(lsFiles):
    """[(stem path, [its files])], in order by name; one publication's files share its name, told apart from another's
    without regard to case or doubled spaces ("Flow  Chart.doc" and "Flow Chart.htm" are one publication)."""
    dGroups = {}
    for sPath in lsFiles: dGroups.setdefault(re.sub(r"\s+", " ", os.path.splitext(sPath)[0]).strip().lower(), []).append(sPath)
    lOut = []
    for sKey in sorted(dGroups):
        lsGroup = sorted(dGroups[sKey], key=lambda s: bestMarkdown.lsCandidateTypes.index(conversion.typeOf(s)) if conversion.typeOf(s) in bestMarkdown.lsCandidateTypes else 99)
        lOut.append((os.path.splitext(lsGroup[0])[0], lsGroup))
    return lOut


def isCode(sName):
    """A file name that is not a title: a download's number of five digits or more (pg37134-images), a scanner's code
    such as H - DDHDDHWPMRR, a word in small letters (rhetoric), or words run together (Complextoclearnew). A capitalized
    word of ordinary length is a title (Accessibility, Lupus), and so is a year (28 November 2026: "Disability Equality
    Index 2023 Report" was taken for a code, since any four digits were)."""
    return bool(re.search(r"\d{5,}", sName) or re.match(r"^[A-Z] - [A-Z]{6,}(\.PDF)?$", sName, re.I)
                or re.fullmatch(r"[a-z][a-z0-9_]*", sName) or re.fullmatch(r"[A-Za-z]{15,}", sName))


def stemTitle(sStem):
    """The file's name as a title: doubled spaces single, a trailing .pdf gone, and a name whose words are joined by
    hyphens (FAQ-About-Disability-Disclosure-under-the-ADA) given its spaces."""
    sName = re.sub(r"\s+", " ", os.path.basename(sStem)).strip()
    sName = re.sub(r"\.pdf$", "", sName, flags=re.I).strip()
    # A SAVED COPY'S LEFTOVERS (14 December 2026, OpenGov): a PDF printed from Word, PowerPoint, Notepad or a layout program
    # keeps the source's own extension and window title in its name -- "2009annualfoiarpt.doc", "Rose Lecture MIT final
    # rev2 (Compatibility Mode)", "challenge-dot-gov.txt - Notepad" -- none of which is part of the title.
    for _ in range(2):
        sName = re.sub(r"(?i)\s*\((compatibility mode|read-only)\)$", "", sName).strip()
        sName = re.sub(r"(?i)\s+-\s+notepad$", "", sName).strip()
        sName = re.sub(r"(?i)\.(docx?|docm|pptx?|xlsx?|txt|htm|indd|qxd|qxp|pub|wpd|rtf|key|book|indb|tex|fm|p65)$", "", sName).strip()
    if " " not in sName and sName.count("-") >= 2: sName = sName.replace("-", " ")
    # UNDERSCORES TOO (29 November 2026): AccessICT's Alexa_Help_Compendium is the title Alexa Help Compendium.
    if " " not in sName and "_" in sName: sName = sName.replace("_", " ").strip()
    return sName


def titleOf(sStem, lsFiles):
    """The file's name, unless it is not a title; then the .htm's own title, if that is one. The file's name otherwise:
    a title is never guessed from the text (28 November 2026: three files of one collection name no title anywhere)."""
    sName = stemTitle(sStem)
    if not isCode(sName): return sName
    for sPath in lsFiles:
        if conversion.typeOf(sPath) != "htm": continue
        oTitle = re.search(r"(?is)<title>(.*?)</title>", bestMarkdown.pageText(sPath))
        sTitle = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", oTitle.group(1))).strip() if oTitle else ""
        if len(sTitle) >= 4 and not isCode(sTitle) and not re.search(r"(?i)\.(pdf|docx?)$", sTitle): return sTitle
    return sName


def splitAuthor(sTitle):
    """"Common Sense, by Thomas Paine" -> ("Common Sense", "Thomas Paine")."""
    oMatch = re.match(r"^(.*?),\s+by\s+(.+)$", sTitle)
    return (oMatch.group(1).strip(), oMatch.group(2).strip()) if oMatch else (sTitle, "")


def publicBase(sFolder, fnLog):
    """A SHARED .db OPENS ITS PUBLICATIONS ANYWHERE (28 November 2026, Jamal: a .db must be "a self contained package").
    A file:/// address names a file on one computer, so a copy given to someone else would open nothing. When the
    collection's folder is a clone of a GitHub repository, a file that git says is committed there is opened from the
    repository's public download address instead, the form each collection's ReadMe links. Answers (address base, set
    of committed names), or ("", empty set) when the folder is not such a clone."""
    try:
        sRemote = subprocess.run(["git", "-C", sFolder, "config", "--get", "remote.origin.url"], capture_output=True, text=True, timeout=30).stdout.strip()
        oMatch = re.match(r"^(?:https?://|git@)github\.com[/:]([^/]+)/([^/]+?)(?:\.git)?/?$", sRemote, re.I)
        if not oMatch: return "", set()
        sBranch = subprocess.run(["git", "-C", sFolder, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True, timeout=30).stdout.strip() or "master"
        setTracked = set(subprocess.run(["git", "-C", sFolder, "ls-files"], capture_output=True, text=True, timeout=60).stdout.splitlines())
        sBase = "https://github.com/%s/%s/raw/%s/" % (oMatch.group(1), oMatch.group(2), sBranch)
        fnLog("PUBLIC %s: %s, %s committed" % (sFolder, sBase, kbCore.plural(len(setTracked), "file")))
        return sBase, setTracked
    except Exception as oError:
        fnLog("PUBLIC %s: no public address (%s); publications open from this computer" % (sFolder, oError))
        return "", set()


def published(lsFiles):
    """The publication as published: its PDF, Word document or EPUB, the first there is."""
    for sType in lsPublished:
        for sPath in lsFiles:
            if conversion.typeOf(sPath) == sType: return sPath
    return ""


def build(oKb, dSpec, sDescriptor="publications"):
    """The database of oKb's collection; dSpec gives its about sentence and sample searches. Answers the exit code."""
    lPubs = publications(oKb.lsSources)
    oKb.say("%s: choosing the best Markdown of %s." % (oKb.sName, kbCore.plural(len(lPubs), "publication")))
    oKb.log("bestMarkdown %s, %s; cache %s" % (bestMarkdown.sVersion, bestMarkdown.__file__, cacheFolder()))
    bestMarkdown.prepare(oKb.log)
    sPandoc = bestMarkdown.pandocPath()
    if not sPandoc:
        oKb.say("Pandoc was not found, so %s.db was not built. The kit's installPandoc puts it on this computer." % oKb.sName)
        return 1
    oKb.log("pandoc %s; Word by COM: %s" % (sPandoc, "present" if conversion.engineAvailable("officecom") else "absent, so .doc files are passed over"))
    oDb = oKb.newDatabase()
    fnKind = dSpec.get("fnKind")
    lsFields = ["title", "author"] + (["kind"] if fnKind else []) + ["headings", "words", "body", "plain_text"]
    oKb.table(oDb, "pubs", "pub_id", lsFields, ["title", "author"], ["title", "author"], dict(dTypes, kind="TEXTLINE"))
    lKept = []   # (pub_id, title, words, text sample), for repeats and shared text
    lCandidates = []   # each publication read, before it is kept or left out
    iWords, iFlat, iRepeats, iEmpty, dAgencyCounts, dFrom = 0, 0, 0, 0, {}, {}
    sBase, setTracked = publicBase(os.path.dirname(oKb.lsSources[0]), oKb.log)
    iPublic, iLocal, iNoLink = 0, 0, 0
    dCacheCounts = {"cached": 0, "converted": 0}
    for iPub, (sStem, lsFiles) in enumerate(lPubs, 1):
        sTitle, sAuthor = splitAuthor(titleOf(sStem, lsFiles))
        # A LARGE ONE IS NAMED FIRST (4 December 2026). AmericanCivics' 2010 CIA World Factbook, 1.8 million words, takes three
        # minutes to convert, and the build said nothing in that time, so it seemed to have frozen and was stopped. A
        # publication with a file over 5 MB is now named before its conversion starts.
        # ONLY WHAT IS REALLY CONVERTED IS ANNOUNCED (12 December 2026, Jamal: "I do not understand why the build script
        # seems to find the best Markdown for some dbs each time it runs, when some of those collections have not
        # changed"). bestMarkdown keeps each file's Markdown in %LOCALAPPDATA%\DbDo\cache\bestMarkdown -- outside every
        # project, so it is never pushed -- under a key of the file's path, size and time and the module's version, and
        # an unchanged file is never converted again. But this line said "converting" for every large file, cached or
        # not, which made a rebuild sound like a reconversion. It is now said only for a file the cache lacks, and the
        # log counts the files the cache answered.
        iLargest = max([os.path.getsize(s) for s in lsFiles if os.path.isfile(s) and not isCached(s)] or [0])
        if iLargest > 5 * 1024 * 1024: oKb.say("  %s: converting %s, %d MB; a large one can take a few minutes." % (oKb.sName, sTitle, iLargest // (1024 * 1024)))
        dBest = bestMarkdown.pick(lsFiles, fnLog=oKb.log, sCacheDir=cacheFolder(), sPandoc=sPandoc)
        for dOne in dBest.get("candidates", []): dCacheCounts["cached" if dOne.get("cached") else "converted"] += 1
        sBody = dBest["markdown"]
        sFrom = conversion.typeOf(dBest["path"]) if dBest["path"] else "none"
        dFrom[sFrom] = dFrom.get(sFrom, 0) + 1
        iHeadings = len(re.findall(r"(?m)^#{1,6} ", sBody))
        if not iHeadings: iFlat += 1
        if not sBody: iEmpty += 1
        sPlain = bestMarkdown.plainWords(sBody)
        # A COLLECTION'S OWN TAGS (3 December 2026, AliMazrui): a builder's dSpec may give dTags, the names to look for and
        # the tag each gives, in place of the federal agencies, with sTagsSentence saying what the tags are.
        lsAgencies = sorted({sShort for sAgency, sShort in dSpec.get("dTags", dAgencies).items() if sAgency.lower() in sPlain.lower()}, key=str.lower)
        iPubWords = len(sPlain.split())
        sMedia = published(lsFiles)
        sUrl = None
        if sMedia and sBase and os.path.basename(sMedia) in setTracked:
            sUrl = sBase + urllib.parse.quote(os.path.basename(sMedia))
            iPublic += 1
        elif sMedia:
            sUrl = kbCore.fileUrl(sMedia)
            iLocal += 1
        else:
            iNoLink += 1
        # The row waits until every publication is read: what text is shared boilerplate can be told only then.
        sKind = fnKind(sTitle, sPlain) if fnKind else None
        lCandidates.append({"stem": sStem, "title": sTitle, "words": iPubWords, "print": textPrint(sPlain), "agencies": lsAgencies,
                            "row": {"title": sTitle, "author": sAuthor or None, "kind": sKind, "headings": iHeadings, "words": iPubWords, "body": sBody or None,
                                    "plain_text": sPlain or None, "tags": "\n".join(lsAgencies) or None, "url": sUrl},
                            "log": "PUB %s%s: body from .%s; %s, %s, tags %s%s%s" % (sTitle, (" by " + sAuthor) if sAuthor else "", sFrom,
                                   kbCore.plural(iPubWords, "word"), kbCore.plural(iHeadings, "heading"), ", ".join(lsAgencies) or "none named",
                                   "" if sMedia else "; no PDF, Word document or EPUB, so no url", "; NO BODY: " + dBest["why"] if not sBody else "")})
        sName = stemTitle(sStem)
        if splitAuthor(sName)[0] != sTitle: lCandidates[-1]["log"] += "; titled from the page, since its file name is not a title"
        elif isCode(sName): lCandidates[-1]["log"] += "; KEPT FILE NAME: neither the file name nor the page gives a title, so renaming the file would help"
        oKb.heartbeat("  %d of %d publications ..." % (iPub, len(lPubs)), iPub % 25 == 0)
    oKb.log("CACHE %d files' Markdown came from the cache and %d were converted afresh" % (dCacheCounts["cached"], dCacheCounts["converted"]))
    oKb.say("  %s: %s from the cache, %s converted afresh." % (oKb.sName, kbCore.plural(dCacheCounts["cached"], "file"), kbCore.plural(dCacheCounts["converted"], "file")))
    # BOILERPLATE IS NOT SHARED TEXT. A series repeats its own paragraphs -- every Job Accommodation Network guide ends
    # with the same paragraphs on JAN and the ADA -- so two guides on different conditions shared half their text, and
    # the first build linked 1,937 pairs. A five-word run found in four or more publications is boilerplate, and is left
    # out of the comparison.
    dSeen = {}
    for d in lCandidates:
        for s in d["print"]: dSeen[s] = dSeen.get(s, 0) + 1
    setCommon = {s for s, n in dSeen.items() if n >= 4}
    oKb.log("BOILERPLATE %s of %s sampled five-word runs are in four or more publications, and are left out when texts are compared"
            % ("{:,}".format(len(setCommon)), "{:,}".format(len(dSeen))))
    lsInsert = lsFields + ["tags", "url"]
    # WHICH COPY STAYS (3 December 2026, AliMazrui): of two documents with the same text, the first in order stays. A
    # builder's dSpec may give fnFirst(title), a sort key, so the copy that belongs to a series is the one kept: Newsletter
    # 32 was left out as a repeat of the essay In the Shadow of Barack Obama, leaving a gap in the newsletters.
    if dSpec.get("fnFirst"): lCandidates.sort(key=lambda d: dSpec["fnFirst"](d["title"]))
    for d in lCandidates:
        setPrint = d["print"] - setCommon
        tSame = next((t for t in lKept if len(setPrint) >= 10 and sharedShare(setPrint, t[3]) >= nSameText and 0.8 <= (d["words"] + 1.0) / (t[2] + 1.0) <= 1.25), None)
        if tSame:
            iRepeats += 1
            oKb.log("REPEAT %s: its text is the same as %s, so this copy is left out" % (os.path.basename(d["stem"]), tSame[1]))
            # THE OTHER NAME IS KEPT (29 November 2026): AccessICT's Excel Accessibility for Windows is the same text as its
            # ... for Mac; the kept record's notes say so, so a person looking for either title finds it.
            if d["title"].lower() != tSame[1].lower():
                oDb.execute("UPDATE pubs SET notes = coalesce(notes || char(10), '') || ? WHERE pub_id = ?", ("Also saved as %s." % d["title"], tSame[0]))
            continue
        oCursor = oDb.execute("INSERT OR IGNORE INTO pubs (%s) VALUES (%s)" % (", ".join(lsInsert), ", ".join("?" * len(lsInsert))), [d["row"][s] for s in lsInsert])
        if not oCursor.rowcount:
            iRepeats += 1
            oKb.log("REPEAT %s: a publication of this title is already here, so this copy is left out" % os.path.basename(d["stem"]))
            continue
        lKept.append((oCursor.lastrowid, d["title"], d["words"], setPrint))
        for s in d["agencies"]: dAgencyCounts[s] = dAgencyCounts.get(s, 0) + 1
        iWords += d["words"]
        oKb.log(d["log"])
    iKept = len(lPubs) - iRepeats
    iShared = linkSharedText(oKb, oDb, lKept)
    if dSpec.get("lTopics"): addTopics(oKb, oDb, dSpec["lTopics"])
    if dSpec.get("fnExtend"): dSpec["fnExtend"](oKb, oDb)
    oKb.log("BODIES " + "; ".join("%s from .%s" % (kbCore.plural(n, "body", "bodies"), s) for s, n in sorted(dFrom.items(), key=lambda t: -t[1])))
    oKb.log(("TAGS " if dSpec.get("dTags") else "AGENCIES ") + ("; ".join("%s %d" % t for t in sorted(dAgencyCounts.items(), key=lambda t: -t[1])) or "none named"))
    oKb.log("LINKS %s open from the public repository, %s from this computer only, %s" % (kbCore.plural(iPublic, "publication"),
            kbCore.plural(iLocal, "publication"), kbCore.plural(iNoLink, "publication") + " with no published copy to open"))
    oKb.log("STRUCTURE %s with no heading; %s with no body; %s left out as repeats" % (kbCore.plural(iFlat, "publication"),
            kbCore.plural(iEmpty, "publication"), kbCore.plural(iRepeats, "file")))
    oKb.say("%s: bodies from %s." % (oKb.sName, ", ".join("%d .%s" % (n, s) for s, n in sorted(dFrom.items(), key=lambda t: -t[1]))))
    dDescriptions = dict(dSpec.get("dDescriptions", {}))
    if dSpec.get("lTopics"):
        for tKey, sSentence in dTopicDescriptions.items(): dDescriptions.setdefault(tKey, sSentence)
    if fnKind: dDescriptions.setdefault(("pubs", "kind"), "What sort of publication it is.")
    dAll = {
        ("*", ""): dSpec["about"],
        ("pubs", ""): "The %s, one a row; Control+Shift+H shows one as a web page, Control+Shift+U opens it as published." % sDescriptor,
        ("pubs", "author"): "Who wrote or spoke it, when its title names them after \"by\".",
        ("pubs", "body"): "The publication as Markdown, from whichever of its files gave the best: its headings, lists and tables, without the look of the page. Browse HTML shows it.",
        ("pubs", "headings"): "How many headings the publication has, a measure of how much structure it kept.",
        ("pubs", "plain_text"): "The publication's words alone, without Markdown, which the full-text index reads.",
        ("pubs", "tags"): dSpec.get("sTagsSentence", "The federal agencies the publication's text names, by their short names, one a line."),
        ("pubs", "title"): "The publication's title.",
        ("pubs", "url"): "The publication as published, a PDF, Word document or EPUB: from its public repository, so a shared copy opens it too.",
        ("pubs", "words"): "How many words the publication holds."}
    dAll.update(dDescriptions)
    oKb.describe(oDb, dAll)
    # A COLLECTION'S LICENSE (3 December 2026, AliMazrui): dFacts in a builder's dSpec become the database's facts.
    if dSpec.get("dFacts"): oKb.facts(oDb, dSpec["dFacts"])
    oKb.index(oDb, "pubs", "pub_id", ["title", "author", "tags", "plain_text"], "bm25(10.0, 5.0, 3.0, 1.0)", dSpec["samples"], ["title"])
    return oKb.finish(oDb, "%s, %s" % (kbCore.plural(iKept, "publication"), kbCore.plural(iWords, "word")))


# TOPICS (29 November 2026, first for a personal collection, then AccessICT). What DisabilityEmployment's conditions taught, made
# shared: a collection's dSpec may give lTopics, a list of (name, category, title rule, terms), and docCollection adds a
# topics table, each topic in its category, linked by maps to the publications about it (the title matches the rule) and
# to those that mention it (they name one of its terms at least iTopicMentions times). A term in capitals of five letters
# or fewer must be in capitals in the text too, so "HIV" is not found in another word. Every publication whose title
# matches no topic is named in the log, so a rule can be widened.
iTopicMentions = 3
dTopicDescriptions = {
    ("topics", ""): "The subjects the publications cover, one a row; maps links each to the publications about it (about) and to those that name it (mentions).",
    ("topics", "category"): "Which group the topic is in.",
    ("topics", "name"): "The topic.",
    ("topics", "pubs"): "How many publications are about the topic or mention it.",
    ("topics", "tags"): "The terms a publication may use for the topic, one a line; these are what the mentions links look for."}


def termRule(sTerm):
    """A whole-word rule for a topic's term, plurals included; a short term in capitals (HIV) must be in capitals."""
    sBody = re.escape(sTerm).replace("\\ ", r"[\s-]+").replace("'", "['\u2019]?")
    if sTerm.isupper() and len(sTerm) <= 5: return re.compile(r"(?<![A-Za-z])" + sBody + r"(?![A-Za-z])")
    return re.compile(r"(?i)(?<![A-Za-z])" + sBody + r"(?:s|es)?(?![A-Za-z])")


def addTopics(oKb, oDb, lTopics):
    """The topics table, and maps linking each topic to the publications about it (about) and those naming it (mentions)."""
    sSource = os.path.splitext(os.path.basename(oKb.sScript))[0]
    oKb.table(oDb, "topics", "topic_id", ["name", "category", "pubs"], ["name"], ["name"],
              {"name": "TEXTLINE", "category": "TEXTLINE", "pubs": "INTEGER"}, ["category"])
    lPubs = oDb.execute("SELECT pub_id, title, prime, plain_text FROM pubs").fetchall()
    setCovered, iAbout, iMentioned = set(), 0, 0
    for sName, sCategory, sTitleRule, lsTerms in lTopics:
        oTitle = re.compile(r"(?i)" + sTitleRule)
        lRules = [termRule(s) for s in lsTerms]
        lsAbout, lMentions = [], []
        for iId, sTitle, sPrime, sText in lPubs:
            if oTitle.search(sTitle or ""):
                lsAbout.append(sPrime); setCovered.add(iId); continue
            iCount = sum(len(oRule.findall(sText or "")) for oRule in lRules)
            if iCount >= iTopicMentions: lMentions.append((iCount, sPrime))
        oDb.execute("INSERT INTO topics (name, category, pubs, tags) VALUES (?, ?, ?, ?)",
                    (sName, sCategory, len(lsAbout) + len(lMentions), "\n".join(lsTerms)))
        for sPrime in lsAbout:
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES ('pubs', ?, 'about', 'topics', ?)", (sPrime, sName))
        for _iCount, sPrime in sorted(lMentions, reverse=True):
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES ('pubs', ?, 'mentions', 'topics', ?)", (sPrime, sName))
        iAbout += len(lsAbout); iMentioned += len(lMentions)
        oKb.log("TOPIC %s (%s): about %s; mentioned in %s" % (sName, sCategory, kbCore.plural(len(lsAbout), "publication"), kbCore.plural(len(lMentions), "publication")))
    lsUncovered = sorted((t[1] for t in lPubs if t[0] not in setCovered), key=str.lower)
    oKb.log("TOPICS no topic in the title of %s: %s" % (kbCore.plural(len(lsUncovered), "publication"), "; ".join(lsUncovered) or "none"))
    for iOrdinal, (sKind, sMeaning) in enumerate([("about", "The publication (subject) is about the topic (object): its title says so."),
                                                  ("mentions", "The publication (subject) names one of the topic's terms (object) at least %d times." % iTopicMentions)], 1):
        oDb.execute("INSERT OR IGNORE INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, 'maps', 'kind', ?, ?, ?)", (sSource, sKind, iOrdinal, sMeaning))
    for iOrdinal, sCategory in enumerate(sorted({t[1] for t in lTopics}, key=str.lower), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, 'topics', 'category', ?, ?, NULL)", (sSource, sCategory, iOrdinal))
    oKb.say("%s: %s, linked %s times about and %s times mentioning; %s with no topic in its title." % (oKb.sName, kbCore.plural(len(lTopics), "topic"),
            "{:,}".format(iAbout), "{:,}".format(iMentioned), kbCore.plural(len(lsUncovered), "publication")))
    return len(lTopics)


def linkSharedText(oKb, oDb, lKept):
    """maps rows linking each pair of publications that share half or more of the shorter one's text."""
    dPrime = dict(oDb.execute("SELECT pub_id, prime FROM pubs").fetchall())
    iLinks = 0
    for i in range(len(lKept)):
        for j in range(i + 1, len(lKept)):
            tA, tB = lKept[i], lKept[j]
            nShare = sharedShare(tA[3], tB[3])
            if nShare < nSharedText or len(tA[3]) < 20 or len(tB[3]) < 20: continue   # 20 distinctive runs: a page or so
            tShort, tLong = (tA, tB) if tA[2] <= tB[2] else (tB, tA)
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES ('pubs', ?, 'shares_text_with', 'pubs', ?)", (dPrime[tShort[0]], dPrime[tLong[0]]))
            iLinks += 1
            oKb.log("SHARED %s (%s) and %s (%s): %d%% of the shorter's text is in the other" % (tShort[1], kbCore.plural(tShort[2], "word"), tLong[1], kbCore.plural(tLong[2], "word"), int(nShare * 100)))
    if iLinks:
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, 'maps', 'kind', 'shares_text_with', ?, ?)",
                    (os.path.splitext(os.path.basename(oKb.sScript))[0], 900, "The shorter publication (subject) shares half or more of its text with the longer one (object): another edition, or a part printed on its own."))
    oKb.log("SHARED %s between publications that share half or more of their text" % kbCore.plural(iLinks, "link"))
    return iLinks


def kitModules():
    """The kit's modules whose change makes every body worth rebuilding."""
    return [bestMarkdown.__file__, conversion.__file__]


def run(sName, dSpec, lsArgs, sScript, sDescriptor="publications"):
    """One collection, from the command line's arguments: [folder] [--due]."""
    import traceback
    bDue = "--due" in [s.lower() for s in lsArgs]
    oKb = kbCore.Builder(sName, sName, sScript)
    sFolder = oKb.sourceFolder([s for s in lsArgs if not s.startswith("--")], sourceFiles)
    if not sFolder:
        print("%s: no %s folder was found (named on the command line, in the %s environment variable, or at a drive's root), so %s.db was kept as it is."
              % (sName, sName, sName, sName))
        return 0
    if bDue and not oKb.isDue(kitModules() + [os.path.abspath(__file__)]): return 0
    oKb.startLog()
    oKb.log("settings: due=%s; source folder %s; %s" % (bDue, sFolder, kbCore.plural(len(oKb.lsSources), "file")))
    try:
        return build(oKb, dSpec, sDescriptor)
    except Exception:
        oKb.log("ERROR " + traceback.format_exc())
        oKb.say("%s.db could not be built; the log says why: %s" % (sName, oKb.sLogPath))
        return 1
