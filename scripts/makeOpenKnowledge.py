"""makeOpenKnowledge.py -- builds DbDo's OpenKnowledge template from the Open Knowledge directory.

    scripts\\makeOpenKnowledge                 finds OpenKnowledge.md under any drive's MyPages folder
    scripts\\makeOpenKnowledge <file or folder> reads it from where you say

THE DIRECTORY (14 December 2026, Jamal: "add a directory to MyPages related to open knowledge ... Also create a public,
optional db file in the DbDoLibrary"). Open Knowledge, Jamal Mazrui's GitHub Page of large English collections that
anyone may download, reuse and share, even commercially, asking at most for credit or share-alike: the Open
Definition's sense of "open". It is kept in MyPages\\pages\\OpenKnowledge\\OpenKnowledge.md, which MyPages'
notes\\OpenKnowledge\\makeOpenKnowledge.py writes. Each collection is a level-three heading under its group, linking the
collection's site by a reference-style link, then a one- or two-sentence description with no label, then the fields
Download, Reuse and Size, one to a paragraph, then a Terms of reuse link (the page that states its terms) when there
is one; pages before v1.16.0 named it Source page and put it after the description.
Each Reuse field begins with one of four phrases, from fewest conditions to most, which become the terms field here.

WHAT IT MAKES. templates\\OpenKnowledge\\OpenKnowledge.db, the Homer way, with the table helpers makeMusicTrail uses, as
makeBlindSkills does: one table, collections, with the standard fields, look, prime and triggers. url is the
collection's site, opened with Control+Shift+U; source_url opens its terms with Control+Shift+Enter. defs hold the groups
with the directory's own sentence for each, and the four kinds of terms with what each asks. tags repeat the group and
the terms for Keywords. The page stays the one source: change it, and the next DbDo build rebuilds this.

The old file is replaced only when the new one is complete and passes its own check. The log,
logs\\DbDo-makeOpenKnowledge-<date>-<time>.log, names every collection it read.
"""

import datetime, glob, os, platform, re, sqlite3, string, sys, traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import makeMusicTrail as trail

sVersion = "2026-12-15 version 3: reads the named Terms of reuse links and renamed closing section of Open Knowledge v1.18.0"
lsFields = ["title", "category", "terms", "summary", "download", "reuse", "size", "source_url"]
dColumnTypes = {"category": "TEXTLINE", "download": "TEXTMEMO", "reuse": "TEXTMEMO", "size": "TEXTLINE", "source_url": "TEXTURL",
                "summary": "TEXTMEMO", "terms": "TEXTLINE", "title": "TEXTLINE"}
# The four kinds of terms, as the page's Introduction defines them; each Reuse field begins with one.
dTerms = {"No conditions": "The material is in the public domain, or its owner has given up all rights. Use it any way you like.",
          "Give credit": "Name the creator or source, in the way the collection asks. If you change the material, say so.",
          "Give credit and share alike": "Give credit, and if you share something you made from the material, let others reuse your version on the same terms.",
          "Choose the open items": "Some items are open and some are not, so take only the items whose label allows reuse."}

sProject = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sLogPath = os.path.join(sProject, "logs", "DbDo-makeOpenKnowledge-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
trail.sLogPath = sLogPath  # the shared helpers write to this log


def log(sText): return trail.log(sText)
def say(sText): return trail.say(sText)


def findDirectory(lsArgs):
    """OpenKnowledge.md: named, in a folder named, or under any drive's MyPages folder."""
    lsPlaces = lsArgs or [sDrive + ":\\MyPages" for sDrive in string.ascii_uppercase if os.path.isdir(sDrive + ":\\MyPages")]
    for sPlace in lsPlaces:
        if os.path.isfile(sPlace): return sPlace
        lsFound = glob.glob(os.path.join(sPlace, "**", "OpenKnowledge.md"), recursive=True)
        lsFound = [s for s in lsFound if "notes" not in s.lower().split(os.sep)]
        if lsFound: return sorted(lsFound, key=os.path.getmtime)[-1]
    log("Looked in: " + "; ".join(lsPlaces))
    return ""


def readDirectory(sText):
    """Each collection as a dictionary, and the groups with their sentences."""
    sText = sText.replace("\r\n", "\n")
    dRefs = dict(re.findall(r"(?m)^\[([^\]]+)\]: (\S+)\s*$", sText))
    # THE ENTRIES END at the section of sources outside the directory, found by its anchor, which Open Knowledge keeps
    # whatever that heading is called (v1.18.0 renamed it from Free to Read, Not Open).
    oEnd = re.search(r"(?m)^## .*\{#not-open\}", sText)
    iEnd = oEnd.start() - 1 if oEnd else sText.find("\n## Free to Read, Not Open")
    sBody = sText[:iEnd if iEnd > 0 else len(sText)]
    dGroups = {}
    for oGroup in re.finditer(r"(?m)^## (.+?) \(\d+\) \{#cat-[^}]+\}\n\n(.+)$", sBody):
        dGroups[oGroup.group(1).strip()] = oGroup.group(2).strip()
    lItems, sGroup = [], ""
    for sChunk in re.split(r"\n(?=## |### )", sBody):
        oGroup = re.match(r"## (.+?) \(\d+\) \{#cat-", sChunk)
        if oGroup: sGroup = oGroup.group(1).strip(); continue
        if sChunk.startswith("## "): sGroup = ""; continue
        oHead = re.match(r"### \[(.+)\](?:\[([^\]]+)\]|\((https?://[^)\s]+)\)) \{#[^}]+\}", sChunk)
        if not oHead or not sGroup: continue
        sTitle, sUrl = oHead.group(1).strip(), oHead.group(3) or dRefs.get(oHead.group(2), "")
        dFields = {sLabel.strip().lower(): sValue.strip() for sLabel, sValue in re.findall(r"(?m)^\*\*([^*]+?):\*\* (.+)$", sChunk)}
        lsParas = [x.strip() for x in sChunk.split("\n\n")[1:] if x.strip()]
        sSummary = next((x for x in lsParas if not x.startswith(("**", "["))), "")
        sSource = ""
        for x in lsParas:
            # "Terms of reuse for <title>" since Open Knowledge v1.18.0, plain "Terms of reuse" in v1.16.0 and v1.17.0, last in an
            # entry; "Source page" before them, after the description.
            oLink = re.fullmatch(r"\[(?:Terms of reuse(?: for [^\]]+)?|Source page)\](?:\(([^)\s]+)\)|\[([^\]]+)\])", x)
            if oLink: sSource = oLink.group(1) or dRefs.get(oLink.group(2), "")
        sReuse = dFields.get("reuse", "")
        sTerms = next((s for s in sorted(dTerms, key=len, reverse=True) if sReuse.startswith(s)), "")
        dRow = {"title": sTitle, "category": sGroup, "terms": sTerms, "summary": sSummary, "download": dFields.get("download", ""),
                "reuse": sReuse, "size": dFields.get("size", ""), "source_url": sSource, "url": sUrl}
        dRow["tags"] = "\n".join(s for s in [sGroup, sTerms] if s)
        lItems.append(dRow)
    # EVERY HEADING MUST BE READ, as in makeBlindSkills: a heading written another way would drop out without a word.
    iHeadings = len(re.findall(r"(?m)^### ", sBody))
    if iHeadings != len(lItems):
        raise RuntimeError("the page has %d collection headings but %d could be read; each must be ### [Title][label] {#id} or ### [Title](address) {#id}" % (iHeadings, len(lItems)))
    lsNoTerms = [d["title"] for d in lItems if not d["terms"]]
    if lsNoTerms: raise RuntimeError("these collections' Reuse fields begin with none of the four kinds of terms: " + ", ".join(lsNoTerms))
    lsNoUrl = [d["title"] for d in lItems if not d["url"]]
    if lsNoUrl: raise RuntimeError("these collections' headings link nowhere: " + ", ".join(lsNoUrl))
    return lItems, dGroups


def build(sText, sTarget):
    lItems, dGroups = readDirectory(sText)
    say("Read %d collections in %d groups." % (len(lItems), len(dGroups)))
    sTemp = sTarget + ".building"
    if os.path.exists(sTemp): os.remove(sTemp)
    os.makedirs(os.path.dirname(sTarget), exist_ok=True)
    oDb = sqlite3.connect(sTemp)
    for sDdl in trail.systemDdl() + trail.tableDdl("collections", "collection_id", lsFields, ["title", "terms", "category"], ["title"], dColumnTypes):
        oDb.execute(sDdl)
    oDb.execute("CREATE INDEX idx_collections_category ON collections (category)")
    oDb.execute("CREATE INDEX idx_collections_terms ON collections (terms)")
    lsColumns = lsFields + ["url", "tags"]
    for dRow in sorted(lItems, key=lambda d: re.sub(r"^(a|an|the)\s+", "", d["title"].lower())):
        oDb.execute("INSERT INTO collections (%s) VALUES (%s)" % (", ".join('"%s"' % s for s in lsColumns), ", ".join("?" * len(lsColumns))),
                    [dRow[s] if dRow[s] != "" else None for s in lsColumns])
        log("Collection: %s | %s | %s | %s" % (dRow["title"], dRow["category"], dRow["terms"], dRow["url"]))
    trail.addLookups(oDb, "collections", "category", dGroups, "OpenKnowledge")
    trail.addLookups(oDb, "collections", "terms", dTerms, "OpenKnowledge")
    oDb.commit()
    sIntegrity = oDb.execute("PRAGMA integrity_check").fetchone()[0]
    dCounts = {s: oDb.execute("SELECT count(*) FROM %s" % s).fetchone()[0] for s in ("collections", "defs")}
    oDb.execute("PRAGMA journal_mode = DELETE")
    oDb.execute("VACUUM")
    oDb.close()
    log("Integrity %s; counts %s" % (sIntegrity, dCounts))
    if sIntegrity != "ok" or dCounts["collections"] != len(lItems) or not lItems:
        os.remove(sTemp)
        raise RuntimeError("the new database failed its own check (integrity %s, %d of %d collections); the old one is kept" % (sIntegrity, dCounts["collections"], len(lItems)))
    # IN DbDo'S CONVENTIONS FROM THE START, as makeBlindSkills does: the template check's own repairs, made here.
    try:
        import checkTemplates
        checkTemplates.conform("OpenKnowledge", sTemp, log)
    except ImportError as oError:
        log("checkTemplates could not be loaded, so the build's template check will conform it: %s" % oError)
    os.replace(sTemp, sTarget)
    say("Wrote %s: %d collections, %d pick-list values." % (sTarget, dCounts["collections"], dCounts["defs"]))
    return dCounts


def main(lsArgs):
    log("makeOpenKnowledge.py started; %s; script %s" % (sVersion, os.path.abspath(__file__)))
    log("Python %s at %s on %s; cwd %s; command line %s" % (platform.python_version(), sys.executable, platform.platform(), os.getcwd(), " ".join(sys.argv)))
    sSource = findDirectory(lsArgs)
    log("Directory: %s" % (sSource or "not found"))
    if not sSource:
        say("OpenKnowledge.md was not found. Name it, or its folder, after makeOpenKnowledge.")
        return 1
    say("Reading " + sSource)
    with open(sSource, encoding="utf-8-sig") as fSource: sText = fSource.read()
    build(sText, os.path.join(sProject, "templates", "OpenKnowledge", "OpenKnowledge.db"))
    say("Log: " + sLogPath)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as oError:
        log("CRASH " + traceback.format_exc())
        print("makeOpenKnowledge stopped: %s. The log is %s." % (oError, sLogPath))
        sys.exit(1)
