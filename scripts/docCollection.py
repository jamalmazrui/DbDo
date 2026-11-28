r"""docCollection.py -- a database of a collection of publications, one a record, each with its best Markdown.

WHY (28 November 2026). Jamal keeps several collections of free publications, each a GitHub repository where a
publication is kept as published -- a PDF, a Word document, an EPUB -- and as an .htm made from it by Word or Pandoc,
all named by its title. DbDo makes each one a database: Preview Markdown in Web Browser (Control+Shift+H) reads a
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


def cacheFolder():
    return os.path.join(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir(), "DbDo", "cache", "bestMarkdown")


def isPublication(sName):
    sLower = sName.lower()
    sStem, sExt = os.path.splitext(sLower)
    return (sExt.lstrip(".") in bestMarkdown.lsCandidateTypes + ["html"] and not sStem.startswith("readme") and not sName.startswith("~$"))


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
    if " " not in sName and sName.count("-") >= 2: sName = sName.replace("-", " ")
    return sName


def titleOf(sStem, lsFiles):
    """The file's name, unless it is not a title; then the .htm's own title, if that is one. The file's name otherwise:
    a title is never guessed from the text (28 November 2026: three of WritingGuides' files name no title anywhere)."""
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
    oKb.table(oDb, "pubs", "pub_id", ["title", "author", "headings", "words", "body", "plain_text"], ["title", "author"], ["title", "author"], dTypes)
    iWords, iFlat, iRepeats, iEmpty, dAgencyCounts, dFrom = 0, 0, 0, 0, {}, {}
    sBase, setTracked = publicBase(os.path.dirname(oKb.lsSources[0]), oKb.log)
    iPublic, iLocal, iNoLink = 0, 0, 0
    for iPub, (sStem, lsFiles) in enumerate(lPubs, 1):
        sTitle, sAuthor = splitAuthor(titleOf(sStem, lsFiles))
        dBest = bestMarkdown.pick(lsFiles, fnLog=oKb.log, sCacheDir=cacheFolder(), sPandoc=sPandoc)
        sBody = dBest["markdown"]
        sFrom = conversion.typeOf(dBest["path"]) if dBest["path"] else "none"
        dFrom[sFrom] = dFrom.get(sFrom, 0) + 1
        iHeadings = len(re.findall(r"(?m)^#{1,6} ", sBody))
        if not iHeadings: iFlat += 1
        if not sBody: iEmpty += 1
        sPlain = bestMarkdown.plainWords(sBody)
        lsAgencies = sorted({sShort for sAgency, sShort in dAgencies.items() if sAgency.lower() in sPlain.lower()}, key=str.lower)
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
        oCursor = oDb.execute("INSERT OR IGNORE INTO pubs (title, author, headings, words, body, plain_text, tags, url) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                              (sTitle, sAuthor or None, iHeadings, iPubWords, sBody or None, sPlain or None, "\n".join(lsAgencies) or None, sUrl))
        if not oCursor.rowcount:
            iRepeats += 1
            oKb.log("REPEAT %s: a publication of this title is already here, so this copy is left out" % os.path.basename(sStem))
            continue
        for s in lsAgencies: dAgencyCounts[s] = dAgencyCounts.get(s, 0) + 1
        iWords += iPubWords
        sNote = ""
        sName = stemTitle(sStem)
        if splitAuthor(sName)[0] != sTitle: sNote = "; titled from the page, since its file name is not a title"
        elif isCode(sName): sNote = "; KEPT FILE NAME: neither the file name nor the page gives a title, so renaming the file would help"
        oKb.log("PUB %s%s: body from .%s; %s, %s, agencies %s%s%s%s" % (sTitle, (" by " + sAuthor) if sAuthor else "", sFrom,
                kbCore.plural(iPubWords, "word"), kbCore.plural(iHeadings, "heading"), ", ".join(lsAgencies) or "none named",
                "" if sMedia else "; no PDF, Word document or EPUB, so no url", "; NO BODY: " + dBest["why"] if not sBody else "", sNote))
        oKb.heartbeat("  %d of %d publications ..." % (iPub, len(lPubs)), iPub % 25 == 0)
    iKept = len(lPubs) - iRepeats
    oKb.log("BODIES " + "; ".join("%s from .%s" % (kbCore.plural(n, "body", "bodies"), s) for s, n in sorted(dFrom.items(), key=lambda t: -t[1])))
    oKb.log("AGENCIES " + ("; ".join("%s %d" % t for t in sorted(dAgencyCounts.items(), key=lambda t: -t[1])) or "none named"))
    oKb.log("LINKS %s open from the public repository, %s from this computer only, %s" % (kbCore.plural(iPublic, "publication"),
            kbCore.plural(iLocal, "publication"), kbCore.plural(iNoLink, "publication") + " with no published copy to open"))
    oKb.log("STRUCTURE %s with no heading; %s with no body; %s left out as repeats" % (kbCore.plural(iFlat, "publication"),
            kbCore.plural(iEmpty, "publication"), kbCore.plural(iRepeats, "file")))
    oKb.say("%s: bodies from %s." % (oKb.sName, ", ".join("%d .%s" % (n, s) for s, n in sorted(dFrom.items(), key=lambda t: -t[1]))))
    oKb.describe(oDb, {
        ("*", ""): dSpec["about"],
        ("pubs", ""): "The %s, one a row; Control+Shift+H shows one as a web page, Control+Shift+U opens it as published." % sDescriptor,
        ("pubs", "author"): "Who wrote or spoke it, when its title names them after \"by\".",
        ("pubs", "body"): "The publication as Markdown, from whichever of its files gave the best: its headings, lists and tables, without the look of the page. Preview Markdown in Web Browser shows it.",
        ("pubs", "headings"): "How many headings the publication has, a measure of how much structure it kept.",
        ("pubs", "plain_text"): "The publication's words alone, without Markdown, which the full-text index reads.",
        ("pubs", "tags"): "The federal agencies the publication's text names, by their short names, one a line.",
        ("pubs", "title"): "The publication's title.",
        ("pubs", "url"): "The publication as published, a PDF, Word document or EPUB: from its public repository, so a shared copy opens it too.",
        ("pubs", "words"): "How many words the publication holds."})
    oKb.index(oDb, "pubs", "pub_id", ["title", "author", "tags", "plain_text"], "bm25(10.0, 5.0, 3.0, 1.0)", dSpec["samples"], ["title"])
    return oKb.finish(oDb, "%s, %s" % (kbCore.plural(iKept, "publication"), kbCore.plural(iWords, "word")))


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
