#!/usr/bin/env python3
r"""auditPatterns.py -- check DbDo against the patterns it is supposed to follow.

WHY THIS EXISTS

Four times in one week a pattern was broken, fixed, and broken again somewhere
else: a checkbox label with a placeholder in it, a [Dirs] block inserted into
[Setup], a Say command answering in a shape of its own, a modal dialog bound to
the say layer. Each was found by a person running the program and reading the
speech history. That is the most expensive way to find any of them.

So the rules are written as checks. scripts\check runs this through accept.inix,
and a broken pattern fails a build rather than a user's afternoon.

WHAT IT CHECKS

  installer labels   every Description: in the .iss -- no placeholder phrases,
                     no double parenthetical, no label that says nothing
  duplicates         no class defines the same member twice, which C# reports
                     as CS0111 only once the build reaches Jamal's machine
  say layer          every Keys.Shift | Keys.<letter> in the source, wherever it
                     is bound, must reach a Say command. A menu shortcut, a
                     local alias and a key handler are three different bindings
                     and an audit that reads one of them is not an audit
  hotkey doc         DbDo_hotkeys.inix claims no Shift letter that is not a Say
                     command -- the source-only check cannot see an .inix
  inix keys          every DbDo.inix [Hotkeys] line naming a menu command
                     carries the key DbDo.cs binds to it (None when unbound)
  say answers        every Say command speaks "<name>: <value>", with the two
                     documented exceptions: Say Cell and Say Id use the column
                     name, and Say Marked answers Marked or Unmarked
  tutorials          every tutorial script has a title, three or more steps,
                     and something spoken in each
  section edits      a line that opens a section heading contains nothing else.
                     A comment mentioning [Files] is fine; a heading with a
                     sentence trailing off it is what a substring-anchored
                     insertion leaves behind

Exit code 0 when nothing failed, 1 when something did. Writes auditPatterns.log
beside this script.
"""

import datetime
import os
import re
import sys

lsPlaceholders = [
    "the installed version",
    "do not check",
    "tbd",
    "todo",
    "xxx",
]

# Say Marked answers "Marked" or "Unmarked": a two-state answer whose value
# already names the setting. Say Cell and Say Id label with the column name.
lsLabelExempt = ["saySayMarked", "saySayCell", "saySayId"]

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sRoot = os.path.dirname(sScriptDir)
# logs\ at the top of the project, one file per run, named as the program names
# its own logs, so an alphabetical sort is a chronological one.
import datetime as _dt
sLogDir = os.path.join(os.path.dirname(sScriptDir), "logs")
os.makedirs(sLogDir, exist_ok=True)
sLogPath = os.path.join(sLogDir, "DbDo-audit-%s.log" % _dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
oLog = None
lsFindings = []


def logLine(sText):
    if oLog is not None:
        oLog.write(sText + "\n")
        oLog.flush()
    return True


def finding(sCheck, sVerdict, sEvidence):
    lsFindings.append((sCheck, sVerdict, sEvidence))
    logLine("%-16s %-5s %s" % (sCheck, sVerdict.upper(), sEvidence))
    return True


def readText(sPath):
    try:
        return open(sPath, "rb").read().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    except Exception:
        return ""


def countNoun(iCount, sSingular, sPlural=None):
    if sPlural is None: sPlural = sSingular + "s"
    return "%d %s" % (iCount, sSingular if iCount == 1 else sPlural)


# --- 1. installer labels ----------------------------------------------------

def checkLabels():
    lsBad = []
    iChecked = 0
    for sName in sorted(os.listdir(sRoot)):
        if not sName.lower().endswith(".iss"): continue
        for sLine in readText(os.path.join(sRoot, sName)).splitlines():
            oMatch = re.search(r'Description:\s*"([^"]*)"', sLine)
            if not oMatch: continue
            sLabel = oMatch.group(1)
            iChecked += 1
            if sLabel.startswith("{code:"): continue
            for sBad in lsPlaceholders:
                if sBad in sLabel.lower():
                    lsBad.append("%s: %r contains %r" % (sName, sLabel, sBad))
            if sLabel.count("(") > 1:
                lsBad.append("%s: %r has more than one parenthetical" % (sName, sLabel))
    # the {code:} label functions are strings in the [Code] section
    for sName in sorted(os.listdir(sRoot)):
        if not sName.lower().endswith(".iss"): continue
        for sLine in readText(os.path.join(sRoot, sName)).splitlines():
            if "Result :=" not in sLine: continue
            for sBad in lsPlaceholders:
                if sBad in sLine.lower():
                    lsBad.append("%s: a label function builds %r" % (sName, sBad))
    for s in lsBad: logLine("LABEL: " + s)
    if lsBad:
        return finding("labels", "fail", "%s; each is in the log" % countNoun(len(lsBad), "label problem"))
    return finding("labels", "pass", "%s carry no placeholder and no double parenthetical" %
                   countNoun(iChecked, "label"))


# --- 2. the say layer -------------------------------------------------------

def checkDuplicateMembers():
    """No class defines the same member twice.

    C# says this as CS0111 and the build stops, which is the right outcome and
    an expensive way to hear it: the compiler runs on Jamal's machine, not mine.
    Adding isFieldNull to a class that already had one cost a build cycle, and
    the method was one screen away from the copy I wrote.

    Classes are found by their declaration line and members by the indentation
    beneath it, which is enough for a file written in one style.
    """
    sSource = readText(os.path.join(sRoot, "DbDo.cs"))
    sClass = "(file)"
    dSeen = {}
    lsBad = []
    iChecked = 0
    for sLine in sSource.splitlines():
        oClass = re.match(r"\s*(?:public|private|internal|protected|static|sealed|partial|abstract|\s)*class\s+(\w+)", sLine)
        if oClass:
            sClass = oClass.group(1)
            continue
        oMember = re.match(
            r"\s*(?:public|private|internal|protected)\s+(?:static\s+|override\s+|virtual\s+|new\s+|async\s+)*"
            r"[\w<>\[\],\.]+\s+(\w+)\s*\(([^)]*)\)\s*$", sLine)
        if not oMember: continue
        iChecked += 1
        sKey = (sClass, oMember.group(1), re.sub(r"\s+", " ", oMember.group(2)).strip())
        if sKey in dSeen:
            lsBad.append("%s.%s(%s) is defined more than once" % sKey)
        dSeen[sKey] = True
    for s in lsBad: logLine("DUPLICATE: " + s)
    if lsBad:
        return finding("duplicates", "fail", "%s; each is in the log" % countNoun(len(lsBad), "member"))
    return finding("duplicates", "pass", "%s, none defined twice in one class" %
                   countNoun(iChecked, "member"))


def checkShadowedKit():
    """Names DbDo defines itself that the kit also defines.

    The kit's classes live in namespace Homer; DbDo's own live in the global
    one. So an unqualified KeyMap in DbDo.cs is always DbDo's KeyMap, and a call
    written against the kit's API compiles against the app's -- or does not,
    which is how CS0117 arrived: KeyMap.commandForKey exists in Homer.KeyMap and
    not in DbDo's.

    This lists the collisions rather than failing on them. They are a fact about
    the port, not a fault: DbDo predates the kit. What matters is knowing which
    names are ambiguous before writing a call.
    """
    sSource = readText(os.path.join(sRoot, "DbDo.cs"))
    lsLocal = set(re.findall(r"^\s*(?:public|internal)\s+(?:static\s+|sealed\s+|partial\s+)*class\s+(\w+)",
                             sSource, re.M))
    sKit = os.environ.get("HOMERDEV", r"C:\HomerDev")
    lsKit = set()
    # THE KIT'S C# IS IN exec\\CSharp (13 October 2026, from an audit): this looked only in <kit>\\CSharp, where it no
    # longer is, so the comparison skipped on every run with "no kit sources found" and checked nothing.
    # ONLY THE KIT FILES DbDo COMPILES (19 October 2026). A class in a kit file DbDo never compiles cannot shadow
    # anything: PdfReader.cs's nested Result, which DbDo does not build, failed this check and stopped a push. The
    # files are the ones build.cmd names in homerSources; if none can be read, every kit file is compared, as before.
    lsCompiled = set(s.lower() for s in re.findall(r"exec\\CSharp\\(\w+\.cs)", readText(os.path.join(sRoot, "build.cmd"))))
    logLine("kit shadow: comparing %s that build.cmd compiles" % (countNoun(len(lsCompiled), "kit file", "kit files") if lsCompiled else "every kit file, since build.cmd names none"))
    for sDir in [os.path.join(sKit, "exec", "CSharp"), os.path.join(sKit, "CSharp"), "/home/claude/kit/CSharp"]:
        if not os.path.isdir(sDir): continue
        for sName in sorted(os.listdir(sDir)):
            if not sName.endswith(".cs"): continue
            if lsCompiled and sName.lower() not in lsCompiled: continue
            lsKit |= set(re.findall(r"^\s*public\s+(?:static\s+|sealed\s+|partial\s+)*class\s+(\w+)",
                                    readText(os.path.join(sDir, sName)), re.M))
        break
    if not lsKit:
        return finding("kit shadow", "skip", "no kit sources found to compare against")
    lsBoth = sorted(lsLocal & lsKit)
    for s in lsBoth:
        logLine("SHADOW: %s is defined by DbDo and by the kit; unqualified uses mean DbDo's" % s)
    # A SHARED NAME PASSES ONLY WITH A REASON (13 October 2026, from an audit): the check named KeyBinding and KeyMap
    # and called that a pass, which hides the judgment it should record. A class DbDo and the kit both define passes
    # only when it is listed here with why; any other fails until it is either qualified away, moved to the kit, or
    # listed with its reason.
    lsUnexplained = [s for s in lsBoth if s not in dApprovedShadows]
    for s in lsBoth:
        if s in dApprovedShadows: logLine("SHADOW APPROVED: %s -- %s" % (s, dApprovedShadows[s]))
    if lsUnexplained:
        return finding("kit shadow", "fail", "%s defined by both DbDo and the kit with no recorded reason: %s; list each in dApprovedShadows with why, or remove the duplicate"
                       % (countNoun(len(lsUnexplained), "class", "classes"), ", ".join(lsUnexplained)))
    return finding("kit shadow", "pass",
                   "%s also defined by the kit, each approved with its reason in the log: %s" %
                   (countNoun(len(lsBoth), "class", "classes"), ", ".join(lsBoth) if lsBoth else "none"))


# Classes DbDo defines under a name the kit also uses, each with why it is not the kit's. Checked 13 October 2026: the
# two are different designs, not copies.
dApprovedShadows = {
    "KeyMap": "DbDo's maps keys to its menu items for its menus, hotkey document and Key Describer; since 19 October 2026 "
              "its keys are routed by the kit's KeyMap, which DbDo always writes as Homer.KeyMap.",
    "KeyBinding": "DbDo's holds a key and a command for its menu map; the kit's adds context, summary and description. "
                  "Goes with KeyMap.",
    "Result": "DbDo's is its own result type; the kit's is nested in PdfReader, Homer.PdfReader.Result, so the two never "
              "meet. Listed when DbDo began compiling PdfReader.cs for the kit's own PDF reading, 22 October 2026.",
}


def checkSayLayer():
    sSource = readText(os.path.join(sRoot, "DbDo.cs"))
    lsSay = set(re.findall(r'addItem\(miSay,[^;]*?Keys\.Shift \| Keys\.([A-Za-z0-9]+)', sSource, re.S))
    lsAll = set()
    # THE THIRD BINDING PATH. A Shift-guarded switch on a bare KeyCode --
    #     if (evArgs.Shift && !evArgs.Control && !evArgs.Alt) { switch (...) {
    #         case Keys.J: target = miRecJump; break;
    # -- binds Shift+J without the text "Keys.Shift | Keys.J" appearing
    # anywhere. It runs before the menu shortcuts, so it wins. Two audits
    # missed Shift+J because they read the other two paths only.
    for oBlock in re.finditer(
            r'evArgs\.Shift && !evArgs\.Control && !evArgs\.Alt(.{0,4000}?)\n            \}',
            sSource, re.S):
        for sKey in re.findall(r'case Keys\.([A-Za-z])\s*:', oBlock.group(1)):
            lsAll.add(sKey)
            logLine("SAY LAYER: Shift+%s is dispatched by the key handler, not by a menu shortcut" % sKey)
    for oMatch in re.finditer(r'Keys\.Shift \| Keys\.([A-Za-z])\b', sSource):
        sLine = sSource[max(0, sSource.rfind("\n", 0, oMatch.start())):oMatch.end() + 80]
        if "Alt |" in sLine or "Control |" in sLine: continue
        lsAll.add(oMatch.group(1))
    # PRINT THE MAP. Twice now I have listed the free letters by hand and got
    # them wrong -- B and V were called free while both were bound. A list a
    # person types is a list a person mistypes; this one comes from the source.
    lsLetters = sorted(s.upper() for s in lsSay if len(s) == 1)
    logLine("SAY LAYER: bound -- " + ", ".join("Shift+" + s for s in lsLetters))
    lsFree = [chr(i) for i in range(65, 91) if chr(i) not in lsLetters]
    logLine("SAY LAYER: free  -- " + ", ".join("Shift+" + s for s in lsFree))
    lsStray = sorted(lsAll - lsSay)
    for s in lsStray:
        logLine("SAY LAYER: Shift+%s is bound outside the Say menu" % s)
    if lsStray:
        return finding("say layer", "fail",
                       "Shift+%s reaches something that is not a Say command" % ", Shift+".join(lsStray))
    return finding("say layer", "pass",
                   "%s on the say layer, all of them Say commands" % countNoun(len(lsSay), "key"))


# --- 3. the answers ---------------------------------------------------------

def checkHotkeyDoc():
    """The hotkey document and the source must agree about the say layer.

    DbDo_hotkeys.inix says "Jump Record=Control+J, or Shift+J" -- a binding the
    source no longer has. A document that describes a key nobody can press is
    worse than no document, and the source-only audit could not see it, because
    it read .cs files and this is an .inix.
    """
    # THE KEY LIST IS help\\Hotkeys.md NOW (13 October 2026, from an audit). DbDo_hotkeys.inix was retired when
    # makeHotkeys began writing the list from the menus, and this check skipped on every run since. The table cannot
    # drift, being made from DbDo.cs, but the prose around it names keys by hand, and that is what is checked here.
    sDoc = os.path.join(sRoot, "help", "Hotkeys.md")
    bMarkdown = os.path.isfile(sDoc)
    if not bMarkdown: sDoc = os.path.join(sRoot, "DbDo_hotkeys.inix")
    if not os.path.isfile(sDoc):
        return finding("hotkey doc", "skip", "neither help\\Hotkeys.md nor DbDo_hotkeys.inix is here")
    sSource = readText(os.path.join(sRoot, "DbDo.cs"))
    lsSay = set(re.findall(r'addItem\(miSay,[^;]*?Keys\.Shift \| Keys\.([A-Za-z0-9]+)', sSource, re.S))
    lsBad = []
    iChecked = 0
    for sLine in readText(sDoc).splitlines():
        if bMarkdown:
            if not re.search(r"(?<![+\w])Shift\+[A-Za-z]\b", sLine): continue
            sCommand, sRest = sLine.strip()[:70], sLine
        else:
            if "=" not in sLine or sLine.strip().startswith(";"): continue
            sCommand, sRest = sLine.split("=", 1)
        iChecked += 1
        for sKey in re.findall(r"(?<![+\w])Shift\+([A-Za-z])\b", sRest):
            if sKey.upper() in (s.upper() for s in lsSay): continue
            lsBad.append("%s is documented on Shift+%s, which is not a Say command"
                         % (sCommand.strip(), sKey))
    for s in lsBad: logLine("HOTKEY DOC: " + s)
    if lsBad:
        return finding("hotkey doc", "fail", "%s; each is in the log" % countNoun(len(lsBad), "line"))
    return finding("hotkey doc", "pass",
                   "%s, none claiming a Shift letter that is not a Say command" %
                   countNoun(iChecked, "documented command"))


def checkInixKeys():
    """configs\\DbDo.inix [Hotkeys] names the key of every menu command it lists.

    Its keys are documentation only -- DbDo reads the descriptions and ignores
    the keys -- so nothing stopped them drifting: by 29 October 2026 thirty-odd
    lines named keys that had moved (Edit Notes on Control+F9, Invoke Script on
    Alt+V) or commands since renamed. Each line naming a menu command must carry
    that command's key, named as Hotkeys.md names it, or None for a command with
    no key. Lines for keys handled outside the menus (Home, F6 in the record
    form) name no menu command and are left alone.
    """
    sInix = os.path.join(sRoot, "configs", "DbDo.inix")
    if not os.path.isfile(sInix): return finding("inix keys", "skip", "no configs\\DbDo.inix")
    import importlib.util
    oSpec = importlib.util.spec_from_file_location("makeHotkeys", os.path.join(sRoot, "scripts", "makeHotkeys.py"))
    oMake = importlib.util.module_from_spec(oSpec); oSpec.loader.exec_module(oMake)
    sSource = readText(os.path.join(sRoot, "DbDo.cs"))
    dKeys = {}
    for sMenu, sCaption, sCommand, sExpr in re.findall(r'addItem\(mi([A-Za-z]+),\s*"([^"]*)",\s*"([^"]*)",\s*([^,]+?),', sSource):
        dKeys.setdefault(sCommand.lower(), []).append("" if "Keys.None" in sExpr else oMake.keyName(sExpr))
    # ALIASES COUNT TOO (8 November 2026): a second key given by registerLocalAlias -- Control+Slash for Hotkey
    # Summary -- may be named after the command's own key, "Alt+Shift+H or Control+Slash". A line naming the
    # command's own key alone still passes.
    dVarToCommand = dict((sVar, sCommand.lower()) for sVar, sCommand in re.findall(r'(mi[A-Za-z0-9]+)\s*=\s*addItem\(mi[A-Za-z]+,\s*"[^"]*",\s*"([^"]*)"', sSource))
    dAliases = {}
    for sExpr, sVar in re.findall(r'registerLocalAlias\(([^,]+?),\s*(mi[A-Za-z0-9]+)\)', sSource):
        if sVar in dVarToCommand: dAliases.setdefault(dVarToCommand[sVar], []).append(oMake.keyName(sExpr))
    # KEYS THE GRID ITSELF HANDLES (22 November 2026): Space toggles the mark in gridKeyDown, not as a menu key, so a
    # Space within a second of a typed letter can still go on to the ListView's own type-ahead search, and a Space on a
    # button or check box elsewhere is never taken. It is named after the menu's key, "Control+Space or Space".
    # SEMICOLON AND SLASH (24 November 2026): Mark Record and Unmark Record take FileDir's keys in the grid's key
    # handler, under the same type-ahead rule as Space, so they are named after the menu's key the same way.
    for sCommand, sEnum, sKey in (("toggle mark", "Space", "Space"), ("mark record", "OemSemicolon", "SemiColon"),
                                  ("unmark record", "OemQuestion", "Slash")):
        if re.search(r"(?:evArgs\.KeyData|key) == Keys\." + sEnum + r"\)", sSource): dAliases.setdefault(sCommand, []).append(sKey)
    lsBad = []
    iChecked = 0
    sSection = ""
    for sLine in readText(sInix).splitlines():
        sTrim = sLine.strip()
        if sTrim.startswith("["): sSection = sTrim.lower(); continue
        if sSection != "[hotkeys]" or not sTrim or sTrim.startswith(";") or "=" not in sTrim: continue
        sName, sRest = sTrim.split("=", 1)
        sName = sName.strip()
        if sName.lower() not in dKeys: continue
        iChecked += 1
        sChord = sRest.split(",", 1)[0].strip()
        lsCode = [s for s in dKeys[sName.lower()] if s]
        sWanted = " or ".join(dict.fromkeys(lsCode)) if lsCode else "None"
        # A COMMAND WHOSE ONLY KEY IS THE GRID'S (24 November 2026): Mark Record and Unmark Record have no menu key, only
        # SemiColon and Slash in the grid's own key code, so their aliases alone are what the line must name.
        lsAll = list(dict.fromkeys(lsCode + dAliases.get(sName.lower(), [])))
        sWithAliases = " or ".join(lsAll) if lsAll else sWanted
        if sChord != sWanted and sChord != sWithAliases: lsBad.append("%s says %s; DbDo.cs binds %s" % (sName, sChord or "nothing", sWithAliases))
    for s in lsBad: logLine("INIX KEY: " + s)
    if lsBad:
        return finding("inix keys", "fail", "%s; each is in the log" % countNoun(len(lsBad), "line"))
    return finding("inix keys", "pass", "%s in DbDo.inix, each with the key DbDo.cs binds" % countNoun(iChecked, "command"))


def checkSayAnswers():
    sSource = readText(os.path.join(sRoot, "DbDo.cs"))
    lsBad = []
    iChecked = 0
    for oMatch in re.finditer(r'private void (saySay\w+)\(object sender[^\n]*\n\s*\{(.*?)\n        \}', sSource, re.S):
        sName, sBody = oMatch.group(1), oMatch.group(2)
        if sName in lsLabelExempt: continue
        iChecked += 1
        # Say.say and Say.sayForced speak their first argument. speakOrShow's
        # FIRST argument is the dialog title -- not speech -- so only its second
        # is checked. Reading the first was the checker's own version of the
        # mistake it exists to catch: matching a shape instead of the thing.
        lsSpoken = re.findall(r'(?:Say\.say|Say\.sayForced)\(\s*"([^"]*)"', sBody)
        lsSpoken += re.findall(r'speakOrShow\w*\(\s*"[^"]*"\s*,\s*"([^"]*)"', sBody)
        for sText in lsSpoken:
            if sText.strip() == "": continue
            if ":" in sText: continue
            if sText.startswith("No ") or sText[0].isupper():
                lsBad.append("%s speaks %r with no label" % (sName, sText))
    for s in lsBad: logLine("ANSWER: " + s)
    if lsBad:
        return finding("say answers", "fail", "%s; each is in the log" % countNoun(len(lsBad), "answer"))
    return finding("say answers", "pass",
                   "%s answer in the <name>: <value> shape" % countNoun(iChecked, "Say command"))


# --- 4. sections that landed inside comments --------------------------------

def checkTutorialKeys():
    """Every key a tutorial teaches must be a key DbDo actually binds.

    Four tutorials taught the wrong key: Control+O for Order (it is Open),
    Control+S for Select Columns (it is Save), Control+U for Unmark, and
    Control+C for Copy Record (it copies the cell). Each was written from what
    the command does rather than from the menu that defines it. A speech history
    of the File menu showed two of them at once.

    Keys any Windows program has -- Enter, Tab, arrows, Escape, Alt on its own,
    and the dialog-wide Control+Enter -- are not DbDo's to bind and are skipped,
    along with Alt+Control+D, which the desktop shortcut owns, and the reader's
    own keys, which begin with Insert.
    """
    sSource = readText(os.path.join(sRoot, "DbDo.cs"))
    lsBound = set()
    for oMatch in re.finditer(r"(Keys\.[A-Za-z0-9]+(?:\s*\|\s*Keys\.[A-Za-z0-9]+)*)", sSource):
        lsParts = frozenset(s.strip().replace("Keys.", "").lower() for s in oMatch.group(1).split("|"))
        lsBound.add(lsParts)
    dAlias = {"control": "control", "alt": "alt", "shift": "shift", "enter": "enter",
              "pagedown": "pagedown", "pageup": "pageup", "downarrow": "down", "uparrow": "up",
              "rightarrow": "right", "leftarrow": "left", "space": "space", "backspace": "back",
              "escape": "escape", "tab": "tab", "home": "home", "end": "end", "delete": "delete",
              # Punctuation keys go by their Oem names in C# (8 October 2026: Alt+Apostrophe,
              # bound as Keys.Alt | Keys.OemQuotes, was reported as unbound).
              "apostrophe": "oemquotes", "comma": "oemcomma", "period": "oemperiod",
              "slash": "oemquestion", "semicolon": "oemsemicolon", "grave": "oemtilde",
              "minus": "oemminus", "equals": "oemplus", "backslash": "oempipe",
              "leftbracket": "oemopenbrackets", "rightbracket": "oemclosebrackets"}
    # The reader's own keys are not DbDo's to bind either. Insert plus Up Arrow
    # repeats the last line, and the first walk teaches it because every walk
    # after assumes it.
    lsFree = {"enter", "tab", "escape", "alt", "down", "up", "left", "right", "space", "back",
              "control+enter", "alt+tab", "alt+y", "alt+control+d", "alt+r", "alt+h",
              "insert+up", "insert+down", "insert+t", "insert+f12", "insert+space",
              "insert+tab", "alt+f", "alt+e", "alt+v", "alt+h", "scrolllock",
              # F10 opens the menu bar in every Windows program; DbDo does not bind it.
              "f10",
              # A DIALOG'S BUTTON LETTER (13 December 2026): Tutorial 6 presses Alt+N for Natural order in Order Records,
              # which the dialog's button gives, not DbDo's menus, as Alt+Y and Alt+R above are a dialog's.
              "alt+n"}
    lsBad = []
    iChecked = 0
    sHelp = os.path.join(sRoot, "help")
    if not os.path.isdir(sHelp):
        return finding("tutorial keys", "skip", "no help folder")
    for sName in sorted(os.listdir(sHelp)):
        if not (sName.startswith("Tutorial") and sName.endswith(".inix")): continue
        for sLine in readText(os.path.join(sHelp, sName)).splitlines():
            if not sLine.startswith("Key="): continue
            sKey = sLine[4:].strip()
            if not sKey or "+" not in sKey and len(sKey) <= 3: continue
            # Typed text is not a key: a word, a search term, a filter pattern.
            # A key has a modifier, or is one of the named keys; anything
            # else of more than three characters that has no plus sign and is
            # not a key name is something the walk types.
            if "+" not in sKey and sKey.lower() not in ("scrolllock", "escape", "enter", "space", "backspace", "delete", "insert", "home", "end", "pageup", "pagedown", "uparrow", "downarrow", "leftarrow", "rightarrow") and not re.fullmatch(r"F\d{1,2}", sKey): continue
            # A walk writes "Up Arrow", with a space, and a digit as "8"; DbDo.cs says
            # Keys.Up and Keys.D8 (8 October 2026: Insert+Up Arrow and Alt+Right Arrow
            # were reported as unbound because the space kept the alias from applying).
            lsParts = [s.strip().lower().replace(" ", "") for s in sKey.split("+")]
            lsParts = [dAlias.get(s, ("d" + s) if re.fullmatch(r"\d", s) else s) for s in lsParts]
            if "+".join(lsParts) in lsFree or (len(lsParts) == 1 and lsParts[0] in lsFree): continue
            iChecked += 1
            if frozenset(lsParts) not in lsBound:
                lsBad.append("%s teaches %s, which DbDo does not bind" % (sName, sKey))
        # HOMEWORK KEYS TOO (27 November 2026, from the release audit): walk 1's homework still said "Press Shift plus
        # Z" a day after Say Status lost its key, since only Key= lines were checked. A key a walk's homework names,
        # spoken as "Shift plus Z", is checked the same way.
        for sLine in readText(os.path.join(sHelp, sName)).splitlines():
            if not sLine.startswith("Homework="): continue
            for oSpoken in re.finditer(r"\b((?:(?:Control|Alt|Shift) plus )+(?:[A-Z]\b|F\d{1,2}\b|Semicolon|Slash|Apostrophe|Delete|Home|End))", sLine):
                lsParts = [dAlias.get(x.strip().lower(), x.strip().lower()) for x in oSpoken.group(1).split(" plus ")]
                if "+".join(lsParts) in lsFree: continue
                iChecked += 1
                if frozenset(lsParts) not in lsBound:
                    lsBad.append("%s's homework names %s, which DbDo does not bind" % (sName, oSpoken.group(1)))
    for s in lsBad: logLine("TUTORIAL KEY: " + s)
    if lsBad:
        return finding("tutorial keys", "fail", "%s; each is in the log" % countNoun(len(lsBad), "key"))
    return finding("tutorial keys", "pass", "%s taught, all bound in DbDo.cs" % countNoun(iChecked, "key"))


def checkAccessLetters():
    """Access letters within one menu, and names that hide them.

    Two things a speech history showed. First, the screen reader announced
    "Add Table, A" for an item whose letter was T: the menu items had their
    AccessibleName replaced with the caption minus its ampersand, which hides the
    mnemonic, so the reader fell back to the first letter. That fails outright.

    Second, letters repeat within a menu. Windows cycles through duplicates, so
    it is not broken, but a letter pressed once should land. File has none now;
    the larger menus have more items than the alphabet has letters, so this
    reports rather than fails, and says where.
    """
    sSource = readText(os.path.join(sRoot, "DbDo.cs"))
    lsBad = []
    if re.search(r"mi\.AccessibleName\s*=\s*sBase", sSource) or re.search(r"mi\.AccessibleName\s*=\s*sText\.Replace", sSource):
        lsBad.append("a menu item's AccessibleName is replaced, which hides its access letter")
    dMenus = {}
    for sMenu, sCaption in re.findall(r'addItem\((mi[A-Za-z]+),\s*"([^"]*)"', sSource):
        oM = re.search(r"&(.)", sCaption)
        if not oM: continue
        dMenus.setdefault(sMenu, {}).setdefault(oM.group(1).upper(), []).append(sCaption)
    lsReport = []
    for sMenu in sorted(dMenus):
        iDup = len([k for k, v in dMenus[sMenu].items() if len(v) > 1])
        if iDup:
            lsReport.append("%s %d" % (sMenu[2:], iDup))
            for k, v in sorted(dMenus[sMenu].items()):
                if len(v) > 1: logLine("LETTER: %s %s -- %s" % (sMenu[2:], k, " | ".join(v)))
    for s in lsBad: logLine("LETTER: " + s)
    # THE TWO HOMER RULES.
    #   1. A trigger letter is the FIRST letter of one of the command's words.
    #      Never a letter from the middle of a word: better no letter at all.
    #      Standing exceptions: X for a word with the "ex" sound (Export, Exit,
    #      Extract, Regex); Shift reversing a command whose name begins Un-
    #      (Control+M marks, Control+Shift+M unmarks); and Z for a toggle, since
    #      Z is sleep -- a Z key wakes a behaviour or puts it to sleep.
    #   2. In a menu, the trigger letter is the letter of the item's hotkey,
    #      when the hotkey has one.
    # A KEY FAMILY, AS THE KIT'S GATE HAS IT (10 November 2026): a key letter another command on that letter starts a
    # word with, and shares a word with this one -- Copy Append Record keeps Copy Record's C. DbDo's audit and check.py's
    # menu letters gate had judged the same rule two ways, and this one stopped a release the gate had passed.
    lFacts = []
    for sCaptionOne, sExprOne in re.findall(r'addItem\(mi[A-Za-z]+,\s*"([^"]*)",\s*"[^"]*",\s*([^,]+?),', sSource):
        lLettersOne = [k for k in re.findall(r"Keys\.([A-Za-z0-9]+)", sExprOne) if len(k) == 1 and k.isalpha()]
        sPlainOne = sCaptionOne.replace("&", "")
        lFacts.append((sPlainOne, lLettersOne[0].upper() if lLettersOne else "", set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9']*", sPlainOne))))
    def keyFamily(sLetter, sPlain):
        setWords = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9']*", sPlain))
        for sOther, sOtherLetter, setOther in lFacts:
            if sOther == sPlain or sOtherLetter != sLetter: continue
            if sLetter.lower() in [w[0] for w in setOther] and setWords & setOther: return True
        return False
    for sMenu, sCaption, sExpr in re.findall(r'addItem\((mi[A-Za-z]+),\s*"([^"]*)",\s*"[^"]*",\s*([^,]+?),', sSource):
        oAmp = re.search(r"&(.)", sCaption)
        lsLetters = [k for k in re.findall(r"Keys\.([A-Za-z0-9]+)", sExpr) if len(k) == 1 and k.isalpha()]
        sHot = lsLetters[0].upper() if lsLetters else ""
        sPlain = sCaption.replace("&", "")
        lsInitials = [w[0].upper() for w in re.findall(r"[A-Za-z][A-Za-z0-9']*", sPlain)]
        bSoundX = sHot == "X" and re.search(r"[Ee]x", sPlain)
        bUnShift = sHot and "Shift" in sExpr and re.search(r"\bUn" + sHot.lower(), sPlain, re.I)
        # Z is for sleep: a toggle that puts a behaviour to sleep or wakes it.
        # Z has two documented associations. A toggle: Z is sleep, catching some
        # Z's, so a Z key wakes a behavior or puts it to sleep. And Status: Z is
        # the bottom of the alphabet, and the status bar is the bottom of the
        # window.
        bSleepZ = sHot == "Z" and re.search(r"\b(toggle|status)\b", sPlain, re.I)
        # V is the sound in Invoke (9 November 2026, Jamal's Alt+V for Invoke Script): like X for the "ex" sound, V may
        # stand for a word with "voke" in it, Invoke Script and Say Invoke Script, mid-word when it must be.
        # THE SCRIPT FAMILY (22 November 2026): Edit Script moved to Alt+Shift+V on 21 November, beside Invoke Script on
        # Alt+V, as in EdSharp; Shift added to the family's V edits the script that V invokes, so V stands for Script
        # here as it does for Invoke.
        bSoundV = sHot == "V" and re.search(r"voke|\bScript\b", sPlain, re.I)
        # NO EXEMPTION FOR H (30 November 2026, Jamal: "Control+Shift+H should have a command name where the letter H is
        # the initial letter of one of its words"). An exemption here let Preview Markdown in Web Browser keep a name with
        # no H word; the command is now Browse HTML, so the rule holds without one. bHtmlH stays False, for the record.
        bHtmlH = False
        # Z FOR UNDO (29 November 2026): Control+Z is Windows' own undo key in every program, the kind of mainstream
        # convention the suite keeps (Control+P plays media, Control+Slash lists keys). Undo Delete takes it, so Z starts
        # none of its words; scoped to Control+Z on a command whose name begins with Undo.
        bUndoZ = sHot == "Z" and "Control" in sExpr and "Shift" not in sExpr and "Alt" not in sExpr and sPlain.startswith("Undo")
        bSoundX = bSoundX or bSleepZ or bSoundV or bHtmlH or bUndoZ
        if oAmp:
            iAt = sCaption.index("&")
            bStart = iAt == 0 or not sCaption[iAt - 1].isalnum()
            if not bStart and not (bSoundX or bUnShift):
                lsBad.append("%s: %s puts its letter mid-word" % (sMenu[2:], sPlain))
            if sHot and oAmp.group(1).upper() != sHot:
                lsBad.append("%s: %s has letter %s but hotkey letter %s" % (sMenu[2:], sPlain, oAmp.group(1).upper(), sHot))
        if sHot and sHot not in lsInitials and not (bSoundX or bUnShift) and not keyFamily(sHot, sPlain):
            lsBad.append("%s: %s is bound to %s, and %s starts none of its words"
                         % (sMenu[2:], sPlain, sExpr.replace("Keys.", "").strip(), sHot))
    for s in lsBad: logLine("LETTER: " + s)
    if lsBad:
        return finding("access letters", "fail", "%s; each is in the log" % countNoun(len(lsBad), "rule break"))
    return finding("access letters", "pass",
                   "no hidden letters; repeated letters by menu: " + (", ".join(lsReport) if lsReport else "none"))


def checkAccessibleNames():
    """An accessible name must not repeat words the control already carries.

    This is the mechanism behind years of doubled speech in these programs: a
    list box labelled "&Fields:" whose AccessibleName is also "Fields" is named
    twice, and every reader says it twice. FileDir found forty-eight of them in
    one file; DbDo had nineteen.

    So: every AccessibleName literal is compared, letters and digits only,
    against every caption and label literal in the same file. A match fails.
    A name that matches nothing is the good case -- a control with no words of
    its own, such as the records grid.
    """
    sSource = readText(os.path.join(sRoot, "DbDo.cs"))
    def flat(s): return "".join(c.lower() for c in s if c.isalnum())
    lsCaptions = set(flat(m.group(1)) for m in re.finditer(r'\.Text\s*=\s*"([^"]{2,60})"', sSource))
    lsBad = []
    iChecked = 0
    for oMatch in re.finditer(r'(\w+)\.AccessibleName\s*=\s*"([^"]{2,60})"', sSource):
        iChecked += 1
        if flat(oMatch.group(2)) in lsCaptions:
            lsBad.append("%s is named %r, which is already a caption or label"
                         % (oMatch.group(1), oMatch.group(2)))
    for s in lsBad: logLine("NAME: " + s)
    if lsBad:
        return finding("accessible names", "fail", "%s; each is in the log" % countNoun(len(lsBad), "duplicate"))
    return finding("accessible names", "pass", "%s, none repeating a caption" % countNoun(iChecked, "accessible name"))


def checkSections():
    lsBad = []
    iChecked = 0
    for sDirPath, lsDirs, lsNames in os.walk(sRoot):
        for sName in sorted(lsNames):
            if not sName.lower().endswith((".iss", ".inix")): continue
            iChecked += 1
            sPath = os.path.join(sDirPath, sName)
            for iLine, sLine in enumerate(readText(sPath).splitlines(), 1):
                sTrim = sLine.strip()
                if sTrim.startswith(";") or sTrim.startswith("//"): continue
                # THE RULE, stated precisely rather than approximately: a line
                # that OPENS a section heading must contain nothing else. A
                # comment that mentions [Files] in a sentence is fine and common;
                # a heading with a sentence trailing off it is what a
                # substring-anchored insertion leaves behind, and it is what
                # broke JobTrail.inix.
                if sTrim.startswith("[") and not re.match(r"^\[[^\]]+\]$", sTrim):
                    lsBad.append("%s line %d: %s" % (sName, iLine, sTrim[:70]))
    for s in lsBad: logLine("SECTION: " + s)
    if lsBad:
        return finding("sections", "fail", "%s look like a spliced comment" % countNoun(len(lsBad), "line"))
    return finding("sections", "pass", "%s have no section heading spliced into a comment" %
                   countNoun(iChecked, "file"))


def checkTutorials():
    """Every tutorial script has a title, steps, and something spoken in each.

    Writing the tutorials is what found half the inconsistencies this week, so
    the scripts are worth keeping honest: a step with no Say is a step nobody
    can follow, and a script with no [about] Title has no name in the feed.
    """
    sHelp = os.path.join(sRoot, "help")
    lsBad = []
    iChecked = 0
    if not os.path.isdir(sHelp):
        return finding("tutorials", "skip", "no help folder")
    for sName in sorted(os.listdir(sHelp)):
        if not (sName.startswith("Tutorial") and sName.endswith(".inix")): continue
        iChecked += 1
        sText = readText(os.path.join(sHelp, sName))
        if not re.search(r"^\[about\]\s*$", sText, re.M):
            lsBad.append("%s has no [about] section" % sName)
        if not re.search(r"^Title=", sText, re.M):
            lsBad.append("%s has no Title" % sName)
        lsSteps = re.split(r"^\[step\]\s*$", sText, flags=re.M)[1:]
        if len(lsSteps) < 3:
            lsBad.append("%s has %s" % (sName, countNoun(len(lsSteps), "step")))
        for i, sStep in enumerate(lsSteps, 1):
            # A step needs SOMETHING spoken: narration, or a key the screen
            # reader answers. A step that is only a keystroke and its answer --
            # arrowing to the next checkbox -- is the succinct form and is right;
            # making the narrator say "arrow down" every time is padding.
            bSay = re.search(r"^Say=\S", sStep, re.M) is not None
            bAnswer = re.search(r"^Key=\S", sStep, re.M) is not None and re.search(r"^Hear=\S", sStep, re.M) is not None
            if not (bSay or bAnswer):
                lsBad.append("%s step %d says nothing" % (sName, i))
    for s in lsBad: logLine("TUTORIAL: " + s)
    if lsBad:
        return finding("tutorials", "fail", "%s; each is in the log" % countNoun(len(lsBad), "problem"))
    return finding("tutorials", "pass", "%s, each with a title and at least 3 steps" %
                   countNoun(iChecked, "tutorial"))


def checkMarkedValue():
    """ONE VALUE FOR MARKED (27 November 2026, from the release audit). DbDo wrote marked as 1 in Mark Record and as
    'true' in Mark over a range and Toggle Marks, and Filter Records tested only 'true', so marks went missing from
    filters and reports. Every writer must write 1 or 0, no SQL in DbDo.cs may test marked against the text 'true'
    alone, and every template report that filters on marked must test the number."""
    lsBad = []
    sSource = readText(os.path.join(sRoot, "DbDo.cs"))
    for iLine, sLine in enumerate(sSource.split("\n"), 1):
        if sLine.strip().startswith("//"): continue
        if re.search(r'MarkedColumn,\s*[^;]*"(true|false)"', sLine, re.I):
            lsBad.append("DbDo.cs line %d writes marked as a word: %s" % (iLine, sLine.strip()[:90]))
        if re.search(r"marked\s*(=|<>)\s*'true'", sLine, re.I) and "1 OR" not in sLine:
            lsBad.append("DbDo.cs line %d tests marked against 'true' alone: %s" % (iLine, sLine.strip()[:90]))
    iReports = 0
    sTemplates = os.path.join(sRoot, "templates")
    for sDirPath, lsDirs, lsNames in os.walk(sTemplates):
        for sName in lsNames:
            # Report files (11 December 2026) say "filter: ..." in their front matter; a report.inix not yet turned, "@filter = ...".
            if sName.lower() != "report.inix" and not (sName.lower().startswith("report-") and sName.lower().endswith(".md")): continue
            for iLine, sLine in enumerate(readText(os.path.join(sDirPath, sName)).split("\n"), 1):
                if re.match(r"\s*(@filter\s*=|filter\s*:).*\bmarked\b", sLine, re.I):
                    iReports += 1
                    if re.search(r"'true'|\btrue\b", sLine, re.I):
                        lsBad.append("%s line %d filters marked by a word: %s" % (os.path.relpath(os.path.join(sDirPath, sName), sRoot), iLine, sLine.strip()))
    for s in lsBad: logLine("MARKED: " + s)
    if lsBad:
        return finding("marked", "fail", "%s break the rule that marked is 1 or 0" % countNoun(len(lsBad), "line"))
    return finding("marked", "pass", "marked is written as 1 or 0, and %s filter it as a number" % countNoun(iReports, "report"))


def usage(bBad):
    """What this script does, and what it accepts: nothing.

    An audit invoked with an argument it ignores is an audit somebody thinks
    they configured. It takes no options, so it says so and stops.
    """
    print("auditPatterns.py -- check DbDo's source, tutorials and keys against")
    print("the rules that are easy to break and hard to notice.")
    print("")
    print("It takes no options. Run it from anywhere:  scripts\\auditPatterns")
    print("It writes logs\\DbDo-audit-<date>-<time>.log beside the project.")
    return 2 if bBad else 0


def main():
    if len(sys.argv) > 1:
        bHelp = sys.argv[1].lower() in ("-h", "--help", "/?", "help")
        if not bHelp: print("auditPatterns takes no options, and %r is not one." % sys.argv[1])
        return usage(not bHelp)
    global oLog
    oLog = open(sLogPath, "w", encoding="utf-8")
    logLine("auditPatterns started %s" % datetime.datetime.now().isoformat(" ", "seconds"))
    # WHICH AUDIT RAN (10 November 2026): a release stopped twice on a rule this script had been fixed to accept, and the
    # log could not say whether the fixed copy was the one that ran. It says so now: this file's date, and its rules.
    try:
        sSelf = os.path.abspath(__file__)
        logLine("Script: %s, %d bytes, dated %s; rules: key family (10 November 2026)" % (sSelf, os.path.getsize(sSelf),
            datetime.datetime.fromtimestamp(os.path.getmtime(sSelf)).isoformat(" ", "seconds")))
    except Exception as exceptionError: logLine("Script: could not be described: %s" % exceptionError)
    logLine("Project: %s" % sRoot)
    logLine("Python: %s" % sys.version.replace("\n", " "))

    checkLabels()
    checkDuplicateMembers()
    checkShadowedKit()
    checkSayLayer()
    checkHotkeyDoc()
    checkInixKeys()
    checkSayAnswers()
    checkSections()
    checkTutorials()
    checkTutorialKeys()
    checkAccessLetters()
    checkAccessibleNames()
    checkMarkedValue()

    iFailed = len([t for t in lsFindings if t[1] == "fail"])
    iPassed = len([t for t in lsFindings if t[1] == "pass"])
    print("%s passed, %s failed." % (countNoun(iPassed, "check"), countNoun(iFailed, "check")))
    for sCheck, sVerdict, sEvidence in lsFindings:
        if sVerdict == "fail": print("  failed: %s -- %s" % (sCheck, sEvidence))
    if iFailed: print("The detail is in %s." % os.path.basename(sLogPath))
    logLine("Finished %s" % datetime.datetime.now().isoformat(" ", "seconds"))
    oLog.close()
    return 1 if iFailed else 0


if __name__ == "__main__":
    sys.exit(main())
