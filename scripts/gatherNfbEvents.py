"""gatherNfbEvents.py -- gathers the recordings of three NFB programs as candidates for Blind Skills and Tech Training.

    scripts\\gatherNfbEvents            gathers once, then only when this script changes
    scripts\\gatherNfbEvents --force    gathers again now

WHY (21 December 2026, Jamal: "Add the step, but I want you to decide what to include in each directory, based on
application of its eligibility criteria"). The NFB Seniors Division keeps audio of its Senior Conversations (2014 on)
and of its Virtual Senior Retreats (2020 on); the Jacobus tenBroek Disability Law Symposium keeps audio and transcripts
of each year's sessions (2009 on); Dare to Be Remarkable, NFB's conference for blindness professionals, has pages
that may link recordings. The Access On webinars are not gathered: Tech Training already holds them. The pages name their recordings only by labels such as "MP3 Recording", and the AI that
judges them could neither see the addresses nor reach nfb.org, so this step runs here, where the recordings are heard.

WHAT IT DOES. It reads each program's pages, and the year pages they link, politely (one request every two seconds,
identified by DbDo's project url). Every link to audio or video becomes a candidate with what the page says around it:
the program, the heading it sits under, the line or table row that holds it (date, topic, presenter), and any
transcript link beside it. A link that leads to another page of the same site is followed once, for an audio file
embedded there. Each audio file is then asked for its first bytes, to prove it is audio and needs no sign-in, and its
length is measured: by ffprobe when it is on this computer, else from the file's size and its first MP3 frame's bit
rate, which the candidate notes as an estimate.

WHAT IT WRITES. data\\NfbEvents-candidates.json, every candidate with every fact found (in results until 30 December 2026); notes\\NfbEvents-candidates.md,
the same as a list to read; and logs\\DbDo-gatherNfbEvents-<date>-<time>.log, every request and its result. Nothing in
any directory or database changes, and the list to read is copied into the log, which is what gets uploaded: which candidates qualify is decided afterward, against each directory's criteria.
"""

import datetime, html, json, os, platform, re, shutil, subprocess, sys, time, traceback, urllib.error, urllib.parse, urllib.request

sVersion = "2026-12-21 version 3: Seniors Division, tenBroek Symposium and Dare to Be Remarkable recordings, transcripts matched; Access On left to Tech Training"
# MEASURED BY THIS VERSION (30 December 2026). The gathering of 30 December left many lengths unknown: nfb.org answers a
# request for a recording's first bytes without its size, so ffprobe said N/A, which was read as a number and logged as an
# error, and the estimate had no size to work from. Now N/A is an unknown length, and the size is asked for by itself. When
# only this version changes, the recordings with no length are measured again and nothing is gathered again.
sMeasureVersion = "2026-12-31 version 2: a size no one states is counted by reading the file"
iCountCap = 200 * 1024 * 1024  # a recording larger than this is not counted
nCountEach, nCountRun = 180.0, 600.0  # seconds spent counting one recording, and all of a run
nCountSpent = 0.0
sUserAgent = "DbDo-gatherNfbEvents/1 (+https://github.com/JamalMazrui/DbDo)"
nPauseSeconds = 2.0
iTimeoutSeconds = 30
iSampleBytes = 65536
# THE STARTING PAGES. Each program's own archive or year pages, as search found them on 21 December 2026; a year page
# they link that this list lacks is found by following links whose text names the program.
lPrograms = [
    # The archive pages node/97 and node/96 answered 404 on 21 December 2026, so the division's home page is the start
    # too, and links that name Senior Conversations, or an archive of them, lead to wherever the archive now is.
    ("Senior Conversations", ["https://seniors.nfb.org/", "https://seniors.nfb.org/node/97"], r"(?i)senior conversation"),
    ("Senior Retreat", ["https://www.seniors.nfb.org/archived-senior-retreats", "https://seniors.nfb.org/node/95"], r"(?i)senior retreat"),
    ("tenBroek Symposium", ["https://nfb.org/programs-services/legal-program/jacobus-tenbroek-disability-law-symposium", "https://nfb.org/node/15599", "https://nfb.org/node/15598", "https://nfb.org/node/15595",
                            "https://nfb.org/node/15594", "https://nfb.org/node/15592", "https://nfb.org/node/15591",
                            "https://nfb.org/node/15590", "https://nfb.org/node/15124", "https://nfb.org/node/15574",
                            "https://nfb.org/node/15732", "https://nfb.org/node/16527"], r"(?i)tenbroek.*symposium"),
    ("Dare to Be Remarkable", ["https://nfb.org/node/14514", "https://nfb.org/node/15973"], r"(?i)dare to be remarkable"),
    # NOT ACCESS ON (21 December 2026, Jamal: "I think AccessOn archives have already been investigated and used in Homer
    # collections ... please be mindful of history of preparing these directories so we do not reinvent the wheel").
    # Tech Training already holds 70 Access On episodes and NFB's accessibility boutiques, so they are not gathered
    # again; the first run's crawl of them wandered into presidential releases and podcasts besides. Nor is the NFB in
    # Computer Science: its meeting recordings go only to members who pay dues.
]
lsAudioExtensions = [".mp3", ".m4a", ".wav", ".ogg", ".aac", ".mp4", ".m4v"]
lsVideoHosts = ["youtube.com", "youtu.be", "vimeo.com"]
lsTranscriptExtensions = [".docx", ".doc", ".pdf", ".txt", ".rtf", ".htm", ".html"]
lsAudioSignatures = [b"ID3", b"OggS", b"RIFF", b"fLaC", b"\x00\x00\x00", b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"]
dBitRates = {1: [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320],
             2: [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]}

sProject = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
sLogPath = os.path.join(sProject, "logs", "DbDo-gatherNfbEvents-%s.log" % sStamp)
# IN DATA, NOT RESULTS (30 December 2026): results holds outputs Jamal moves away, and without this record the next build
# would spend ten minutes gathering everything again. A record still in results is read once, then kept in data.
sJsonPath = os.path.join(sProject, "data", "NfbEvents-candidates.json")
sOldJsonPath = os.path.join(sProject, "results", "NfbEvents-candidates.json")
sNotesPath = os.path.join(sProject, "notes", "NfbEvents-candidates.md")
nLastRequest = 0.0


def log(sText):
    """One line in the log, with its time."""
    os.makedirs(os.path.dirname(sLogPath), exist_ok=True)
    with open(sLogPath, "a", encoding="utf-8") as oFile: oFile.write("%s %s\n" % (datetime.datetime.now().strftime("%H:%M:%S"), sText))
    return True


def say(sText):
    """A line on the console, and in the log."""
    print(sText, flush=True)
    return log("SAY " + sText)


def fetch(sUrl, iBytes=0):
    """(status, final url, content type, bytes, total size) for an address, asked politely; status 0 on a network error."""
    global nLastRequest
    nWait = nPauseSeconds - (time.time() - nLastRequest)
    if nWait > 0: time.sleep(nWait)
    nLastRequest = time.time()
    dHeaders = {"User-Agent": sUserAgent}
    if iBytes: dHeaders["Range"] = "bytes=0-%d" % (iBytes - 1)
    try:
        oRequest = urllib.request.Request(sUrl, headers=dHeaders)
        with urllib.request.urlopen(oRequest, timeout=iTimeoutSeconds) as oResponse:
            binData = oResponse.read(iBytes) if iBytes else oResponse.read()
            sRange = oResponse.headers.get("Content-Range", "")
            iTotal = int(sRange.rsplit("/", 1)[1]) if "/" in sRange and sRange.rsplit("/", 1)[1].isdigit() else int(oResponse.headers.get("Content-Length") or 0)
            log("GET %s -> %d, %s, %d bytes read, %d total" % (sUrl, oResponse.status, oResponse.headers.get("Content-Type", ""), len(binData), iTotal))
            return oResponse.status, oResponse.geturl(), oResponse.headers.get("Content-Type", ""), binData, iTotal
    except urllib.error.HTTPError as oError:
        log("GET %s -> HTTP %d" % (sUrl, oError.code))
        return oError.code, sUrl, "", b"", 0
    except Exception as oError:
        log("GET %s -> error %s" % (sUrl, oError))
        return 0, sUrl, "", b"", 0


def sizeOf(sUrl):
    """A file's size in bytes, by its headers alone: first a HEAD request, then a plain GET closed unread; 0 if untold."""
    global nLastRequest
    for sMethod in ("HEAD", "GET"):
        nWait = nPauseSeconds - (time.time() - nLastRequest)
        if nWait > 0: time.sleep(nWait)
        nLastRequest = time.time()
        try:
            oRequest = urllib.request.Request(sUrl, headers={"User-Agent": sUserAgent, "Accept-Encoding": "identity"}, method=sMethod)
            with urllib.request.urlopen(oRequest, timeout=iTimeoutSeconds) as oResponse:
                iSize = int(oResponse.headers.get("Content-Length") or 0)
                log("SIZE %s %s -> %d, %d bytes" % (sMethod, sUrl, oResponse.status, iSize))
                if iSize: return iSize
        except Exception as oError:
            log("SIZE %s %s -> error %s" % (sMethod, sUrl, oError))
    return countBytes(sUrl)


def countBytes(sUrl):
    """The size of a file its server will not state: read to its end and counted, nothing kept; 0 if it was not reached."""
    # THE SITE GIVES NO SIZE EVEN WHEN ASKED (31 December 2026): nfb.org answered both ways of asking about 32 older
    # recordings with 200 and no length, so the version before this one measured none of them. Reading one is the only
    # way left; the limits above keep a slow server from holding a build, and the next run goes on where this one stopped.
    global nCountSpent
    if nCountSpent >= nCountRun:
        log("COUNT %s: not begun, this run's %d seconds are spent" % (sUrl, nCountRun)); return 0
    nStarted, iBytes, bEnd = time.time(), 0, False
    try:
        with urllib.request.urlopen(urllib.request.Request(sUrl, headers={"User-Agent": sUserAgent}), timeout=iTimeoutSeconds) as oResponse:
            while iBytes <= iCountCap and time.time() - nStarted < nCountEach:
                binPart = oResponse.read(262144)
                if not binPart: bEnd = True; break
                iBytes += len(binPart)
    except Exception as oError:
        log("COUNT %s -> error %s" % (sUrl, oError))
    nTook = time.time() - nStarted
    nCountSpent += nTook
    log("COUNT %s -> %d bytes, %s, %.1f seconds" % (sUrl, iBytes, "whole" if bEnd else "not finished", nTook))
    return iBytes if bEnd else 0


def plainText(sMarkup):
    """Markup as one line of readable text."""
    sText = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", sMarkup)
    sText = re.sub(r"(?s)<[^>]+>", " ", sText)
    return " ".join(html.unescape(sText).split())


def isAudio(sUrl):
    """True for an address of an audio or video file, or of a video page on a host yt-dlp plays."""
    sPath = urllib.parse.urlparse(sUrl).path.lower()
    return any(sPath.endswith(s) for s in lsAudioExtensions) or any(s in sUrl.lower() for s in lsVideoHosts)


def isTranscript(sUrl, sLabel):
    """True for a link that names or looks like a transcript."""
    sPath = urllib.parse.urlparse(sUrl).path.lower()
    return bool(re.search(r"(?i)transcript", sLabel + " " + sPath)) and any(sPath.endswith(s) for s in lsTranscriptExtensions + [""])


def blocks(sMarkup):
    """The page as blocks in reading order: (kind, text, markup), kind heading for h1-h6, else row for tr, li, p or dd."""
    lOut = []
    for oMatch in re.finditer(r"(?is)<(h[1-6]|tr|li|p|dd)\b[^>]*>(.*?)</\1>", sMarkup):
        sTag = oMatch.group(1).lower()
        lOut.append(("heading" if sTag.startswith("h") else "row", plainText(oMatch.group(2)), oMatch.group(2)))
    return lOut


def linksIn(sMarkup, sBase):
    """(absolute url, label) for every link and media source in a piece of markup."""
    lOut = []
    for oMatch in re.finditer(r'(?is)<a\b[^>]*href\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>', sMarkup):
        lOut.append((urllib.parse.urljoin(sBase, html.unescape(oMatch.group(1)).strip()), plainText(oMatch.group(2))))
    for oMatch in re.finditer(r'(?is)<(?:source|audio|video|iframe)\b[^>]*src\s*=\s*["\']([^"\']+)["\']', sMarkup):
        lOut.append((urllib.parse.urljoin(sBase, html.unescape(oMatch.group(1)).strip()), "embedded media"))
    return lOut


def mediaOnPage(sUrl):
    """The audio and video addresses a linked page of the same site embeds or links."""
    iStatus, sFinal, sType, binData, iTotal = fetch(sUrl)
    if iStatus != 200 or "html" not in sType.lower(): return []
    return [s for s, sLabel in linksIn(binData.decode("utf-8", "replace"), sFinal) if isAudio(s)]


def wordsOf(sText):
    """A text's distinctive words: lowercase, four letters or more, less the words every session title shares."""
    return set(w for w in re.findall(r"[a-z]{4,}", sText.lower()) if w not in ("transcript", "audio", "recording", "session", "symposium", "panel", "with", "from", "that", "this", "their", "about"))


def matchTranscripts(sText, lPageTranscripts):
    """The page's transcripts whose label shares two distinctive words with a recording's text, or names its day."""
    setMine, lsOut = wordsOf(sText), []
    for sUrl, sLabel in lPageTranscripts:
        oDay = re.search(r"(?i)\bday\s*(\d)\b", sLabel)
        if len(setMine & wordsOf(sLabel)) >= 2 or (oDay and re.search(r"(?i)\bday\s*" + oDay.group(1) + r"\b", sText)): lsOut.append(sUrl)
    return lsOut


def yearOf(sText):
    """The first four-digit year from 2000 to 2030 in a text, or ''."""
    oMatch = re.search(r"\b(20[0-3]\d)\b", sText)
    return oMatch.group(1) if oMatch else ""


def findFfprobe():
    """ffprobe on the PATH or in a usual place, or ''."""
    sFound = shutil.which("ffprobe") or ""
    for sPlace in [os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "ffmpeg", "bin", "ffprobe.exe"),
                   os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Links", "ffprobe.exe")]:
        if not sFound and os.path.isfile(sPlace): sFound = sPlace
    log("ffprobe: %s" % (sFound or "not found; lengths of MP3 files are estimated from size and bit rate"))
    return sFound


def mp3Seconds(binData, iTotal):
    """An MP3 file's length estimated from its first frame's bit rate and its total size, or 0."""
    iStart = 0
    if binData[:3] == b"ID3" and len(binData) > 10:
        iStart = 10 + ((binData[6] & 0x7f) << 21 | (binData[7] & 0x7f) << 14 | (binData[8] & 0x7f) << 7 | (binData[9] & 0x7f))
    for i in range(iStart, max(iStart, len(binData) - 4)):
        if binData[i] == 0xff and (binData[i + 1] & 0xe0) == 0xe0:
            iVersion, iLayer, iRate = (binData[i + 1] >> 3) & 3, (binData[i + 1] >> 1) & 3, binData[i + 2] >> 4
            if iLayer != 1 or iRate in (0, 15): continue
            iKbps = dBitRates[1 if iVersion == 3 else 2][iRate]
            return int((iTotal - iStart) * 8 / (iKbps * 1000)) if iKbps and iTotal else 0
    return 0


def measure(dCandidate, sFfprobe):
    """Proves an audio file answers with audio and needs no sign-in, and finds its length."""
    sUrl = dCandidate["url"]
    if any(s in sUrl.lower() for s in lsVideoHosts):
        dCandidate["check"] = "video page; checkBlindSkillsMedia's yt-dlp probe tests it when it is listed"
        return dCandidate
    iStatus, sFinal, sType, binData, iTotal = fetch(sUrl, iSampleBytes)
    dCandidate["status"] = iStatus
    dCandidate["bytes"] = iTotal
    bAudio = iStatus in (200, 206) and ("audio" in sType.lower() or "video" in sType.lower() or any(binData.startswith(s) for s in lsAudioSignatures))
    dCandidate["check"] = "audio, no sign-in" if bAudio else ("refused or missing (HTTP %d)" % iStatus if iStatus else "no answer") if iStatus not in (200, 206) else "not audio (%s)" % sType
    if not bAudio: return dCandidate
    nSeconds, sMethod = 0, ""
    if sFfprobe:
        try:
            oRun = subprocess.run([sFfprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1",
                                   "-user_agent", sUserAgent, sUrl], capture_output=True, text=True, timeout=120)
            log("RUN ffprobe %s: exit %d, %s %s" % (sUrl, oRun.returncode, oRun.stdout.strip(), oRun.stderr.strip()[:200]))
            sSeconds = oRun.stdout.strip()
            if oRun.returncode == 0 and re.match(r"^\d+(\.\d+)?$", sSeconds): nSeconds, sMethod = float(sSeconds), "ffprobe"
        except Exception as oError:
            log("RUN ffprobe %s: error %s" % (sUrl, oError))
    if not nSeconds and sUrl.lower().split("?")[0].endswith(".mp3"):
        if not iTotal: iTotal = dCandidate["bytes"] = sizeOf(sUrl)
        nSeconds, sMethod = mp3Seconds(binData, iTotal), "estimated from size and bit rate"
    if nSeconds:
        dCandidate["minutes"] = max(1, int(round(nSeconds / 60.0)))
        dCandidate["length_method"] = sMethod
    return dCandidate


def gatherProgram(sProgram, lsStarts, sNamePattern):
    """Every candidate recording of one program, from its starting pages and the program pages they link."""
    lCandidates, setSeen, setPages, lQueue = [], set(), set(), list(lsStarts)
    while lQueue:
        sPage = lQueue.pop(0)
        if sPage in setPages: continue
        setPages.add(sPage)
        iStatus, sFinal, sType, binData, iTotal = fetch(sPage)
        if iStatus != 200 or "html" not in sType.lower():
            say("  %s: %s did not answer with a page (%s)." % (sProgram, sPage, iStatus or "no answer"))
            continue
        sMarkup = binData.decode("utf-8", "replace")
        sHost = urllib.parse.urlparse(sFinal).netloc
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        sPageTitle = plainText(oTitle.group(1)) if oTitle else ""
        for sLink, sLabel in linksIn(sMarkup, sFinal):
            if urllib.parse.urlparse(sLink).netloc.endswith(sHost.replace("www.", "")) and re.search(sNamePattern, sLabel) and not isAudio(sLink):
                if sLink.split("#")[0] not in setPages and len(setPages) + len(lQueue) < 60: lQueue.append(sLink.split("#")[0])
        # EVERY RECORDING WITH ITS TRANSCRIPT (21 December 2026, Jamal: "From now on, please try to get references to
        # both an AV and transcript version of a presentation ... getting the official transcript saves us from having
        # to create one"). A transcript in the recording's own row is the best match. Many pages list transcripts
        # apart, the tenBroek years one a day, so every transcript on the page is kept too, and the ones whose words
        # match the recording's title, or that name its day, are added to it as official transcripts.
        lPageTranscripts = [(s, sLabel) for s, sLabel in linksIn(sMarkup, sFinal) if isTranscript(s, sLabel)]
        lsHeadings = []
        for sKind, sText, sBlock in blocks(sMarkup):
            if sKind == "heading":
                lsHeadings = (lsHeadings + [sText])[-3:]
                continue
            lLinks = linksIn(sBlock, sFinal)
            lsTranscripts = [s for s, sLabel in lLinks if isTranscript(s, sLabel)]
            for sLink, sLabel in lLinks:
                lsMedia = [sLink] if isAudio(sLink) else []
                bSameSite = urllib.parse.urlparse(sLink).netloc.endswith(sHost.replace("www.", ""))
                if not lsMedia and bSameSite and re.search(r"(?i)\b(mp3|audio|recording|listen|video)\b", sLabel): lsMedia = mediaOnPage(sLink)
                for sMedia in lsMedia:
                    if sMedia in setSeen: continue
                    setSeen.add(sMedia)
                    lsMatched = lsTranscripts or matchTranscripts(sText + " " + " ".join(lsHeadings), lPageTranscripts)
                    lCandidates.append({"program": sProgram, "url": sMedia, "label": sLabel, "context": sText,
                                        "headings": " > ".join(lsHeadings), "page": sFinal, "page_title": sPageTitle,
                                        "year": yearOf(sText) or yearOf(" ".join(lsHeadings)) or yearOf(sPageTitle),
                                        "transcripts": lsMatched,
                                        "page_transcripts": [s for s, sLabel in lPageTranscripts if s not in lsMatched]})
        log("%s: %s gave %d candidates so far" % (sProgram, sFinal, len(lCandidates)))
    return lCandidates


def writeNotes(lCandidates, sGathered=""):
    """The candidates as a Markdown list, grouped by program, for the judging step."""
    lsOut = ["# NFB event recordings: candidates for Blind Skills and Tech Training", "",
             "Gathered %s by scripts\\gatherNfbEvents.py (%s). Nothing is listed in a directory until it is judged against that "
             "directory's criteria." % (sGathered[:10] or datetime.date.today().isoformat(), sVersion), ""]
    for sProgram, lsStarts, sPattern in lPrograms:
        lMine = [d for d in lCandidates if d["program"] == sProgram]
        lsOut += ["## %s (%d)" % (sProgram, len(lMine)), ""]
        for d in lMine:
            lsOut.append("- %s (%s; %s)" % (d["context"] or d["label"], ("%d minutes" % d["minutes"]) if d.get("minutes") else "length unknown", d.get("check", "")))
            lsOut.append("  - Year: %s. Under: %s. Audio: %s" % (d["year"] or "unknown", d["headings"] or d["page_title"], d["url"]))
            for s in d["transcripts"]: lsOut.append("  - Transcript: %s" % s)
            for s in d.get("page_transcripts", []): lsOut.append("  - Transcript on the same page, not matched: %s" % s)
        lsOut.append("")
    os.makedirs(os.path.dirname(sNotesPath), exist_ok=True)
    with open(sNotesPath, "w", encoding="utf-8-sig", newline="\r\n") as oFile: oFile.write("\n".join(lsOut))
    log("THE LIST, as written to %s:\n%s" % (sNotesPath, "\n".join(lsOut)))
    return True


def saveCandidates(lCandidates, sGathered):
    """The record of the gathering, with the versions that gathered and measured it."""
    os.makedirs(os.path.dirname(sJsonPath), exist_ok=True)
    with open(sJsonPath, "w", encoding="utf-8") as oFile: json.dump({"version": sVersion, "measure": sMeasureVersion, "gathered": sGathered,
                                                                    "candidates": lCandidates}, oFile, indent=1, ensure_ascii=False)
    return True


def measureAgain(dRecord):
    """Measures only the recordings that play but have no length, in a gathering an earlier measuring version made."""
    lCandidates = dRecord.get("candidates", [])
    lUnknown = [d for d in lCandidates if d.get("check", "").startswith("audio") and not d.get("minutes")]
    global sMeasureVersion
    say("NFB event recordings: measuring %d whose length is unknown; nothing is gathered again." % len(lUnknown))
    sFfprobe = findFfprobe() if lUnknown else ""
    for iNumber, d in enumerate(lUnknown, 1):
        if iNumber % 5 == 0: say("  measuring: %d of %d ..." % (iNumber, len(lUnknown)))
        measure(d, sFfprobe)
    # OUT OF TIME, NOT DONE: the record then carries another version, so the next run measures the rest.
    if nCountSpent >= nCountRun: sMeasureVersion += ", unfinished"
    saveCandidates(lCandidates, dRecord.get("gathered", ""))
    writeNotes(lCandidates, dRecord.get("gathered", ""))
    iLeft = sum(1 for d in lUnknown if not d.get("minutes"))
    say("NFB event recordings: %d measured, %d still unknown." % (len(lUnknown) - iLeft, iLeft))
    return 0


def main(lsArgs):
    """Gathers when this script is newer than its results, or when --force is given."""
    log("gatherNfbEvents %s; script %s; Python %s at %s on %s; working directory %s; command line %s" % (
        sVersion, os.path.abspath(__file__), platform.python_version(), sys.executable, platform.platform(), os.getcwd(), " ".join(sys.argv)))
    bForce = "--force" in [s.lower() for s in lsArgs]
    # GATHERED BY THIS VERSION, NOT BY DATE (21 December 2026): the 18:18 build skipped version 2 because an unzipped
    # script keeps the zip's older date, so its results looked newer. The results now say which version made them.
    dRecord = {}
    sRecord = next((s for s in (sJsonPath, sOldJsonPath) if os.path.isfile(s)), "")
    if sRecord:
        try: dRecord = json.load(open(sRecord, encoding="utf-8"))
        except Exception as oError: log("%s unreadable, so gathering again: %s" % (sRecord, oError))
    log("record: %s; gathered by %s; measured by %s" % (sRecord or "none", dRecord.get("version", ""), dRecord.get("measure", "")))
    if not bForce and dRecord.get("version", "") == sVersion:
        if dRecord.get("measure", "") != sMeasureVersion or sRecord != sJsonPath: return measureAgain(dRecord)
        say("NFB event recordings: already gathered; scripts\\gatherNfbEvents --force gathers again.")
        return 0
    say("NFB event recordings: gathering from the Seniors Division, the tenBroek Symposium and Dare to Be Remarkable ...")
    lCandidates = []
    for sProgram, lsStarts, sPattern in lPrograms:
        lMine = gatherProgram(sProgram, lsStarts, sPattern)
        say("  %s: %d recording%s found." % (sProgram, len(lMine), "" if len(lMine) == 1 else "s"))
        lCandidates += lMine
    sFfprobe = findFfprobe()
    for iNumber, d in enumerate(lCandidates, 1):
        if iNumber % 20 == 0: say("  checking and measuring: %d of %d ..." % (iNumber, len(lCandidates)))
        measure(d, sFfprobe)
    saveCandidates(lCandidates, datetime.datetime.now().isoformat(timespec="seconds"))
    writeNotes(lCandidates)
    iPlays = sum(1 for d in lCandidates if d.get("check", "").startswith(("audio", "video")))
    say("NFB event recordings: %d candidate%s, %d of them answered as audio or video; notes\\NfbEvents-candidates.md lists them." % (
        len(lCandidates), "" if len(lCandidates) == 1 else "s", iPlays))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception:
        log("FAILED\n" + traceback.format_exc())
        print("gatherNfbEvents stopped with an error; its log in logs, named DbDo-gatherNfbEvents, has it.")
        sys.exit(1)
