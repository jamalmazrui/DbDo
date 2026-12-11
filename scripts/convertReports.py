"""convertReports: turns DbDo's retired banded reports (report.inix) into the new report files (Report-<Name>.md).

    convertReports [folder ...]      every report.inix under templates, or in the folders named; logs what it wrote

REPORTS ARE MARKDOWN WITH HANDLEBARS TAGS (11 December 2026, Jamal: "I do not want any report language that is white
space dependent like Python indentation. I prefer something that integrates Markdown and Handlebars"). DbDo's Run
Report now reads files named Report-<Name>.md, the kit's ReportTemplate language. Every template, and every script
that writes a template's report.inix (makeBand, makeAwards, kbCore's builders and the rest), keeps working unchanged:
describeFields' packCarried, the one place every template's files are packed into its database, calls convertFolder
first, so a report.inix is turned into Report files, the old file goes, and its row leaves the database's files table.

HOW A BAND BECOMES MARKDOWN. Each [section] of a report.inix is one report. @table, @filter, @sort and @group become
the front matter; the comment lines above the section become its description, said by Shift+F1 in Run Report's list.
header, then detail inside {{#each records}} (or group_header, detail and group_footer inside {{#each groups}}), then
footer. $field and ${field} become {{field}}; $count stays the count; $sum_<field>, $avg_, $min_ and $max_ become the
sum, avg, min and max helpers; {# comment #} becomes a Handlebars comment. A {{ jscript }} expression becomes the
simplest equivalent: the date becomes {{today}}; "$count == 1 ? 'x' : 'xs'" becomes {{plural count "x"}}; "$f ? 'Label: '
+ $f : ''" becomes {{#if f}}Label: {{f}}{{/if}}, on lines of its own when it was a line of its own, so an empty field
still leaves no line; anything else becomes {{js "..."}}, run by the same JScript as before. A header holding #EXTM3U
gives the front matter "output: m3u", so a play list is saved as one.

Logs to logs\\DbDo-convertReports-<time>.log when run alone; as a module, through the caller's log."""

import datetime, os, re, sys, traceback

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sProject = os.path.dirname(sScriptDir)
lsBands = ["header", "group_header", "detail", "separator", "group_footer", "footer"]
lsDirectives = ["table", "filter", "sort", "group"]


def readReportInix(sPath):
    """The sections of a report.inix: a list of (name, description, {key: value}), values verbatim."""
    lsLines = open(sPath, encoding="utf-8-sig").read().replace("\r\n", "\n").split("\n")
    lSections, lsComment, lsCommentFor, sName, dValues = [], [], [], None, {}
    i = 0
    while i < len(lsLines):
        sLine = lsLines[i]
        sStrip = sLine.strip()
        if sStrip.startswith("[") and sStrip.endswith("]"):
            if sName is not None: lSections.append((sName, describe(lsCommentFor), dValues))
            sName, dValues, lsCommentFor, lsComment = sStrip[1:-1].strip(), {}, lsComment, []
            i += 1
            continue
        if sStrip.startswith(";") or sStrip.startswith("#"):
            lsComment.append(sStrip.lstrip(";#").strip())
            i += 1
            continue
        if sStrip == "":
            if sName is None: lsComment = []
            i += 1
            continue
        if "=" in sLine:
            sKey, sValue = sLine.split("=", 1)
            sKey, sValue = sKey.strip(), sValue.strip()
            for sFence in ('"""', "`"):
                if sValue == sFence:
                    lsValue = []
                    i += 1
                    while i < len(lsLines) and lsLines[i].strip() != sFence:
                        lsValue.append(lsLines[i])
                        i += 1
                    sValue = "\n".join(lsValue)
                    break
            if sName is not None: dValues[sKey.lower()] = sValue
        i += 1
    if sName is not None: lSections.append((sName, describe(lsCommentFor), dValues))
    return [t for t in lSections if any(t[2].get(s) for s in lsBands)]


def writerNotes(sPath):
    """The comment lines naming the script that wrote a report.inix ("Written by scripts\\templateExtras.py; delete this
    line to keep your own changes."), carried into each Report file as a Handlebars comment, so the script still knows
    its own work from a person's."""
    return [s.lstrip(";#").strip() for s in open(sPath, encoding="utf-8-sig").read().splitlines() if s.lstrip().startswith((";", "#")) and "Written by" in s]


def describe(lsComment):
    """The comment above a section as one sentence or two, its decorations of dashes dropped."""
    sText = " ".join(s.strip(" -") for s in lsComment if s.strip(" -")).strip()
    sText = re.sub(r"\s+", " ", sText)
    oFirst = re.match(r"(.+?[.!?])(\s|$)", sText)
    return (oFirst.group(1) if oFirst else sText)[:200]


def fileName(sSection):
    lsWords = [s for s in re.split(r"[^A-Za-z0-9]+", sSection) if s]
    return "Report-" + "-".join(w[:1].upper() + w[1:] for w in lsWords) + ".md"


def splitConcat(sExpr):
    """A JScript concatenation as parts: ("text", s) for a string literal, ("field", name) for $name; None otherwise."""
    lParts, i, s = [], 0, sExpr.strip()
    while i < len(s):
        if s[i].isspace(): i += 1; continue
        if s[i] == "+": i += 1; continue
        if s[i] in "\"'":
            sQuote, j, lsChars = s[i], i + 1, []
            while j < len(s) and s[j] != sQuote:
                if s[j] == "\\" and j + 1 < len(s):
                    lsChars.append({"n": "\n", "t": "\t"}.get(s[j + 1], s[j + 1])); j += 2; continue
                lsChars.append(s[j]); j += 1
            if j >= len(s): return None
            lParts.append(("text", "".join(lsChars))); i = j + 1; continue
        oField = re.match(r"\$([A-Za-z_][A-Za-z0-9_]*)", s[i:])
        if oField: lParts.append(("field", oField.group(1))); i += len(oField.group(0)); continue
        if s[i] == "(":
            # A bracketed choice inside a concatenation, "($b ? ' at ' + $b : '')", becomes an inline {{#if}}.
            iDepth, j, sQuote = 0, i, ""
            while j < len(s):
                c = s[j]
                if sQuote:
                    if c == sQuote and s[j - 1] != "\\": sQuote = ""
                elif c in "\"'": sQuote = c
                elif c == "(": iDepth += 1
                elif c == ")":
                    iDepth -= 1
                    if iDepth == 0: break
                j += 1
            if j >= len(s): return None
            sInner = convertExpression(s[i + 1:j], False)
            if "{{js " in sInner: return None
            lParts.append(("raw", sInner)); i = j + 1; continue
        return None
    return lParts


def partsText(lParts):
    # A $field written inside a quoted string, " (applied $applied_date)", meant the field's value; the old engine
    # printed its name instead, so it becomes the value now.
    return "".join(("{{%s}}" % v) if k == "field" else re.sub(r"\$([A-Za-z_][A-Za-z0-9_]*)", r"{{\1}}", v) if k == "text" else v
                   for k, v in lParts)


def splitTernary(sExpr):
    """(condition, yes, no) of the one top-level a ? b : c in sExpr, quotes and brackets respected; None if none."""
    iDepth, sQuote, iQuestion = 0, "", -1
    for i, c in enumerate(sExpr):
        if sQuote:
            if c == "\\": continue
            if c == sQuote and sExpr[i - 1] != "\\": sQuote = ""
            continue
        if c in "\"'": sQuote = c; continue
        if c in "([": iDepth += 1
        elif c in ")]": iDepth -= 1
        elif c == "?" and iDepth == 0 and iQuestion < 0: iQuestion = i
        elif c == ":" and iDepth == 0 and iQuestion >= 0:
            return sExpr[:iQuestion].strip(), sExpr[iQuestion + 1:i].strip(), sExpr[i + 1:].strip()
    return None


def convertExpression(sExpr, bWholeLine):
    """A {{ jscript }} expression as Handlebars."""
    sExpr = sExpr.strip()
    if re.fullmatch(r"new Date\(\)\.toISOString\(\)\.substring\(0,\s*10\)", sExpr): return "{{today}}"
    oTernary = splitTernary(sExpr)
    if oTernary:
        sCondition, sYes, sNo = oTernary
        oCount = re.fullmatch(r"\$([A-Za-z_][A-Za-z0-9_]*)\s*===?\s*1", sCondition)
        lYes, lNo = splitConcat(sYes), splitConcat(sNo)
        if oCount and lYes and lNo and len(lYes) == 1 and len(lNo) == 1 and lYes[0][0] == "text" and lNo[0][0] == "text":
            sOne, sMany = lYes[0][1], lNo[0][1]
            return '{{plural %s "%s"%s}}' % (oCount.group(1), sOne, "" if sMany == sOne + "s" else ' "%s"' % sMany)
        oField = re.fullmatch(r"\$([A-Za-z_][A-Za-z0-9_]*)", sCondition)
        if oField and lYes is not None and lNo is not None:
            sYesText, sNoText = partsText(lYes), partsText(lNo)
            if bWholeLine:
                lsOut = ["{{#if %s}}" % oField.group(1)] + ([sYesText] if sYesText else [])
                oChain = re.fullmatch(r"\{\{#if ([A-Za-z_][A-Za-z0-9_]*)\}\}((?:(?!\{\{#if|\{\{else).)*)\{\{/if\}\}", sNoText or "", re.S)
                if oChain: lsOut += ["{{else if %s}}" % oChain.group(1), oChain.group(2)]
                elif sNoText: lsOut += ["{{else}}", sNoText]
                return "\n".join(lsOut + ["{{/if}}"])
            return "{{#if %s}}%s%s{{/if}}" % (oField.group(1), sYesText, ("{{else}}" + sNoText) if sNoText else "")
    lPlain = splitConcat(sExpr)
    if lPlain is not None: return partsText(lPlain)
    if "'" not in sExpr: return "{{js '%s'}}" % sExpr
    return '{{js "%s"}}' % sExpr.replace('"', "'")


def convertBand(sBand):
    """A band's text as Markdown with Handlebars tags."""
    lsOut = []
    for sLine in (sBand or "").replace("\r\n", "\n").split("\n"):
        sLine = re.sub(r"\{#(.*?)#\}", lambda m: "{{!-- %s --}}" % m.group(1).strip(), sLine)
        lsExpr = []
        def stash(m):
            lsExpr.append(m.group(1))
            return "\x00%d\x01" % (len(lsExpr) - 1)
        sMarked = re.sub(r"\{\{(?!!)(.*?)\}\}", stash, sLine)
        bWhole = len(lsExpr) == 1 and sMarked.strip() == "\x000\x01"
        sMarked = re.sub(r"\$(sum|avg|min|max)_([A-Za-z_][A-Za-z0-9_]*)", r'{{\1 records "\2"}}', sMarked)
        sMarked = re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*)", lambda m: "{{%s}}" % (m.group(1) or m.group(2)), sMarked)
        sMarked = re.sub(r"\x00(\d+)\x01", lambda m: convertExpression(lsExpr[int(m.group(1))], bWhole), sMarked)
        lsOut.append(sMarked)
    return "\n".join(lsOut).strip("\n")


def convertSection(sName, sDescription, dValues, lsNotes=()):
    """(file name, text) of one report."""
    lsFront = ["---"]
    for sKey in lsDirectives:
        sValue = (dValues.get("@" + sKey) or "").strip()
        if sValue: lsFront.append("%s: %s" % (sKey, sValue))
    if sDescription: lsFront.append("description: " + sDescription)
    if "#EXTM3U" in (dValues.get("header") or ""): lsFront.append("output: m3u")
    lsFront.append("---")
    bList = "#EXTM3U" in (dValues.get("header") or "")
    sGap = "" if bList else "\n"
    lsBody = ["{{!-- %s --}}" % sNote for sNote in lsNotes]
    if dValues.get("header"): lsBody += [convertBand(dValues["header"]), ""]
    sDetail = convertBand(dValues.get("detail", ""))
    sSeparator = convertBand(dValues.get("separator", "")) if dValues.get("separator") else ""
    if sSeparator.strip().lower() == "rule": sSeparator = "---"
    elif sSeparator.strip().lower() in ("blank", "page"): sSeparator = ""
    lsEach = [sDetail + sGap] + (["{{#unless @last}}", sSeparator, "{{/unless}}"] if sSeparator else [])
    if (dValues.get("@group") or "").strip():
        sGroup = dValues["@group"].strip()
        lsBody.append("{{#each groups}}")
        if dValues.get("group_header"):
            lsBody.append(re.sub(r"\{\{%s\}\}" % re.escape(sGroup), "{{key}}", convertBand(dValues["group_header"]), flags=re.I) + sGap)
        lsBody += ["{{#each records}}"] + lsEach + ["{{/each}}"]
        if dValues.get("group_footer"): lsBody.append(convertBand(dValues["group_footer"]) + sGap)
        lsBody.append("{{/each}}")
    else:
        lsBody += ["{{#each records}}"] + lsEach + ["{{/each}}"]
    if dValues.get("footer"): lsBody += ["", convertBand(dValues["footer"])]
    sText = "\n".join(lsFront) + "\n" + "\n".join(lsBody).strip("\n") + "\n"
    return fileName(sName), re.sub(r"\n{3,}", "\n\n", sText)


def isReportInix(sName):
    sLower = sName.lower()
    return sLower == "report.inix" or sLower.endswith(".report.inix") or sLower.endswith(".reports.inix")


def convertFolder(sFolder, fnLog=None):
    """Every report.inix in sFolder turned into Report files and removed. Answers the names of the old files removed."""
    fnLog = fnLog or (lambda s: None)
    lsRemoved = []
    if not os.path.isdir(sFolder): return lsRemoved
    for sName in sorted(os.listdir(sFolder), key=str.lower):
        if not isReportInix(sName): continue
        sPath = os.path.join(sFolder, sName)
        try:
            lSections = readReportInix(sPath)
        except Exception as oError:
            fnLog("REPORTS %s could not be read, so it was kept: %s" % (sPath, oError))
            continue
        lsWritten = []
        lsNotes = writerNotes(sPath)
        for sSection, sDescription, dValues in lSections:
            sFile, sText = convertSection(sSection, sDescription, dValues, lsNotes)
            sTarget = os.path.join(sFolder, sFile)
            sNew = sText.replace("\n", "\r\n")
            sOld = open(sTarget, encoding="utf-8-sig").read() if os.path.isfile(sTarget) else None
            if sOld != sNew:
                with open(sTarget, "w", encoding="utf-8-sig", newline="") as oFile: oFile.write(sNew)
            lsWritten.append(sFile)
        os.remove(sPath)
        lsRemoved.append(sName)
        fnLog("REPORTS %s: %s, from %s, which is removed" % (os.path.basename(sFolder), ", ".join(lsWritten) or "no reports", sName))
    return lsRemoved


def main(lsArgs):
    sLog = os.path.join(sProject, "logs", "DbDo-convertReports-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    os.makedirs(os.path.dirname(sLog), exist_ok=True)
    oLog = open(sLog, "a", encoding="utf-8")
    def logLine(s): oLog.write(datetime.datetime.now().isoformat(timespec="seconds") + "  " + s + "\n"); oLog.flush()
    logLine("convertReports %s, python %s, cwd %s, args %s" % (__file__, sys.version.split()[0], os.getcwd(), lsArgs))
    lsFolders = lsArgs or [os.path.join(sProject, "templates", s) for s in sorted(os.listdir(os.path.join(sProject, "templates")))]
    iFiles = 0
    for sFolder in lsFolders: iFiles += len(convertFolder(sFolder, logLine))
    print("Reports: %d report file%s turned into Report files. Log: %s" % (iFiles, "" if iFiles == 1 else "s", sLog))
    logLine("done, %d converted" % iFiles)
    return 0


if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Exception:
        traceback.print_exc()
        sys.exit(1)
