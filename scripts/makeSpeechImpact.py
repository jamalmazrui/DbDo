r"""makeSpeechImpact.py -- builds templates\SpeechImpact\SpeechImpact.db: speeches with a documented effect on what
happened next, each with its original recording to play, its whole text to read offline, what it can fairly be said to
have done, the limits of that claim, and the evidence for it.

WHY (3 December 2026, Jamal: "extend and incorporate this optional db from ChatGPT work"). ChatGPT made the first
SpeechImpact.db for him that day: eight U.S. addresses from 1933 to 1965 -- Roosevelt's first fireside chat, the Four
Freedoms and Day of Infamy, Truman on Greece and Turkey, Marshall at Harvard, Kennedy on Cuba and at American
University, and Johnson on voting rights -- with twelve sources, a direct recording for each that answered when checked,
and each text in full. Its test for entry is the useful part: a speech is in for a documented effect, such as a named
person's response or an institution's recorded step, and never for fame alone; each claim carries its qualification.
This script builds it the DbDo way, from the lists in data\SpeechImpact, and extends it with three speeches whose effect
an institution records: Eisenhower's Atoms for Peace (the IAEA traces its founding to it), Kennedy's message on urgent
national needs (NASA records that Mercury, Gemini and Apollo were designed to meet its Moon goal), and Kennedy's report
on civil rights (the Library of Congress and the National Archives trace the Civil Rights Act of 1964 to the bill it
announced).

THE SOURCES, data\SpeechImpact:
    speeches.tsv        one speech a line: code, date, speaker, title, the kind of effect and of evidence, the effect, its
                        qualification, the recording's page, its access, the recording itself, the text's source, and for a
                        speech whose text is fetched, its first words
    sources.tsv         the evidence: code, the speech it supports, title, publisher, kind, url and a note
    comparisons.tsv     pairs of speeches worth setting side by side, and why
    transcripts\<code>.md   each speech's whole text
    PlaybackChecks.json what each recording's address answered, and when

TEST AND LEARN (Jamal's rule of 25 November 2026). Two things are checked on his computer, since this sandbox cannot
reach the sites. A recording with no answer on file, or one older than 30 days, is asked for its first 8 KB; only one
that answers with sound or video is offered to Play Media, and a speech whose recording has never answered is left out,
since the collection's rule is a recording for every speech. A speech whose text is not yet in transcripts\ has it taken
from the Miller Center's free archive of presidential speeches (data.millercenter.org, public domain), downloaded once
into data\SpeechImpact\cache; the text is kept only when it begins with the words speeches.tsv expects. The log names
what each check found, so the next build can be taught from it.

THE TABLES. speeches and citations, as DbDo keeps any table. A speech's notes hold its effect, its qualification and its
whole text, so the question mark reads the speech and Control+Shift+H shows it as a web page; its url is the archive's
page for the recording, and stream_url the recording Play Media plays. maps links each speech to its evidence and to the
speeches it compares with.

    scripts\makeSpeechImpact [--due] [--offline]

--offline checks and fetches nothing. The log goes to logs\DbDo-makeSpeechImpact-<stamp>.log. Exit code 0, or 1 when
the database could not be built.
"""

import csv, datetime, html, io, json, os, re, sys, tarfile, time, traceback, urllib.error, urllib.request

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore

iCheckDays, iHeadBytes, iMinimumText, iTimeout = 30, 8192, 500, 60
sSources = os.path.join(kbCore.sProject, "data", "SpeechImpact")
sTexts = os.path.join(sSources, "transcripts")
sChecks = os.path.join(sSources, "PlaybackChecks.json")
sCache = os.path.join(sSources, "cache")
sMillerArchive = os.path.join(sCache, "miller_center_speeches.tgz")
sMillerUrl = "https://data.millercenter.org/miller_center_speeches.tgz"
sAgent = "DbDo-makeSpeechImpact/1.0 (+https://github.com/JamalMazrui/DbDo)"
lsSourceFiles = ["speeches.tsv", "sources.tsv", "comparisons.tsv", "PlaybackChecks.json"]

dSpecs = {
    "speeches": (["title", "speaker", "date", "impact_type", "evidence_grade", "impact", "qualification", "access",
                  "stream_url", "transcript_url"], ["title", "speaker", "date"], ["title", "date"]),
    "citations": (["title", "publisher", "kind"], ["title", "publisher"], ["title", "publisher"]),
}
dIds = {"speeches": "speech_id", "citations": "citation_id"}
dTypes = {"access": "TEXTMEMO", "date": "TEXTDATE", "evidence_grade": "TEXTLINE", "impact": "TEXTMEMO", "impact_type": "TEXTLINE",
          "kind": "TEXTLINE", "publisher": "TEXTLINE", "qualification": "TEXTMEMO", "speaker": "TEXTLINE", "stream_url": "TEXTLINE",
          "title": "TEXTLINE", "transcript_url": "TEXTLINE"}
dGrades = {
    "Documented contribution": "A credible source connects the speech to an outcome, alongside other causes.",
    "Documented institutional step": "The speech itself formally asks for or announces a specific action, and an institution's response is on record.",
    "Documented uptake": "A named person or body later responds to, uses or carries out the speech, and says so.",
}
dKinds = {
    "compare_with": "Another speech to set beside this one; the link's notes say why.",
    "has_evidence": "A source that documents the speech's effect.",
}
dDescriptions = {
    ("*", ""): "Speeches with a documented effect on what happened next. Each has its original recording, its whole text, what it can fairly be said to have done, the limits of that claim, and the evidence. Start in speeches.",
    ("speeches", ""): "One speech a record, oldest first. Play Media (Control+P) plays its recording; the question mark reads its effect and its whole text; Enter goes to its evidence and to speeches worth comparing.",
    ("citations", ""): "The evidence: histories, records and documents that show what each speech did. Control+Shift+U opens one.",
    ("speeches", "title"): "The speech's title.",
    ("speeches", "speaker"): "Who gave it. Control+F2 lists them.",
    ("speeches", "date"): "When it was given.",
    ("speeches", "impact_type"): "The kind of effect, such as a diplomatic response or a policy adopted. Control+F2 lists them.",
    ("speeches", "evidence_grade"): "What kind of link the sources support. Control+F2 lists them.",
    ("speeches", "impact"): "What the speech can be said to have done, as the sources document it.",
    ("speeches", "qualification"): "The limits of that claim, and the other causes.",
    ("speeches", "access"): "Where the recording plays from, and what is known of its rights.",
    ("speeches", "stream_url"): "The recording itself. Play Media (Control+P) plays it.",
    ("speeches", "transcript_url"): "The published edition the text comes from.",
    ("citations", "title"): "The source's title.",
    ("citations", "publisher"): "Who publishes it. Control+F2 lists them.",
    ("citations", "kind"): "Primary document, contemporary response or history. Control+F2 lists them.",
}

dCompanions = {
    "SpeechImpact.inix": """; SpeechImpact.inix -- how this database opens, and how each table is heard.
;
; SPEECHIMPACT. Speeches with a documented effect on what happened next. The window opens on speeches, oldest first.
; Play Media (Control+P) plays a speech's original recording; mark several with Control+Space to play them in turn. The
; question mark reads its effect, the limits of that claim, and its whole text; Control+Shift+H shows the same as a web
; page. Enter goes to its evidence and to the speeches worth comparing it with, and Backspace comes back.
; Control+Shift+U opens the archive's page for the recording, or a source's own page.
;
; scripts\\makeSpeechImpact in DbDo's development folder builds this database and writes this file.

[Database]
; A REFERENCE DATABASE: rebuilt from its lists, so the copy DbDo opens follows each newer build.
FollowTemplate = yes

InitialTable = speeches

[Table:speeches]

SelectFields = title, speaker, date
OrderFields = date

[Table:citations]

SelectFields = title, publisher, kind
OrderFields = title
""",
    "report.inix": """; Report definitions for the SpeechImpact template. Run them with Run Report (Alt+Shift+R).

FileTask = report

; Every speech, oldest first, with what it did and the limits of that claim.
[speeches_by_date]
@table = speeches
@sort = date
header = \"\"\"
# Speech Impact
\"\"\"
detail = \"\"\"
## $title -- $speaker, $date

$impact_type: $evidence_grade

$impact

$qualification
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "speech" : "speeches" }}.**
\"\"\"
""",
    "Impact-Index.sql": """-- Impact-Index.sql -- every speech by the kind of effect it had, then by date.

SELECT title, speaker, date, impact_type, evidence_grade
FROM speeches
ORDER BY impact_type, date;
""",
    "Find-Transcript.sql": """-- Find-Transcript.sql -- speeches whose words include freedom, best match first, with the passage.
-- Change the word after MATCH to search for another.

SELECT s.title, s.speaker, s.date, snippet(speeches_fts, -1, '', '', ' ... ', 20) AS passage
FROM speeches_fts JOIN speeches s ON s.speech_id = speeches_fts.rowid
WHERE speeches_fts MATCH 'freedom'
ORDER BY rank, s.date;
""",
    "Source-Trail.sql": """-- Source-Trail.sql -- each speech with the evidence for its effect.

SELECT s.title AS speech, c.title AS source, c.publisher, c.kind, c.url
FROM speeches s
JOIN maps m ON m.tbl1 = 'speeches' AND m.prime1 = s.prime AND m.kind = 'has_evidence' AND m.tbl2 = 'citations'
JOIN citations c ON c.prime = m.prime2
ORDER BY s.date, c.title;
""",
    "Diplomatic-Responses.dbdo": """; Diplomatic-Responses.dbdo -- the speeches another government answered.

table = speeches
where = impact_type = 'Diplomatic response'
order = date
""",
}


def readRows(sName):
    with io.open(os.path.join(sSources, sName), encoding="utf-8-sig", newline="") as oFile:
        return list(csv.DictReader(oFile, delimiter="|"))


def readJson(sPath, vDefault):
    try: return json.loads(io.open(sPath, encoding="utf-8-sig").read())
    except (OSError, ValueError): return vDefault


def writeJson(sPath, vValue):
    io.open(sPath + ".part", "w", encoding="utf-8", newline="\n").write(json.dumps(vValue, indent=2, ensure_ascii=False) + "\n")
    os.replace(sPath + ".part", sPath)
    return True


def today():
    return datetime.date.today().isoformat()


def probe(sUrl, oKb):
    """The first bytes of a recording: {url, status, type, bytes, ok, checked}. ok means it answered with sound or video."""
    dResult = {"url": sUrl, "checked": today(), "ok": False}
    try:
        oRequest = urllib.request.Request(sUrl, headers={"User-Agent": sAgent, "Range": "bytes=0-%d" % (iHeadBytes - 1)})
        with urllib.request.urlopen(oRequest, timeout=iTimeout) as oResponse:
            binBody = oResponse.read(iHeadBytes)
            dResult.update(status=oResponse.status, type=oResponse.headers.get("Content-Type", ""), bytes=len(binBody),
                           range=oResponse.headers.get("Content-Range", ""))
    except urllib.error.HTTPError as oError:
        dResult.update(status=oError.code, reason="HTTP %d" % oError.code)
    except Exception as oError:
        dResult.update(status=0, reason=str(oError)[:200])
    sType = dResult.get("type", "").lower()
    dResult["ok"] = dResult.get("status") in (200, 206) and dResult.get("bytes", 0) > 0 and (sType.startswith(("audio/", "video/")) or "ogg" in sType or sType == "application/octet-stream")
    oKb.log("PROBE %s: %s %s, %s bytes, %s" % (sUrl, dResult.get("status"), dResult.get("type", ""), dResult.get("bytes", 0), "plays" if dResult["ok"] else dResult.get("reason", "not sound or video")))
    time.sleep(1)
    return dResult


def checkRecordings(lSpeeches, bOffline, oKb):
    """Each speech's recording, checked when it has no answer on file or its answer is older than iCheckDays. Answers
    {code: url that plays}, and keeps every answer in PlaybackChecks.json."""
    dChecks = readJson(sChecks, {})
    dPlays, iAsked = {}, 0
    sStale = (datetime.date.today() - datetime.timedelta(days=iCheckDays)).isoformat()
    for dRow in lSpeeches:
        sCode, sUrl = dRow["code"], dRow["stream_url"]
        lAnswers = dChecks.setdefault(sCode, [])
        dLast = next((d for d in lAnswers if d.get("url") == sUrl), None)
        # ChatGPT's answers of 3 December 2026 carry no date: they count as that day's.
        if dLast and not dLast.get("checked"): dLast["checked"] = "2026-12-03"
        # A recording that has never answered is asked again on every build; one that answered, once its answer ages.
        if not bOffline and (dLast is None or not dLast.get("ok") or dLast.get("checked", "") < sStale):
            dNew = probe(sUrl, oKb)
            iAsked += 1
            if dLast is None: lAnswers.insert(0, dNew)
            # A recording that answered before and fails now keeps its last good answer for this build; the log says so.
            elif dNew["ok"] or not dLast.get("ok"): lAnswers[lAnswers.index(dLast)] = dNew
            else: oKb.log("PROBE %s failed now, but answered on %s; kept for this build" % (sCode, dLast.get("checked")))
            dLast = next(d for d in lAnswers if d.get("url") == sUrl)
        if dLast and dLast.get("ok"): dPlays[sCode] = sUrl
        else: oKb.log("RECORDING %s: %s" % (sCode, "never checked; run without --offline" if dLast is None else "did not answer with sound or video"))
    if iAsked: writeJson(sChecks, dChecks)
    oKb.log("RECORDINGS %d of %d play; %d asked this build" % (len(dPlays), len(lSpeeches), iAsked))
    return dPlays


def millerSpeeches(bOffline, oKb):
    """The Miller Center's archive as [(date, title, text)], downloaded once into the cache; [] when it cannot be had."""
    if not os.path.isfile(sMillerArchive):
        if bOffline: return []
        oKb.say("Downloading the Miller Center's archive of presidential speeches, once, for the speech texts.")
        os.makedirs(sCache, exist_ok=True)
        try:
            oRequest = urllib.request.Request(sMillerUrl, headers={"User-Agent": sAgent})
            with urllib.request.urlopen(oRequest, timeout=300) as oResponse, io.open(sMillerArchive + ".part", "wb") as oFile:
                while True:
                    binChunk = oResponse.read(1 << 20)
                    if not binChunk: break
                    oFile.write(binChunk)
            os.replace(sMillerArchive + ".part", sMillerArchive)
            oKb.log("MILLER downloaded %s: %d bytes" % (sMillerUrl, os.path.getsize(sMillerArchive)))
        except Exception as oError:
            oKb.log("MILLER download failed: %s" % oError)
            return []
    lFound, bShown = [], False
    try:
        with tarfile.open(sMillerArchive, "r:*") as oTar:
            for oMember in oTar:
                if not oMember.isfile() or not oMember.name.lower().endswith(".json"): continue
                try: dItem = json.loads(oTar.extractfile(oMember).read().decode("utf-8", "replace"))
                except ValueError: continue
                if not isinstance(dItem, dict): continue
                # THE FIELDS ARE NOT DOCUMENTED (data.millercenter.org names none), so the first file's are logged, the
                # text is the field named transcript or else the longest, and the date is read from the field named date.
                if not bShown:
                    oKb.log("MILLER fields of %s: %s" % (oMember.name, ", ".join("%s (%s)" % (k, type(v).__name__) for k, v in dItem.items())))
                    bShown = True
                sText = dItem.get("transcript") if isinstance(dItem.get("transcript"), str) else max((v for v in dItem.values() if isinstance(v, str)), key=len, default="")
                lFound.append((dateOf(str(dItem.get("date", ""))), str(dItem.get("title", "")), sText))
    except (OSError, tarfile.TarError) as oError:
        oKb.log("MILLER archive unreadable: %s" % oError)
        return []
    oKb.log("MILLER %d speeches read from %s" % (len(lFound), sMillerArchive))
    return lFound


def dateOf(sText):
    """An ISO date from the archive's date, whether 1961-05-25..., or May 25, 1961."""
    oMatch = re.match(r"\s*(\d{4}-\d{2}-\d{2})", sText)
    if oMatch: return oMatch.group(1)
    for sFormat in ("%B %d, %Y", "%b %d, %Y", "%m/%d/%Y"):
        try: return datetime.datetime.strptime(sText.strip(), sFormat).date().isoformat()
        except ValueError: pass
    return ""


def plainText(sText):
    """The archive's text as plain paragraphs: tags taken out, entities read, one blank line between paragraphs."""
    sText = re.sub(r"(?i)<\s*br\s*/?>", "\n", sText)
    sText = re.sub(r"(?i)</\s*p\s*>|<\s*p[^>]*>", "\n\n", sText)
    sText = html.unescape(re.sub(r"<[^>]+>", "", sText)).replace("\r\n", "\n").replace("\r", "\n")
    lsParas = [re.sub(r"[ \t]+", " ", s).strip() for s in re.split(r"\n\s*\n|\n", sText)]
    return "\n\n".join(s for s in lsParas if s) + "\n"


def words(sText):
    return re.findall(r"[a-z0-9]+", (sText or "").lower())


def fillTexts(lSpeeches, bOffline, oKb):
    """The whole text of each speech that has none yet in transcripts\\, from the Miller Center's archive, kept only when
    it begins as speeches.tsv says it should."""
    lMissing = [d for d in lSpeeches if not os.path.isfile(os.path.join(sTexts, d["code"] + ".md"))]
    if not lMissing: return 0
    lMiller = millerSpeeches(bOffline, oKb)
    iFilled = 0
    for dRow in lMissing:
        lsOpening = words(dRow.get("opening"))[:6]
        lCandidates = [t for t in lMiller if t[0] == dRow["date"]]
        dPick = None
        for sDate, sTitle, sText in lCandidates:
            sPlain = plainText(sText)
            if lsOpening and words(sPlain)[:len(lsOpening)] == lsOpening and len(sPlain) >= iMinimumText:
                dPick = (sTitle, sPlain)
                break
        oKb.log("TEXT %s: %s on %s in the archive (%s)%s" % (dRow["code"], kbCore.plural(len(lCandidates), "speech", "speeches"), dRow["date"],
                "; ".join("%s, begins %s" % (t[1], " ".join(words(plainText(t[2]))[:8])) for t in lCandidates) or "none",
                "; kept %s" % dPick[0] if dPick else "; none begins with the words expected: " + " ".join(lsOpening)))
        if not dPick: continue
        os.makedirs(sTexts, exist_ok=True)
        io.open(os.path.join(sTexts, dRow["code"] + ".md"), "w", encoding="utf-8", newline="\n").write(dPick[1])
        iFilled += 1
    if iFilled: oKb.say("%s taken from the Miller Center's archive." % kbCore.plural(iFilled, "speech text"))
    return iFilled


def build(oKb, bOffline):
    lSpeeches, lCitations, lPairs = readRows("speeches.tsv"), readRows("sources.tsv"), readRows("comparisons.tsv")
    oKb.log("SOURCES %d speeches, %d citations, %d comparisons" % (len(lSpeeches), len(lCitations), len(lPairs)))
    fillTexts(lSpeeches, bOffline, oKb)
    dPlays = checkRecordings(lSpeeches, bOffline, oKb)
    oDb = oKb.newDatabase()
    for sTable, (lsFields, lsLook, lsPrime) in dSpecs.items(): oKb.table(oDb, sTable, dIds[sTable], lsFields, lsLook, lsPrime, dTypes)
    oDb.execute('CREATE INDEX "idx_speeches_date" ON speeches (date)')
    dPrimes, lsLeftOut = {}, []
    for dRow in lSpeeches:
        sCode = dRow["code"]
        sPath = os.path.join(sTexts, sCode + ".md")
        sText = io.open(sPath, encoding="utf-8-sig").read().strip() if os.path.isfile(sPath) else ""
        # THE COLLECTION'S RULE: a recording to play and the whole text to read, for every speech.
        if sCode not in dPlays or len(sText) < iMinimumText:
            lsWhy = (["no recording that plays"] if sCode not in dPlays else []) + (["no text yet"] if len(sText) < iMinimumText else [])
            lsLeftOut.append("%s (%s)" % (dRow["title"], " and ".join(lsWhy)))
            continue
        sNotes = ("## What it did\n\n%s\n\n*%s: %s*\n\n## The limits of that claim\n\n%s\n\n## Recording\n\n%s\n\n## Text\n\n"
                  "From [the published edition](%s); a published text can differ from the delivery in wording, and leaves out "
                  "applause and introductions.\n\n%s\n") % (dRow["impact"], dRow["evidence_grade"], dGrades.get(dRow["evidence_grade"], ""),
                                                           dRow["qualification"], dRow["access"], dRow["transcript_url"], sText)
        dValues = {"title": dRow["title"], "speaker": dRow["speaker"], "date": dRow["date"], "impact_type": dRow["impact_type"],
                   "evidence_grade": dRow["evidence_grade"], "impact": dRow["impact"], "qualification": dRow["qualification"],
                   "access": dRow["access"], "stream_url": dPlays[sCode], "transcript_url": dRow["transcript_url"],
                   "url": dRow["recording_page"], "notes": sNotes,
                   "tags": "\n".join((dRow["speaker"], dRow["impact_type"], dRow["evidence_grade"], dRow["date"][:3] + "0s"))}
        dPrimes["speeches", sCode] = oDb.execute('INSERT INTO speeches (%s) VALUES (%s) RETURNING prime' % (
            ", ".join('"%s"' % k for k in dValues), ", ".join("?" for k in dValues)), list(dValues.values())).fetchone()[0]
    for dRow in lCitations:
        if ("speeches", dRow["speech"]) not in dPrimes: continue
        dValues = {"title": dRow["title"], "publisher": dRow["publisher"], "kind": dRow["kind"], "url": dRow["url"],
                   "notes": dRow["notes"], "tags": "\n".join((dRow["kind"], dRow["publisher"]))}
        sPrime = dPrimes.get(("citations", dRow["code"])) or oDb.execute('INSERT INTO citations (%s) VALUES (%s) RETURNING prime' % (
            ", ".join('"%s"' % k for k in dValues), ", ".join("?" for k in dValues)), list(dValues.values())).fetchone()[0]
        dPrimes["citations", dRow["code"]] = sPrime
        oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES ('speeches', ?, 'has_evidence', 'citations', ?, ?)",
                    (dPrimes["speeches", dRow["speech"]], sPrime, dRow["notes"] or None))
    for dRow in lPairs:
        if ("speeches", dRow["speech"]) in dPrimes and ("speeches", dRow["other"]) in dPrimes:
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES ('speeches', ?, 'compare_with', 'speeches', ?, ?)",
                        (dPrimes["speeches", dRow["speech"]], dPrimes["speeches", dRow["other"]], dRow["note"]))
    lsBare = [r[0] for r in oDb.execute("SELECT title FROM speeches s WHERE NOT EXISTS (SELECT 1 FROM maps m WHERE m.tbl1 = 'speeches' AND m.prime1 = s.prime AND m.kind = 'has_evidence')")]
    if lsBare: raise ValueError("a speech has no evidence in sources.tsv: " + "; ".join(lsBare))
    if lsLeftOut:
        oKb.log("LEFT OUT " + "; ".join(lsLeftOut))
        oKb.say("Left out for now, until the next build can check them: %s." % "; ".join(lsLeftOut))
    oKb.describe(oDb, dDescriptions)
    for sTable, lsFields in (("speeches", ["evidence_grade", "impact_type", "speaker"]), ("citations", ["kind", "publisher"])):
        for sField in lsFields:
            lsValues = sorted({r[0] for r in oDb.execute('SELECT "%s" FROM "%s" WHERE coalesce("%s", \'\') <> \'\'' % (sField, sTable, sField))}, key=str.lower)
            for iOrdinal, sValue in enumerate(lsValues, 1):
                oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeSpeechImpact', ?, ?, ?, ?, ?)",
                            (sTable, sField, sValue, iOrdinal, dGrades.get(sValue) if sField == "evidence_grade" else None))
    for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeSpeechImpact', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
    oKb.facts(oDb, {
        "license": "CC BY-SA 4.0 for the summaries; the speech texts are U.S. government works in the public domain",
        "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
        "notice": ("SpeechImpact, made for Jamal Mazrui: its summaries of each speech's effect are original, shared under CC BY-SA 4.0. "
                   "The speech texts are public domain, from the Miller Center and the State Department's Foreign Relations of the "
                   "United States. The recordings are not included: each is linked where its archive offers it for free listening."),
        "source": "Presidential libraries, the National Archives, the State Department's Office of the Historian, the Miller Center and the Internet Archive",
        "sourceUrl": "https://data.millercenter.org/",
    })
    oKb.index(oDb, "speeches", "speech_id", ["title", "speaker", "impact", "notes", "tags"], "bm25(10.0, 5.0, 3.0, 1.0, 2.0)",
              ["freedom", "congress", "\"civil rights\""], ["title"])
    oKb.index(oDb, "citations", "citation_id", ["title", "publisher", "kind", "notes"], "bm25(10.0, 4.0, 2.0, 1.0)", ["telegram", "archives"], ["title"])
    oDb.commit()
    for sName, sText in sorted(dCompanions.items()):
        if sName.endswith(".sql") and not oDb.execute("\n".join(s for s in sText.splitlines() if not s.startswith("--"))).fetchall():
            raise ValueError("the saved search %s finds nothing in the new database" % sName)
        io.open(os.path.join(oKb.sTemplate, sName), "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    iSpeeches = oDb.execute("SELECT count(*) FROM speeches").fetchone()[0]
    iCitations = oDb.execute("SELECT count(*) FROM citations").fetchone()[0]
    return oKb.finish(oDb, "%s and %s" % (kbCore.plural(iSpeeches, "speech", "speeches"), kbCore.plural(iCitations, "source")))


def due(lsArgs, oKb):
    """Due when the lists or this script changed, a speech still lacks its text, or a recording's check has aged."""
    if oKb.isDue(): return True
    if "--offline" in lsArgs: return False
    lSpeeches = readRows("speeches.tsv")
    if any(not os.path.isfile(os.path.join(sTexts, d["code"] + ".md")) for d in lSpeeches): return True
    dChecks = readJson(sChecks, {})
    sStale = (datetime.date.today() - datetime.timedelta(days=iCheckDays)).isoformat()
    for dRow in lSpeeches:
        dLast = next((d for d in dChecks.get(dRow["code"], []) if d.get("url") == dRow["stream_url"]), None)
        if dLast is None or not dLast.get("ok") or dLast.get("checked", "2026-12-03") < sStale: return True
    return False


def main(lsArgs):
    lsArgs = [s.lower() for s in lsArgs]
    lsUnknown = [s for s in lsArgs if s not in ("--due", "--offline")]
    if lsUnknown:
        print("makeSpeechImpact does not know %s. It takes --due and --offline." % ", ".join(lsUnknown))
        return 1
    oKb = kbCore.Builder("SpeechImpact", "SpeechImpact", __file__)
    oKb.lsSources = [os.path.join(sSources, s) for s in lsSourceFiles]
    if "--due" in lsArgs and not due(lsArgs, oKb):
        print("SpeechImpact.db is current.")
        return 0
    oKb.startLog()
    try:
        return build(oKb, "--offline" in lsArgs)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("SpeechImpact.db was not built: %s" % oError)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
