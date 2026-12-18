"""makeTechTraining.py -- builds DbDo's TechTraining template from the Tech Training directory.

    scripts\\makeTechTraining                 finds TechTraining.md under any drive's MyPages folder
    scripts\\makeTechTraining <file or folder> reads it from where you say
    scripts\\makeTechTraining --transcripts 300   also looks on the web for transcripts, for at most 300 seconds
    scripts\\makeTechTraining --listen 28800      and hears recordings with none, for at most eight hours (overnight)

THE DIRECTORY. Tech Training, Jamal Mazrui's GitHub Page of free audio and video presentations on technology and
accessibility, kept in MyPages\\pages\\TechTraining\\TechTraining.md: about 1,170 presentations in 20 topic
categories, each a level-three heading linking the presentation itself, with its year, and labelled lines for its
description, length, presenter, series and source, then any further links (slides, transcripts, handouts).

WHAT IT MAKES. templates\\TechTraining\\TechTraining.db, the Homer way (the homer-db skill), with the table helpers
makeMusicTrail uses: one table, presentations, with the standard fields, look, prime and triggers. Its url field is
the presentation's own address, so Play Media (Alt+Shift+P) plays it in the Homer Player -- audio files directly,
YouTube and the like through yt-dlp -- and marked presentations play as a play list. medium says which: audio, video,
or page (a presentation page, opened in the browser with Control+Shift+Enter on its url). minutes is the length in whole
minutes, so lessons can be sorted and filtered by time. defs hold the categories with the directory's own
definition of each, the sources, the series and the media.

TRANSCRIPTS (17 December 2026, Jamal: "Please add available transcripts to an appropriate field in TechTraining.db and
consider making it FTS"; then "I want a transcript for as many tech training presentations as possible"). Two fields:
transcript (TEXTMARKDOWN), what was said, and transcript_source (a pick list), where it came from, so a person can tell
a publisher's own words from a machine's hearing of them. No address field: a transcript link is already in resources,
and captions and speech recognition come from the presentation's own url. Where each is looked for, in this order:

    a page's transcript   a link labelled Transcript in the directory entry's resources; a section headed Transcript, or
                          an element named transcript, on the presentation's own page; or on its source page (AppleVis,
                          Blind Abilities and mosen.org episode pages often have one, and section508.gov's pages do) when
                          that page is this presentation's alone, not a series page several presentations share.
                          Converted to the best Markdown by the kit's bestMarkdown, so its headings and lists stay.
    creator captions      the English captions a publisher wrote for a YouTube or similar video, through yt-dlp
    automatic captions    YouTube's own English captions, when the publisher wrote none
    speech recognition    for an audio recording or a video file with none of the above, the kit's own transcribing
                          (conversion.mediaConvert: ffmpeg and Whisper, on this computer, nothing sent anywhere)

Caption text has no structure of its own, so none is added: a paragraph ends only where the speech paused two seconds
or more, or after about 150 words. A page that says it has a transcript but holds fewer than 150 words of it is not
counted, since that is a notice, not a transcript.

EVERY PUBLISHER. Jamal asked for as many as possible, taking responsibility for sharing them, as with his other public
databases; lsNoTranscriptSources can name a publisher whose transcripts should not be copied, and is empty.

POLITE AND IN STAGES. --transcripts <seconds> asks the web for at most that many seconds' worth in one run (the build
gives 300), a page a second through the kit's homerFetch and a video every three seconds through yt-dlp; --listen
<seconds> gives speech recognition its own time (the build gives 900, and an overnight run can give 28800). Each says how
far it has got every ten seconds. Every answer, a transcript or the fact that there is none, is kept in
data\\TechTraining\\transcripts, one file per presentation, so the next run carries on where this one stopped. A
presentation found without a transcript is asked again after 60 days; one that failed, at the next run. The kept
answers are never pushed (LocalFiles.txt).

FULL-TEXT SEARCH. presentations_fts, the Homer index (the kit's homerFts), covers title, presenter, series, category,
summary, resources, transcript, notes and tags, so a word spoken in a presentation finds it.

The old file is replaced only when the new one is complete and passes its own check. The log,
logs\\DbDo-makeTechTraining-<date>-<time>.log, names every entry it read and every one it could not.
"""

import datetime, glob, hashlib, html, json, os, platform, re, shutil, sqlite3, string, subprocess, sys, tempfile, time, traceback, urllib.parse, urllib.request

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)
sKit = os.environ.get("HomerDev") or r"C:\HomerDev"
for sKitPath in (os.path.join(sKit, "scripts"), os.path.join(sKit, "exec", "Python")):
    if os.path.isdir(sKitPath) and sKitPath not in sys.path: sys.path.append(sKitPath)
import makeMusicTrail as trail
import homerFetch, homerFts

sVersion = "2026-12-17 version 2: transcripts, where their publishers share them, in a full-text index"
lsFields = ["title", "year", "category", "minutes", "medium", "presenter", "series", "source", "summary", "source_url", "resources",
            "transcript", "transcript_source"]
dColumnTypes = {"category": "TEXTLINE", "medium": "TEXTLINE", "minutes": "INTEGER", "presenter": "TEXTLINE", "resources": "TEXTMARKDOWN",
            "series": "TEXTLINE", "source": "TEXTLINE", "source_url": "TEXTLINE", "summary": "TEXTMARKDOWN", "title": "TEXTLINE", "year": "TEXTLINE",
            "transcript": "TEXTMARKDOWN", "transcript_source": "TEXTLINE"}
lsFtsColumns = ["title", "presenter", "series", "category", "summary", "resources", "transcript", "notes", "tags"]
dFtsWeights = {"title": 10.0, "presenter": 5.0, "series": 3.0, "category": 2.0, "summary": 2.0, "tags": 2.0}
# Publishers whose transcripts are not copied (see EVERY PUBLISHER); none.
lsNoTranscriptSources = []
dTranscriptKinds = {"a page's transcript": "Published on a web page by the presentation's publisher, converted to Markdown.",
                    "creator captions": "The English captions the publisher wrote for the video.",
                    "automatic captions": "YouTube's own English captions, made by speech recognition; expect some wrong words.",
                    "speech recognition": "Heard by Whisper on the computer that built this database, from the recording itself; expect some wrong words."}
iMinWords, iParagraphWords, nPauseSeconds, iRecheckDays = 150, 150, 2.0, 60
# THE ASKER'S VERSION (17 December 2026): raised whenever the looking improves, so answers of "none" or "waiting to be
# heard" from an older way of looking are looked for again once. 2: a page's Transcript link is followed.
iAsker = 2
lsMediaEnds = (".mp3", ".m4a", ".aac", ".ogg", ".opus", ".wav", ".mp4", ".m4v", ".mov", ".webm")
sTranscripts = os.path.join(os.path.dirname(sHere), "data", "TechTraining", "transcripts")
sYtdlpUrl = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
lsStarterMarks = ["Convert PowerPoint to PDF and Maintain Document Structure", "Quiet the Noise: Managing VoiceOver Sensory Overload on iOS",
                    "Transform PDFs with AI-Powered OCR: Your Guide to PDFgear for Mac"]
dMediaKinds = {"audio": "An audio file: Play Media (Alt+Shift+P) plays it in the Homer Player.",
            "page": "A presentation page: Control+Shift+Enter on its url opens it in the browser, where it plays.",
            "video": "A video on a host such as YouTube: Play Media (Alt+Shift+P) plays it in the Homer Player, through yt-dlp."}

sProject = os.path.dirname(sHere)
sLogPath = os.path.join(sProject, "logs", "DbDo-makeTechTraining-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
trail.sLogPath = sLogPath  # the shared helpers write to this log


def log(sText): return trail.log(sText)
def say(sText): return trail.say(sText)


def findDirectory(lsArgs):
    """TechTraining.md: named, in a folder named, or under any drive's MyPages folder."""
    lsPlaces = lsArgs or [sDrive + ":\\MyPages" for sDrive in string.ascii_uppercase if os.path.isdir(sDrive + ":\\MyPages")]
    for sPlace in lsPlaces:
        if os.path.isfile(sPlace): return sPlace
        lsFound = glob.glob(os.path.join(sPlace, "**", "TechTraining.md"), recursive=True)
        lsFound = [s for s in lsFound if "notes" not in s.lower().split(os.sep)]
        if lsFound: return sorted(lsFound, key=os.path.getmtime)[-1]
    log("Looked in: " + "; ".join(lsPlaces))
    return ""


def minutesOf(sLength):
    """'42 min', '1 hour 5 min', '2 hours' as whole minutes; None when it says nothing countable."""
    oHours = re.search(r"(\d+)\s*hours?", sLength or "")
    oMinutes = re.search(r"(\d+)\s*min", sLength or "")
    if not oHours and not oMinutes: return None
    return (int(oHours.group(1)) * 60 if oHours else 0) + (int(oMinutes.group(1)) if oMinutes else 0)


def mediumOf(sUrl):
    sLower = sUrl.lower().split("?")[0]
    if sLower.endswith((".mp3", ".m4a", ".aac", ".ogg", ".opus", ".wav")): return "audio"
    if re.search(r"(youtube\.com|youtu\.be|vimeo\.com)/", sLower): return "video"
    return "page"


def readDirectory(sText):
    """Each presentation as a dictionary, the category definitions and the source names."""
    sText = sText.replace("\r\n", "\n")
    iEnd = sText.find("\n## Appendix A")
    sBody = sText[:iEnd if iEnd > 0 else len(sText)]
    dCategories = {}
    for oCategory in re.finditer(r"(?m)^## (.+?) \(\d+\) \{#[^}]+\}\n\n(.+)$", sBody):
        dCategories[oCategory.group(1).strip()] = oCategory.group(2).strip()
    dSources = {s.strip(): "" for s in re.findall(r"(?m)^- (.+?) \(\d+\)$", sBody[:sBody.find("\n## Table of Contents") if "\n## Table of Contents" in sBody else len(sBody)])}
    lPresentations, sCategory = [], ""
    for sChunk in re.split(r"\n(?=## |### )", sBody):
        oCategory = re.match(r"## (.+?) \(\d+\) \{#", sChunk)
        if oCategory: sCategory = oCategory.group(1).strip(); continue
        oHead = re.match(r"### \[(.+)\]\((\S+)\) \{#[^}]+\}", sChunk)
        if not oHead: continue
        sTitle, sUrl = oHead.group(1).strip(), oHead.group(2).strip()
        oYear = re.search(r"\s*\((\d{4}|Year unknown)\)$", sTitle)
        sYear = oYear.group(1) if oYear and oYear.group(1) != "Year unknown" else ""
        if oYear: sTitle = sTitle[:oYear.start()].strip()
        dFields = {}
        for sLabel, sValue in re.findall(r"(?m)^\*\*([^*]+?):\*\* (.+)$", sChunk): dFields[sLabel.strip().lower()] = sValue.strip()
        oSource = re.match(r"\[(.+?)\]\((\S+)\)", dFields.get("source", ""))
        lsResources = [s.strip() for s in re.findall(r"(?m)^- (\[.+\]\(\S+\).*)$", sChunk)]
        lPresentations.append({"title": sTitle, "year": sYear, "category": sCategory, "minutes": minutesOf(dFields.get("length", "")),
                               "medium": mediumOf(sUrl), "presenter": dFields.get("presenter", dFields.get("presenter(s)", "")),
                               "series": dFields.get("series", ""), "source": oSource.group(1) if oSource else dFields.get("source", ""),
                               "summary": dFields.get("description", ""), "source_url": oSource.group(2) if oSource else "",
                               "resources": "\n".join(lsResources), "url": sUrl})
    return lPresentations, dCategories, dSources


# ---- transcripts ------------------------------------------------------------------------------------------------------

def transcriptKey(dRow):
    """The kept answer's file for a presentation: a hash of its own address, so a retitled entry keeps its answer."""
    return os.path.join(sTranscripts, hashlib.sha1(dRow["url"].encode("utf-8")).hexdigest()[:16] + ".json")


def readAnswer(dRow):
    sPath = transcriptKey(dRow)
    if not os.path.isfile(sPath): return None
    try:
        with open(sPath, encoding="utf-8-sig") as f: return json.load(f)
    except Exception as oError:
        log("Answer unreadable, asked again: %s: %s" % (sPath, oError))
        return None


def writeAnswer(dRow, dAnswer):
    os.makedirs(sTranscripts, exist_ok=True)
    dAnswer = dict(dAnswer, title=dRow["title"], url=dRow["url"], checked=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), asker=dAnswer.get("asker", iAsker))
    with open(transcriptKey(dRow), "w", encoding="utf-8-sig", newline="\r\n") as f: json.dump(dAnswer, f, ensure_ascii=False, indent=1)
    return dAnswer


def isDue(dAnswer):
    """True when a presentation should be asked about: never asked, failed last time, or none found 60 days ago."""
    if not dAnswer: return True
    if dAnswer.get("status") == "failed": return True
    if dAnswer.get("status") in ("none", "listen") and dAnswer.get("asker", 1) < iAsker: return True
    if dAnswer.get("status") == "none":
        try: return (datetime.datetime.now() - datetime.datetime.strptime(dAnswer.get("checked", ""), "%Y-%m-%d %H:%M")).days >= iRecheckDays
        except ValueError: return True
    return False


def wordCount(sText): return len(re.findall(r"[A-Za-z0-9']+", sText or ""))


def transcriptLinks(sResources):
    """Addresses of links whose words say Transcript, from a presentation's resources."""
    return [sUrl for sWords, sUrl in re.findall(r"\[([^\]]+)\]\((\S+?)\)", sResources or "") if re.search(r"(?i)transcript", sWords)]


def closingIndex(sMarkup, iStart, sTag):
    """Where the element opened just before iStart closes, counting nested elements of the same tag."""
    iDepth, oTags = 1, re.compile(r"(?is)<(/?)%s\b[^>]*>" % sTag)
    for oTag in oTags.finditer(sMarkup, iStart):
        iDepth += -1 if oTag.group(1) else 1
        if iDepth == 0: return oTag.start()
    return len(sMarkup)


def transcriptSection(sMarkup, bWholePage):
    """The transcript part of a page's markup, or "". A heading that says Transcript starts it, and the next heading of
    the same or a higher level, or the end of the article, ends it; an element whose id or class says transcript is
    taken whole. With bWholePage (a page a Transcript link leads to), the article or main region is taken when there
    is neither."""
    sMarkup = re.sub(r"(?is)<(script|style|noscript|svg|form|nav)\b.*?</\1>", " ", sMarkup)
    for oHead in re.finditer(r"(?is)<h([1-6])\b[^>]*>(.*?)</h\1>", sMarkup):
        sWords = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", oHead.group(2)))).strip()
        if len(sWords) > 80 or not re.match(r"(?i)^(full |complete |episode |video |show |webinar )?transcript(ion)?\b", sWords): continue
        iLevel, iStart = int(oHead.group(1)), oHead.end()
        oEnd = re.compile(r"(?is)<h[1-%d]\b|</article>|</main>|<footer\b" % iLevel).search(sMarkup, iStart)
        return sMarkup[iStart:oEnd.start() if oEnd else len(sMarkup)]
    oBox = re.search(r"(?is)<(div|section|article)\b[^>]*\b(?:id|class)\s*=\s*[\"'][^\"']*transcript[^\"']*[\"'][^>]*>", sMarkup)
    if oBox: return sMarkup[oBox.end():closingIndex(sMarkup, oBox.end(), oBox.group(1))]
    if bWholePage:
        for sTag in ("article", "main"):
            oRegion = re.search(r"(?is)<%s\b[^>]*>" % sTag, sMarkup)
            if oRegion: return sMarkup[oRegion.end():closingIndex(sMarkup, oRegion.end(), sTag)]
    return ""


def markdownOf(sFragment, sTitle):
    """The best Markdown of an HTML fragment, by the kit's bestMarkdown (Pandoc and its filter); "" when it fails."""
    try:
        import bestMarkdown
    except ImportError as oError:
        log("bestMarkdown is not here (%s); the HomerDev kit gives it" % oError)
        return ""
    sWork = tempfile.mkdtemp(prefix="DbDo-transcript-")
    try:
        sPath = os.path.join(sWork, "transcript.htm")
        with open(sPath, "w", encoding="utf-8") as f:
            f.write("<!DOCTYPE html><html><head><meta charset=\"utf-8\"><title>%s</title></head><body>%s</body></html>" % (html.escape(sTitle), sFragment))
        dBest = bestMarkdown.pick([sPath], fnLog=log)
        sMarkdown = (dBest.get("markdown") or "").strip()
        # The transcript sits under the presentation's own record, so its headings start at level four.
        return re.sub(r"(?m)^(#{1,3}) ", lambda o: "#" * min(6, len(o.group(1)) + 3) + " ", sMarkdown)
    except Exception as oError:
        log("Markdown not made: %s" % oError)
        return ""
    finally:
        shutil.rmtree(sWork, ignore_errors=True)


def transcriptLinkOnPage(sMarkup, sBase):
    """The address of a link whose words say transcript, as Blind Abilities' "Full Transcript" heading is; "" if none."""
    for oLink in re.finditer(r"(?is)<a\b[^>]*\bhref\s*=\s*[\"']([^\"'#][^\"']*)[\"'][^>]*>(.*?)</a>", sMarkup):
        sWords = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", oLink.group(2)))).strip()
        if len(sWords) <= 60 and re.search(r"(?i)\btranscript", sWords):
            return urllib.parse.urljoin(sBase, html.unescape(oLink.group(1)))
    return ""


def pageTranscript(oCache, sUrl, sTitle, bWholePage, bFollow=True):
    """(markdown, problem) for a transcript on a web page, or on the page its Transcript link leads to.
    FOLLOWED LINKS (17 December 2026, the third build): Blind Abilities titles its episodes "(Transcript Provided)",
    but the page's "Full Transcript" heading is only a link to a separate page, so 0 words were found under it."""
    dResult = oCache.fetch(sUrl)
    if not dResult.get("body"): return "", "the page did not come: %s %s" % (dResult.get("code"), dResult.get("error"))
    sMarkup = dResult["body"].decode("utf-8", "replace")
    sFragment = transcriptSection(sMarkup, bWholePage)
    if bFollow and (not sFragment or wordCount(re.sub(r"<[^>]+>", " ", sFragment)) < iMinWords):
        sLinked = transcriptLinkOnPage(sMarkup, sUrl)
        if sLinked and sLinked.rstrip("/") != sUrl.rstrip("/"):
            log("  following the page's transcript link: " + sLinked)
            return pageTranscript(oCache, sLinked, sTitle, True, False)
    if not sFragment: return "", ""
    sMarkdown = markdownOf(sFragment, sTitle)
    if wordCount(sMarkdown) < iMinWords: return "", "only %d words where the transcript should be" % wordCount(sMarkdown)
    return sMarkdown, ""


def findYtdlp():
    """yt-dlp on the PATH, beside DbDo, or fetched into DbDo's temp folder; '' when none can be had."""
    for sPlace in [shutil.which("yt-dlp") or "", os.path.join(sProject, "exec", "yt-dlp.exe"), os.path.join(os.environ.get("LOCALAPPDATA", ""), "DbDo", "yt-dlp.exe"),
                   os.path.join(sProject, "temp", "yt-dlp.exe")]:
        if sPlace and os.path.isfile(sPlace): return sPlace
    if platform.system() != "Windows": return ""
    sTarget = os.path.join(sProject, "temp", "yt-dlp.exe")
    try:
        os.makedirs(os.path.dirname(sTarget), exist_ok=True)
        say("Fetching yt-dlp, which reads the videos' captions.")
        log("GET " + sYtdlpUrl)
        urllib.request.urlretrieve(sYtdlpUrl, sTarget)
        return sTarget
    except Exception as oError:
        log("yt-dlp could not be fetched: %s" % oError)
        return ""


def captionParagraphs(sVtt):
    """Plain paragraphs from a WebVTT caption file: tags and timings out, the rolling repeats of automatic captions
    out, a paragraph ending where the speech paused two seconds or after about 150 words."""
    lParagraphs, lsWords, nLastEnd, sLastLine = [], [], None, ""
    for oCue in re.finditer(r"(?ms)^(\d+):(\d\d):(\d\d)\.(\d+) --> (\d+):(\d\d):(\d\d)\.(\d+)[^\n]*\n(.*?)(?:\n\s*\n|\Z)", sVtt):
        nStart = int(oCue.group(1)) * 3600 + int(oCue.group(2)) * 60 + int(oCue.group(3)) + float("0." + oCue.group(4))
        nEnd = int(oCue.group(5)) * 3600 + int(oCue.group(6)) * 60 + int(oCue.group(7)) + float("0." + oCue.group(8))
        if nLastEnd is not None and nStart - nLastEnd >= nPauseSeconds and lsWords:
            lParagraphs.append(" ".join(lsWords)); lsWords = []
        for sLine in oCue.group(9).splitlines():
            sLine = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", sLine))).strip()
            if not sLine or sLine == sLastLine: continue
            sLastLine = sLine
            lsWords += sLine.split()
            if len(lsWords) >= iParagraphWords and re.search(r"[.?!]$", sLine): lParagraphs.append(" ".join(lsWords)); lsWords = []
        nLastEnd = nEnd
    if lsWords: lParagraphs.append(" ".join(lsWords))
    # A plain paragraph that begins like Markdown would be read as structure; a backslash keeps it plain text.
    return "\n\n".join(re.sub(r"^([#>*+-]|\d+\.)", r"\\\1", s) for s in lParagraphs)


def videoTranscript(sYtdlp, sUrl):
    """(markdown, kind, problem) for a video's English captions: the creator's if any, else YouTube's automatic ones."""
    if not sYtdlp: return "", "", "yt-dlp is not here"
    sWork = tempfile.mkdtemp(prefix="DbDo-captions-")
    try:
        for sKind, sFlag in (("creator captions", "--write-subs"), ("automatic captions", "--write-auto-subs")):
            lsArgs = [sYtdlp, "--ignore-config", "--no-playlist", "--skip-download", sFlag, "--sub-langs", "en.*,en", "--sub-format", "vtt",
                      "--no-cookies-from-browser", "--socket-timeout", "30", "--retries", "2", "--sleep-requests", "1", "-o", os.path.join(sWork, "v.%(ext)s"), sUrl]
            if shutil.which("node"): lsArgs[1:1] = ["--js-runtimes", "node"]
            log("  " + " ".join(lsArgs))
            oRun = subprocess.run(lsArgs, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
            log("  yt-dlp exit %d; %s" % (oRun.returncode, (oRun.stderr or "").strip().replace("\n", " | ")[-400:]))
            lsFiles = sorted(glob.glob(os.path.join(sWork, "*.vtt")), key=lambda s: (".en." not in s, s))
            if lsFiles:
                with open(lsFiles[0], encoding="utf-8-sig", errors="replace") as f: sText = captionParagraphs(f.read())
                if wordCount(sText) >= iMinWords: return sText, sKind, ""
                return "", "", "only %d words of %s" % (wordCount(sText), sKind)
            if oRun.returncode != 0 and re.search(r"(?i)sign in|429|too many requests|bot", oRun.stderr or ""):
                return "", "", "YouTube refused: " + (oRun.stderr or "").strip().splitlines()[-1][:200]
        return "", "", ""
    except Exception as oError:
        return "", "", str(oError)
    finally:
        shutil.rmtree(sWork, ignore_errors=True)


def askTranscript(dRow, oCache, sYtdlp):
    """One presentation's answer: status found, none or failed, with its transcript."""
    lsProblems = []
    for sUrl in transcriptLinks(dRow["resources"]):
        sMarkdown, sProblem = pageTranscript(oCache, sUrl, dRow["title"], True)
        if sMarkdown: return {"status": "found", "source": "a page's transcript", "transcript_url": sUrl, "markdown": sMarkdown}
        if sProblem: lsProblems.append(sUrl + ": " + sProblem)
    if dRow["medium"] == "page" and not isMediaFile(dRow["url"]):
        sMarkdown, sProblem = pageTranscript(oCache, dRow["url"], dRow["title"], False)
        if sMarkdown: return {"status": "found", "source": "a page's transcript", "transcript_url": dRow["url"], "markdown": sMarkdown}
        if sProblem: lsProblems.append(dRow["url"] + ": " + sProblem)
    if dRow.get("source_url") and dRow.get("bOwnSource") and dRow["source_url"] != dRow["url"]:
        sMarkdown, sProblem = pageTranscript(oCache, dRow["source_url"], dRow["title"], False)
        if sMarkdown: return {"status": "found", "source": "a page's transcript", "transcript_url": dRow["source_url"], "markdown": sMarkdown}
        if sProblem: lsProblems.append(dRow["source_url"] + ": " + sProblem)
    if dRow["medium"] == "video":
        time.sleep(2)
        sMarkdown, sKind, sProblem = videoTranscript(sYtdlp, dRow["url"])
        if sMarkdown: return {"status": "found", "source": sKind, "transcript_url": dRow["url"], "markdown": sMarkdown}
        if sProblem: lsProblems.append(dRow["url"] + ": " + sProblem)
    bFailed = any(re.search(r"did not come|refused|not here|timed out", s) for s in lsProblems)
    if bFailed: return {"status": "failed", "problems": lsProblems}
    # Nothing published: a recording the kit can hear waits for speech recognition, which has its own time.
    if isMediaFile(dRow["url"]): return {"status": "listen", "problems": lsProblems}
    return {"status": "none", "problems": lsProblems}


def isMediaFile(sUrl):
    return dRowMedium(sUrl) == "audio" or sUrl.lower().split("?")[0].endswith(lsMediaEnds)


def dRowMedium(sUrl): return mediumOf(sUrl)


def listenTranscript(dRow):
    """(markdown, problem): the recording downloaded to a temporary folder and heard by the kit's transcribing."""
    try:
        import conversion
    except ImportError as oError:
        return "", "the kit's conversion module is not here: %s" % oError
    sWork = tempfile.mkdtemp(prefix="DbDo-listen-")
    try:
        sExt = os.path.splitext(dRow["url"].split("?")[0])[1].lower()
        sExt = sExt if sExt in lsMediaEnds else ".mp3"
        sMedia, sOut = os.path.join(sWork, "recording" + sExt), os.path.join(sWork, "transcript.md")
        oRequest = urllib.request.Request(dRow["url"], headers={"User-Agent": "Mozilla/5.0 (DbDo makeTechTraining)"})
        with urllib.request.urlopen(oRequest, timeout=120) as oResponse, open(sMedia, "wb") as f: shutil.copyfileobj(oResponse, f)
        log("  downloaded %s bytes from %s" % ("{:,}".format(os.path.getsize(sMedia)), dRow["url"]))
        sRoute = conversion.mediaConvert(sMedia, sOut, "md")
        if not sRoute or not os.path.isfile(sOut): return "", "the kit could not transcribe it"
        with open(sOut, encoding="utf-8-sig", errors="replace") as f: sMarkdown = f.read()
        # The kit's transcript opens with its own title line; the record has the title, so headings start at four.
        sMarkdown = re.sub(r"\A#\s[^\n]*\n+", "", sMarkdown)
        sMarkdown = re.sub(r"(?m)^(#{1,3}) ", lambda o: "#" * min(6, len(o.group(1)) + 2) + " ", sMarkdown).strip()
        if wordCount(sMarkdown) < iMinWords: return "", "only %d words were heard" % wordCount(sMarkdown)
        return sMarkdown, ""
    except Exception as oError:
        return "", "speech recognition failed: %s" % str(oError)[:300]
    finally:
        shutil.rmtree(sWork, ignore_errors=True)


def setFound(dRow, dAnswer):
    dRow["transcript"], dRow["transcript_source"] = dAnswer["markdown"], dAnswer["source"]


def gatherTranscripts(lPresentations, nBudget, nListen):
    """Fills each presentation's transcript from the kept answers; asks the web for due ones for at most nBudget
    seconds, then listens to recordings waiting for speech recognition for at most nListen seconds."""
    dCounts = {"found": 0, "none": 0, "failed": 0, "listen": 0, "asked": 0, "heard": 0, "waiting": 0, "not copied": 0}
    dSourceUses = {}
    for dRow in lPresentations: dSourceUses[dRow.get("source_url") or ""] = dSourceUses.get(dRow.get("source_url") or "", 0) + 1
    lDue, lListen = [], []
    for dRow in lPresentations:
        dRow["transcript"] = dRow["transcript_source"] = ""
        dRow["bOwnSource"] = dSourceUses.get(dRow.get("source_url") or "", 0) == 1
        if dRow["source"] in lsNoTranscriptSources: dCounts["not copied"] += 1; continue
        dAnswer = readAnswer(dRow)
        if isDue(dAnswer): lDue.append(dRow)
        elif dAnswer.get("status") == "listen": lListen.append(dRow)
        if dAnswer and dAnswer.get("status") == "found": setFound(dRow, dAnswer)
    nStart = nLastSaid = time.time()
    if lDue and nBudget > 0:
        say("Transcripts: %d presentation%s to look for on the web; up to %d seconds this time, a line every ten seconds." % (len(lDue), "" if len(lDue) == 1 else "s", nBudget))
        oCache = homerFetch.Cache(os.path.join(os.path.dirname(sTranscripts), "pages"), fLog=log, nDelay=1.0, iTimeout=60, iRetries=2)
        sYtdlp = findYtdlp() if any(d["medium"] == "video" for d in lDue) else ""
        # QUICK ONES FIRST (17 December 2026, the first two builds): a page took a second or two, but each video took
        # about sixteen, yt-dlp starting and YouTube answering, so five minutes looked at only 16 and 30 presentations,
        # mostly videos. Pages and recordings' episode pages now come first, and videos have what time is left.
        lDue.sort(key=lambda d: 1 if d["medium"] == "video" else 0)
        # YOUTUBE'S BOT CHECK (16:28, the second build): YouTube answered one video with "Sign in to confirm you're not a
        # bot". That is not gone around, by cookies or any other way: no more videos are asked this run, so YouTube is
        # not pressed, and the next build tries again.
        bYouTubeRefused = False
        for dRow in lDue:
            if time.time() - nStart > nBudget: break
            if bYouTubeRefused and dRow["medium"] == "video": continue
            try: dAnswer = askTranscript(dRow, oCache, sYtdlp)
            except Exception as oError: dAnswer = {"status": "failed", "problems": [str(oError)]}
            if any("YouTube refused" in sProblem for sProblem in dAnswer.get("problems", [])):
                bYouTubeRefused = True
                say("  YouTube asked to confirm this is not a bot, so no more videos are asked this time.")
            dAnswer = writeAnswer(dRow, dAnswer)
            dCounts["asked"] += 1
            log("Transcript %s: %s | %s%s" % (dAnswer["status"], dRow["title"], dAnswer.get("source", ""), (" | " + "; ".join(dAnswer.get("problems", []))) if dAnswer.get("problems") else ""))
            if dAnswer["status"] == "found": setFound(dRow, dAnswer)
            if dAnswer["status"] == "listen": lListen.append(dRow)
            if time.time() - nLastSaid >= 10:
                say("  transcripts: %d of %d looked for, %d seconds" % (dCounts["asked"], len(lDue), time.time() - nStart))
                nLastSaid = time.time()
        try: oCache.save()
        except Exception as oError: log("The page cache's manifest was not saved: %s" % oError)
    if lListen and nListen > 0:
        # Shortest first, so the most presentations are heard in the time given.
        lListen.sort(key=lambda d: d.get("minutes") or 999)
        # THE FASTER MODEL (17 December 2026, the first three builds): the kit's large turbo model took about a
        # recording's own length to hear it, so 511 recordings waited. Speech recognition here asks the kit for the
        # base model when it is installed; its transcripts are labelled speech recognition either way.
        os.environ.setdefault("HomerWhisperModel", "base")
        sWhisperDir = os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Whisper")
        log("Whisper models here: %s; asking first for one named like %s" % (", ".join(sorted(os.path.basename(s) for s in glob.glob(os.path.join(sWhisperDir, "ggml-*.bin")))) or "none found in " + sWhisperDir, os.environ["HomerWhisperModel"]))
        say("Speech recognition: %d recording%s to hear; up to %d seconds this time, one at a time." % (len(lListen), "" if len(lListen) == 1 else "s", nListen))
        nListenStart = time.time()
        for dRow in lListen:
            nUsed = time.time() - nListenStart
            # A recording is begun only when it can likely finish in the time left (Whisper here takes about a third of
            # a recording's length; a guess the log lets the next version correct).
            if nUsed > nListen or (dRow.get("minutes") and nUsed + dRow["minutes"] * 20 > nListen and dCounts["heard"] > 0): continue
            say("  hearing %s (%s minutes)" % (dRow["title"][:70], dRow.get("minutes") or "unknown"))
            nOne = time.time()
            sMarkdown, sProblem = listenTranscript(dRow)
            if sMarkdown: dAnswer = writeAnswer(dRow, {"status": "found", "source": "speech recognition", "transcript_url": dRow["url"], "markdown": sMarkdown}); setFound(dRow, dAnswer)
            else: writeAnswer(dRow, {"status": "failed" if "failed" in sProblem or "download" in sProblem else "none", "problems": [sProblem]})
            dCounts["heard"] += 1
            log("Heard %s in %d seconds: %s" % (dRow["title"], time.time() - nOne, "a transcript of %d words" % wordCount(sMarkdown) if sMarkdown else sProblem))
    dCounts["waiting"] = len(lDue) - dCounts["asked"]
    for dRow in lPresentations:
        if dRow["source"] in lsNoTranscriptSources: continue
        dAnswer = readAnswer(dRow)
        if dAnswer and dAnswer.get("status") in ("found", "none", "failed", "listen"): dCounts[dAnswer["status"]] += 1
    say("Transcripts: %d found, %d waiting for speech recognition, %d with none, %d failed (tried again next time), %d not yet looked for; %d looked for and %d heard this time."
        % (dCounts["found"], dCounts["listen"], dCounts["none"], dCounts["failed"], dCounts["waiting"], dCounts["asked"], dCounts["heard"]))
    return dCounts


def build(sText, sTarget, nBudget=0, nListen=0):
    lPresentations, dCategories, dSources = readDirectory(sText)
    say("Read %d presentations in %d categories, from %d sources." % (len(lPresentations), len(dCategories), len(dSources)))
    dTranscripts = gatherTranscripts(lPresentations, nBudget, nListen)
    sTemp = sTarget + ".building"
    if os.path.exists(sTemp): os.remove(sTemp)
    os.makedirs(os.path.dirname(sTarget), exist_ok=True)
    oDb = sqlite3.connect(sTemp)
    for sDdl in trail.systemDdl() + trail.tableDdl("presentations", "presentation_id", lsFields, ["title", "year", "source"], ["title", "year"], dColumnTypes):
        oDb.execute(sDdl)
    oDb.execute("CREATE INDEX idx_presentations_category ON presentations (category)")
    oDb.execute("CREATE INDEX idx_presentations_minutes ON presentations (minutes)")
    lsColumns = lsFields + ["url"]
    for dRow in sorted(lPresentations, key=lambda d: re.sub(r"^(a|an|the)\s+", "", d["title"].lower())):
        oDb.execute("INSERT INTO presentations (%s) VALUES (%s)" % (", ".join('"%s"' % s for s in lsColumns), ", ".join("?" * len(lsColumns))),
                    [dRow[s] if dRow[s] not in ("",) else None for s in lsColumns])
        log("Presentation: %s (%s) | %s | %s | %s" % (dRow["title"], dRow["year"] or "year unknown", dRow["category"], dRow["medium"], dRow["url"]))
    for sSource in {d["source"] for d in lPresentations if d["source"]}: dSources.setdefault(sSource, "")
    trail.addLookups(oDb, "presentations", "category", dCategories, "TechTraining")
    trail.addLookups(oDb, "presentations", "source", dSources, "TechTraining")
    trail.addLookups(oDb, "presentations", "series", {d["series"]: "" for d in lPresentations if d["series"]}, "TechTraining")
    trail.addLookups(oDb, "presentations", "medium", dMediaKinds, "TechTraining")
    trail.addLookups(oDb, "presentations", "transcript_source", dTranscriptKinds, "TechTraining")
    # THE FULL-TEXT INDEX (17 December 2026): made here, with the transcript, rather than added later by the template
    # check, so its columns are the ones a person would search.
    homerFts.createIndex(oDb, "presentations", "presentation_id", lsFtsColumns)
    homerFts.conform(oDb, "presentations_fts", log)
    # THE WEIGHTS (17 December 2026, the template audit): a presenter's name 5, a series 3, a category and summary 2, a
    # transcript 1, so a search for a presenter ranks their talks above talks that only mention them. checkTemplates'
    # dFtsWanted holds the same weights.
    homerFts.setRank(oDb, "presentations_fts", "bm25(%s)" % ", ".join("%.1f" % dFtsWeights.get(s, 1.0) for s in lsFtsColumns))
    homerFts.rebuild(oDb, "presentations_fts")
    # No views rows (7 December 2026): the views table is retired and no longer made; TechTraining.inix holds the views.
    # A STARTER LISTENING LIST: three short presentations come marked, so the listening_list report and a play list
    # from Play Media (Alt+Shift+P with records marked) show what they do the first time. Unmark them freely.
    for sTitle in lsStarterMarks:
        if oDb.execute("UPDATE presentations SET marked = 1 WHERE title = ?", (sTitle,)).rowcount: log("Marked as a starter: " + sTitle)
        else: log("Starter not found, so not marked: " + sTitle)
    oDb.commit()
    sIntegrity = oDb.execute("PRAGMA integrity_check").fetchone()[0]
    sFtsProblem = homerFts.integrityProblem(oDb, "presentations_fts")
    if sFtsProblem: sIntegrity = "full-text index: " + sFtsProblem
    iWithTranscript = oDb.execute("SELECT count(*) FROM presentations WHERE transcript IS NOT NULL").fetchone()[0]
    dCounts = {s: oDb.execute("SELECT count(*) FROM %s" % s).fetchone()[0] for s in ("presentations", "defs")}
    dMedia = dict(oDb.execute("SELECT medium, count(*) FROM presentations GROUP BY medium").fetchall())
    oDb.commit()
    oDb.execute("PRAGMA journal_mode = DELETE")
    oDb.execute("VACUUM")
    oDb.close()
    log("Integrity %s; counts %s; media %s" % (sIntegrity, dCounts, dMedia))
    if sIntegrity != "ok" or dCounts["presentations"] != len(lPresentations) or not lPresentations:
        os.remove(sTemp)
        raise RuntimeError("the new database failed its own check (integrity %s, %d of %d presentations); the old one is kept" % (sIntegrity, dCounts["presentations"], len(lPresentations)))
    os.replace(sTemp, sTarget)
    say("Wrote %s: %d presentations (%d audio, %d video, %d pages), %d with a transcript, %d pick-list values." % (sTarget, dCounts["presentations"], dMedia.get("audio", 0), dMedia.get("video", 0), dMedia.get("page", 0), iWithTranscript, dCounts["defs"]))
    return dCounts


def main(lsArgs):
    log("makeTechTraining.py started; %s; script %s" % (sVersion, os.path.abspath(__file__)))
    log("Python %s at %s on %s; cwd %s; command line %s" % (platform.python_version(), sys.executable, platform.platform(), os.getcwd(), " ".join(sys.argv)))
    dNumbers = {"--transcripts": 0, "--listen": 0}
    for sSwitch in list(dNumbers):
        if sSwitch in [a.lower() for a in lsArgs]:
            iAt = [a.lower() for a in lsArgs].index(sSwitch)
            bNumber = iAt + 1 < len(lsArgs) and re.match(r"^\d+$", lsArgs[iAt + 1])
            dNumbers[sSwitch] = float(lsArgs[iAt + 1]) if bNumber else (300 if sSwitch == "--transcripts" else 900)
            lsArgs = lsArgs[:iAt] + lsArgs[iAt + (2 if bNumber else 1):]
    nBudget, nListen = dNumbers["--transcripts"], dNumbers["--listen"]
    log("Transcript budget: %d seconds on the web, %d seconds of speech recognition; publishers not copied: %s" % (nBudget, nListen, "; ".join(lsNoTranscriptSources) or "none"))
    sSource = findDirectory(lsArgs)
    log("Directory: %s" % (sSource or "not found"))
    if not sSource:
        say("TechTraining.md was not found. Name it, or its folder, after makeTechTraining.")
        return 1
    say("Reading " + sSource)
    with open(sSource, encoding="utf-8-sig") as fSource: sText = fSource.read()
    build(sText, os.path.join(sProject, "templates", "TechTraining", "TechTraining.db"), nBudget, nListen)
    say("Log: " + sLogPath)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as oError:
        log("CRASH " + traceback.format_exc())
        print("makeTechTraining stopped: %s. The log is %s." % (oError, sLogPath))
        sys.exit(1)
