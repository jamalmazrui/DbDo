"""watchTemplates.py -- says which step changed a template database, so a build that keeps rewriting one can be traced.

WHY (7 December 2026). One build_release committed new copies of BlindCreations.db, BlindSkills.db and WCAG.db although
nothing in them was meant to change, and the next build rebuilt BlindSkills and the installer because the database was
"changed since it was made". One cause was found and fixed (the library step stamped its version in after the
template's fingerprint was recorded); this watch, by Jamal's rule of test-and-learn cycles, shows in the next logs
whether any other step still writes a template, by naming the step that ran just before a change was seen.

    python scripts\\watchTemplates.py <label>

Each run hashes every templates\\<root>\\<root>.db under 50 MB, compares the hashes with the previous run's, kept in
work\\templateWatch.json, and writes one line per change to logs\\DbDo-watchTemplates-<date>.log, appending through the
day: "<label>: BlindSkills.db changed since <previous label>". It never fails a build: any error is logged and it exits 0.
"""

import datetime, glob, hashlib, json, os, sys

iMaxBytes = 50 * 1024 * 1024


def fileSha(sPath):
    oHash = hashlib.sha256()
    with open(sPath, "rb") as oFile:
        for bBlock in iter(lambda: oFile.read(1 << 20), b""): oHash.update(bBlock)
    return oHash.hexdigest()


def main():
    sLabel = " ".join(sys.argv[1:]) or "unnamed"
    sProject = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sStore = os.path.join(sProject, "work", "templateWatch.json")
    sLog = os.path.join(sProject, "logs", "DbDo-watchTemplates-%s.log" % datetime.date.today().strftime("%Y%m%d"))
    os.makedirs(os.path.dirname(sStore), exist_ok=True)
    os.makedirs(os.path.dirname(sLog), exist_ok=True)
    lsLines = []
    try:
        dOld = {}
        if os.path.isfile(sStore):
            with open(sStore, encoding="utf-8") as oFile: dOld = json.load(oFile)
        dNew = {"label": sLabel, "when": datetime.datetime.now().isoformat(timespec="seconds"), "hashes": {}}
        for sPath in sorted(glob.glob(os.path.join(sProject, "templates", "*", "*.db"))):
            sName = os.path.basename(sPath)
            if os.path.splitext(sName)[0] != os.path.basename(os.path.dirname(sPath)) or os.path.getsize(sPath) > iMaxBytes: continue
            dNew["hashes"][sName] = fileSha(sPath)
        dPrevious = dOld.get("hashes", {})
        lsChanged = [s for s in sorted(dNew["hashes"]) if s in dPrevious and dPrevious[s] != dNew["hashes"][s]]
        sSince = "%s (%s)" % (dOld.get("label", "no earlier watch"), dOld.get("when", "?"))
        lsLines.append("%s %s: %d databases watched; %s since %s" % (dNew["when"], sLabel, len(dNew["hashes"]),
                       ("changed: " + ", ".join(lsChanged)) if lsChanged else "none changed", sSince))
        with open(sStore, "w", encoding="utf-8") as oFile: json.dump(dNew, oFile, indent=1)
    except Exception as oError:
        lsLines.append("%s %s: the watch could not run: %s" % (datetime.datetime.now().isoformat(timespec="seconds"), sLabel, oError))
    with open(sLog, "a", encoding="utf-8-sig" if not os.path.isfile(sLog) else "utf-8", newline="") as oFile:
        for sLine in lsLines: oFile.write(sLine + "\r\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
