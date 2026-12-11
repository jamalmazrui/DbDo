r"""makeBeatles.py -- builds templates\Beatles\Beatles.db: the Beatles' songs, releases, tracks, recordings, people,
events, books and official videos, linked so that a song leads to who wrote it, where it was released, when it was
recorded and what plays it.

WHY (3 December 2026, Jamal: "Building on the work by Claude, create Beatles.db as an optional download in the
DbDoLibrary. As a huge Beatles fan, of course, you can also install it locally for me. Include whatever scripts are
needed in the build_release process to populate the database with accurate, free data. Make the best use of each DbDo
field and its functionality, combined with hotkeys."). Another Claude session wrote a harvester and a builder and ran
them on pages it had fetched elsewhere. This script makes that work a DbDo knowledge base: it fetches the pages itself,
politely, on this computer; harvestBeatles turns them into facts; and the database is built the way every DbDo
knowledge base is, with kbCore, so the build's template check, its packing and its library publishing all apply.

THE STEPS.
    fetch       every page in scripts\beatlesSources.json, one request a second, into data\Beatles\cache, plus the song
                pages the Beatles Bible's song index lists that the list lacks, and each song page's official video
                details from YouTube. Done when the last full fetch is more than 30 days old (7 after a fetch with
                failures), or with --refresh. --offline never fetches.
    harvest     harvestBeatles reads the cache into data\Beatles\SourceSnapshot.json, facts only: titles, dates,
                credits, catalogue numbers, places, track lists and links. No source's writing is copied; every note
                is written here from the facts.
    guard       a new snapshot replaces the old one only when no main table shrinks by more than a tenth, so a site
                that refuses the fetch, or changes its pages, cannot empty the database. The refused snapshot is kept
                as SourceSnapshot.rejected.json and the log names what shrank.
    check       MusicBrainz, whose core data is in the public domain (CC0), is asked for the Beatles' release groups.
                Each release whose title matches one gets a MusicBrainz link in its notes, and the log says where the
                first release year differs from the original UK edition's, so a disagreement can be looked into.
    build       the database, beside the old one, swapped in only when it is whole.

THE GROUP ONLY (3 December 2026, Jamal: "I only want data related to creations of two or more members of the group
together, so for example, not with the solo careers of the Beatles afterward, unless they were doing something
together"). A dated event or a book or film whose title names a single member, or another act such as Wings or Yoko
Ono, is left out, with its links; one that names the Beatles, or two or more members, stays. The log counts them.

FIELDS. Dates are TEXTDATE (a day, a month or a year, as the source knows it), so F2 checks them and a sort by date
reads in time order. A song's stream_url is its official recording on the Beatles' own YouTube channel, when one is
known, so Play Media (Control+P) plays the song from the Songs table itself. A track's length is minutes and seconds,
as it is heard. People keep only the fields this collection fills. Pick lists in defs give every category, market,
nation, role and publisher, so Control+F2 offers them.

    scripts\makeBeatles [--due] [--refresh] [--offline]

The build runs it with --due: nothing is done, and nothing said but one line, when the database is current. The log
goes to logs\DbDo-makeBeatles-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import datetime, io, json, os, re, sqlite3, subprocess, sys, time, traceback, unicodedata, urllib.error, urllib.parse, urllib.request

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore

iFailPercent, iRefreshDays, iRetryDays, iShrinkPercent, iTimeout, iTries = 5, 30, 7, 10, 40, 5
# A LITTLE OVER A SECOND (4 December 2026): at exactly one a second MusicBrainz answered 503 about one request in
# twenty on the first real run; it asks that clients stay under one a second, so the pause leaves a margin.
nPause = 1.2
sArtist = "b10bbbfc-cf9e-42e0-be17-e2c3e1d2600d"
sAgent = "DbDo-makeBeatles/1.0 (+https://github.com/JamalMazrui/DbDo)"
sBible = "https://www.beatlesbible.com"

sProject = kbCore.sProject
sDataDir = os.path.join(sProject, "data", "Beatles")
sCacheDir = os.path.join(sDataDir, "cache")
sSnapshot = os.path.join(sDataDir, "SourceSnapshot.json")
sStamp = os.path.join(sDataDir, "fetched.inix")
sDiscovered = os.path.join(sDataDir, "discovered.json")
sMusicBrainz = os.path.join(sDataDir, "musicbrainz.json")
sSources = os.path.join(sHere, "beatlesSources.json")
sHarvester = os.path.join(sHere, "harvestBeatles.py")
nLastRequest = 0.0
# THE PACE FOLLOWS THE SERVER (11 December 2026). The first Rolling Stones build asked MusicBrainz 2,869 times and
# got 1,161 busy answers (HTTP 503, Retry-After 1), each then waited out for five seconds or more: three hours where
# one would do. Now a busy answer slows every later request by a third of a second, up to three seconds apart, and
# each run of 100 answered requests speeds up a tenth of a second again, never below nPause; a retry waits what
# Retry-After asks plus a second, at least two seconds a try.
nPace, iCalm = 0.0, 0
nMaxPace = 3.0

# (fields, look, prime) for each table; every table then has notes, tags and url, as DbDo's do.
dSpecs = {
    "songs": (["title", "writer", "lead_vocal", "category", "stream_url"], ["title", "writer", "category"], ["title"]),
    "albums": (["title", "market", "release_date", "catalogue", "category", "source", "track_count"], ["title", "market", "release_date"],
               ["title", "market", "release_date", "catalogue", "category"]),
    "tracks": (["title", "release", "edition", "medium_part", "position", "length", "album_id", "stream_url"], ["title", "release", "position"],
               ["release", "edition", "medium_part", "position"]),
    "recordings": (["title", "version", "category", "recorded", "released", "source", "stream_url"], ["title", "version", "recorded"],
                   ["title", "version", "category", "recorded", "released", "source"]),
    "people": (["name", "role", "first_name", "middle_name", "last_name"], ["name", "role"], ["first_name", "middle_name", "last_name"]),
    "events": (["title", "event_date", "category", "place", "nation", "venue", "source"], ["title", "event_date", "category"],
               ["title", "event_date", "place", "nation", "venue", "source", "url"]),
    "books": (["title", "author", "published", "category", "source"], ["title", "author", "published"],
              ["title", "author", "published", "category", "source", "url"]),
    "videos": (["title", "publisher", "category", "stream_url"], ["title", "publisher"], ["title", "publisher", "stream_url"]),
}
dIds = {"songs": "song_id", "albums": "album_id", "tracks": "track_id", "recordings": "recording_id", "people": "person_id",
        "events": "event_id", "books": "book_id", "videos": "video_id"}
dTypes = {"album_id": "INTEGER NOT NULL REFERENCES albums(album_id) ON DELETE CASCADE", "event_date": "TEXTDATE", "position": "INTEGER",
          "published": "TEXTDATE", "recorded": "TEXTDATE", "release_date": "TEXTDATE", "released": "TEXTDATE", "track_count": "INTEGER"}
dMembers = {s: re.compile(r"\b(?:%s)\b" % p) for s, p in (("John", r"John Lennon|Lennon"), ("Paul", r"Paul McCartney|McCartney"),
            ("George", r"George Harrison|Harrison"), ("Ringo", r"Ringo Starr|Ringo|Starkey"), ("Pete", r"Pete Best"), ("Stuart", r"Stuart Sutcliffe|Sutcliffe"))}
lsOtherActs = ["Black Dyke Mills Band", "Bob Dylan", "Cilla Black", "Cream", "Jackie Lomax", "John & Yoko", "John and Yoko", "Linda McCartney", "Mary Hopkin",
               "Peter And Gordon", "Plastic Ono Band", "Radha Krshna Temple", "Wings", "Yoko Ono"]
dAlbumKinds = {"Albums": "Album", "Discography": "Album", "EPs": "EP", "Singles": "Single"}
dPicks = {"albums": ["category", "market"], "books": ["category"], "events": ["category", "nation"], "people": ["role"],
          "recordings": ["category"], "songs": ["category"], "videos": ["category", "publisher"]}
dKinds = {
    "contains_recording": "The track names this take, mix or performance.",
    "credited_on": "The person has the credit named in the link's notes.",
    "engineered": "The person is credited as engineer.",
    "named_in": "The person is named in the event's headline.",
    "other_edition": "Another listing of a release by the same title, in another market or catalogue.",
    "presents": "The track or video presents this song.",
    "produced": "The person is credited as producer.",
    "records_song": "The recording is of this song.",
    "sang_lead_on": "The person sang lead on this recording.",
    "worked_on_at": "The song was worked on at this session or event.",
    "wrote": "The person wrote the song or the book.",
}
dDescriptions = {
    ("*", ""): "The Beatles in a database: songs, releases around the world and their track lists, recordings and their credits, the people, a dated history of sessions, concerts and broadcasts, books and films, and official videos, all linked. Facts are gathered from the Beatles Bible, Wikipedia, the Beatles' official site, Open Library, JPGR and YouTube, and checked against MusicBrainz; each record's url is its source.",
    ("songs", ""): "Each song, instrumental or spoken piece the Beatles recorded or released, one a row. Shift+W ends with what it is related to; Enter goes to its recordings, the tracks that carry it, its writers, its sessions and its videos.",
    ("albums", ""): "Each release edition: an album, single or EP in one market, or a catalogue reference. track_count says how many tracks are listed; Enter goes to them, and to the same release in other markets.",
    ("tracks", ""): "One place on one release: its side or disc, its position and its length. Enter goes to the song it presents and to a named take or mix.",
    ("recordings", ""): "What was recorded: a song's sessions and credits, or a take, mix or live performance. Enter goes to the song and to who produced, engineered, sang or played.",
    ("people", ""): "The band, its producers, engineers, managers and guests, and the writers of its songs and books. Enter goes to what each is credited on.",
    ("events", ""): "The dated history: recording sessions, concerts, broadcasts, releases and milestones, earliest to latest by date. Enter goes to the songs worked on and the people named.",
    ("books", ""): "Books, films, television and music videos about or by the Beatles. Enter goes to the authors and directors.",
    ("videos", ""): "Official recordings on the Beatles' own YouTube channel. Play Media (Control+P) plays one.",
    ("songs", "title"): "The song's title.",
    ("songs", "writer"): "The published writing credit, such as Lennon-McCartney, which can differ from who wrote which part.",
    ("songs", "lead_vocal"): "Who sang lead, as published.",
    ("songs", "category"): "Which catalogue the song is from, such as Core catalogue or Archive release. Control+F2 lists them.",
    ("songs", "stream_url"): "The song's official recording on the Beatles' YouTube channel when one is known, else a YouTube search for the song. Play Media (Control+P) plays it, or the search's top match.",
    ("tracks", "stream_url"): "A YouTube search for the song. Play Media (Control+P) plays the top match; Open url shows the results.",
    ("recordings", "stream_url"): "A YouTube search for the song. Play Media (Control+P) plays the top match; Open url shows the results.",
    ("albums", "title"): "The release's title in this market.",
    ("albums", "market"): "The country it was released in, or Official catalogue, or a catalogue reference. Control+F2 lists them.",
    ("albums", "release_date"): "When this edition came out: a day, a month or a year, as the source knows it.",
    ("albums", "catalogue"): "The label and catalogue number, as the discography gives them.",
    ("albums", "category"): "Album, single, EP or reference listing. Control+F2 lists them.",
    ("albums", "source"): "The collection the edition came from.",
    ("albums", "track_count"): "How many tracks are listed for this edition. It keeps itself right as tracks are added or deleted.",
    ("tracks", "title"): "The title as this release lists it.",
    ("tracks", "release"): "The release's title.",
    ("tracks", "edition"): "Which edition of the release: market, date, catalogue number and category.",
    ("tracks", "medium_part"): "The side or disc.",
    ("tracks", "position"): "The track's number on its side or disc.",
    ("tracks", "length"): "The published length, in minutes and seconds.",
    ("tracks", "album_id"): "The release this track is on. Backspace from the tracks goes back to it.",
    ("recordings", "title"): "The song recorded.",
    ("recordings", "version"): "Which take, mix or performance, or Song profile credits for a song's sessions as a whole.",
    ("recordings", "category"): "Session overview, take, mix, demo or live performance. Control+F2 lists them.",
    ("recordings", "recorded"): "When it was recorded: the first day, month or year the source gives. The notes give every date.",
    ("recordings", "released"): "When it was first released.",
    ("recordings", "source"): "The collection the entry came from.",
    ("people", "name"): "The person's name as usually known.",
    ("people", "role"): "Band member, producer, engineer, songwriter, author and the like, for browsing. The links give each credit exactly. Control+F2 lists them.",
    ("people", "first_name"): "First name.",
    ("people", "middle_name"): "Middle name, when there is one.",
    ("people", "last_name"): "Last name, so a sort by it reads as a directory does.",
    ("events", "title"): "What happened, as the dated source heads it.",
    ("events", "event_date"): "The day, month or year.",
    ("events", "category"): "Recording session, concert, broadcast, release or milestone. Control+F2 lists them.",
    ("events", "place"): "The town or city.",
    ("events", "nation"): "The country. Control+F2 lists them.",
    ("events", "venue"): "The venue or studio.",
    ("events", "source"): "The collection the event came from; two sources may describe one day.",
    ("books", "title"): "The book's, film's or program's title.",
    ("books", "author"): "Its author, editor or director.",
    ("books", "published"): "The year it came out.",
    ("books", "category"): "Book, reference book, film, television or music video. Control+F2 lists them.",
    ("books", "source"): "The catalogue it came from.",
    ("videos", "title"): "The video's title on YouTube.",
    ("videos", "publisher"): "The channel that published it.",
    ("videos", "category"): "What kind of video it is.",
    ("videos", "stream_url"): "The video's address. Play Media (Control+P) plays it.",
}


def plural(iCount, sOne, sMany=""):
    return kbCore.plural(iCount, sOne, sMany)


def textKey(sText):
    """Letters and digits only, without accents or case, to match titles across sources."""
    return "".join(c for c in unicodedata.normalize("NFKD", (sText or "").casefold()) if c.isalnum())


def readJson(sPath, vDefault):
    if not os.path.isfile(sPath): return vDefault
    return json.loads(io.open(sPath, encoding="utf-8-sig").read())


def writeJson(sPath, vValue):
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    io.open(sPath + ".writing", "w", encoding="utf-8").write(json.dumps(vValue, ensure_ascii=False, sort_keys=True, indent=1))
    os.replace(sPath + ".writing", sPath)
    return sPath


def readStamp():
    """The last full fetch: {fetched, pages, failed}."""
    dStamp = {}
    if not os.path.isfile(sStamp): return dStamp
    for sLine in io.open(sStamp, encoding="utf-8-sig").read().splitlines():
        if "=" in sLine and not sLine.startswith(";"):
            sKey, sValue = sLine.split("=", 1)
            dStamp[sKey.strip()] = sValue.strip()
    return dStamp


def writeStamp(iPages, iFailed):
    lsLines = ["; When makeBeatles last fetched its pages, and how it went. Kept on this disk only.", "[Fetch]",
               "fetched=" + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "pages=%d" % iPages, "failed=%d" % iFailed]
    os.makedirs(sDataDir, exist_ok=True)
    io.open(sStamp, "wb").write(b"\xef\xbb\xbf" + ("\r\n".join(lsLines) + "\r\n").encode("utf-8"))
    return True


def fetchDue(lsArgs):
    """True when the pages should be fetched again: asked, never fetched, or the last fetch is old enough."""
    if "--offline" in lsArgs: return False
    if "--refresh" in lsArgs: return True
    dStamp = readStamp()
    if not dStamp.get("fetched"): return True
    try: dtLast = datetime.datetime.strptime(dStamp["fetched"], "%Y-%m-%d %H:%M:%S")
    except ValueError: return True
    iPages, iFailed = int(dStamp.get("pages", "0") or 0), int(dStamp.get("failed", "0") or 0)
    iDays = iRetryDays if iFailed * 100 > max(iPages, 1) * iFailPercent else iRefreshDays
    return datetime.datetime.now() - dtLast > datetime.timedelta(days=iDays)


def ensureLxml(oKb):
    """The harvester reads pages with lxml; it is installed for this user when missing, as the build fetches what it needs."""
    try:
        import lxml
        oKb.log("lxml %s" % lxml.__version__)
        return True
    except ImportError:
        pass
    oKb.say("Installing lxml, which reads the Beatles pages ...")
    lsCommand = [sys.executable, "-m", "pip", "install", "--user", "--quiet", "lxml"]
    iCode = subprocess.call(lsCommand)
    oKb.log("%s: exit code %d" % (" ".join(lsCommand), iCode))
    import site
    sUserSite = site.getusersitepackages()
    if sUserSite not in sys.path: sys.path.append(sUserSite)
    try:
        import lxml
        return True
    except ImportError as oError:
        oKb.log("lxml still missing: %s" % oError)
        return False


def isChallenge(binBody):
    """A browser-check page sent in place of the content."""
    sHead = binBody[:4000].decode("utf-8", "replace").lower()
    return "just a moment" in sHead or "verifying your browser" in sHead or "cf-chl" in sHead


def getUrl(sUrl, oKb):
    """The body at sUrl, one request a second at most, with up to three tries; (bytes, "") or (None, reason)."""
    global nLastRequest, nPace, iCalm
    sReason = ""
    if nPace < nPause: nPace = nPause
    for iTry in range(1, iTries + 1):
        nWait = nPace - (time.time() - nLastRequest)
        if nWait > 0: time.sleep(nWait)
        nLastRequest = time.time()
        try:
            oRequest = urllib.request.Request(sUrl, headers={"User-Agent": sAgent, "Accept": "text/html,application/json;q=0.9,*/*;q=0.8"})
            with urllib.request.urlopen(oRequest, timeout=iTimeout) as oResponse: binBody = oResponse.read()
            if isChallenge(binBody): raise ValueError("a browser-check page came instead of the content")
            iCalm += 1
            if iCalm >= 100 and nPace > nPause:
                nPace, iCalm = max(nPause, round(nPace - 0.1, 2)), 0
                oKb.log("PACE %.1f seconds between requests, after 100 answered in a row" % nPace)
            return binBody, ""
        except urllib.error.HTTPError as oError:
            sReason = "HTTP %d" % oError.code
            if oError.code not in (408, 429, 500, 502, 503, 504): break
            # A BUSY SERVER SAYS WHEN TO COME BACK (4 December 2026): five tries, waiting as long as Retry-After asks,
            # plus a second, and at least two seconds a try (the pace note above nLastRequest says why it is no longer five).
            try: nAfter = float(oError.headers.get("Retry-After") or 0)
            except (TypeError, ValueError): nAfter = 0
            oKb.log("TRY %d of %d failed for %s: %s%s" % (iTry, iTries, sUrl, sReason, (", Retry-After %g" % nAfter) if nAfter else ""))
            if oError.code in (429, 503) and nPace < nMaxPace:
                nPace, iCalm = min(nMaxPace, round(nPace + 0.3, 2)), 0
                oKb.log("PACE %.1f seconds between requests, since the server is busy" % nPace)
            if iTry < iTries: time.sleep(min(max(nAfter + 1, 2 * iTry), 60))
            continue
        except Exception as oError:
            sReason = str(oError)
        oKb.log("TRY %d of %d failed for %s: %s" % (iTry, iTries, sUrl, sReason))
        if iTry < iTries: time.sleep(5 * iTry)
    return None, sReason


def fetchList(dUrls, oKb, sLabel):
    """Fetches each page into the cache; answers (pages fetched, list of failures)."""
    os.makedirs(sCacheDir, exist_ok=True)
    lFailed = []
    iDone = 0
    for iIndex, (sKey, sUrl) in enumerate(sorted(dUrls.items()), 1):
        binBody, sReason = getUrl(sUrl, oKb)
        if binBody is None:
            lFailed.append((sKey, sUrl, sReason))
            oKb.log("FAILED %s %s: %s" % (sKey, sUrl, sReason))
        else:
            sPath = os.path.join(sCacheDir, sKey + ".html")
            io.open(sPath + ".part", "wb").write(binBody)
            os.replace(sPath + ".part", sPath)
            iDone += 1
            oKb.log("FETCHED %s %s: %d bytes" % (sKey, sUrl, len(binBody)))
        oKb.heartbeat("%s: %d of %d pages, %d failed so far." % (sLabel, iIndex, len(dUrls), len(lFailed)), iIndex == len(dUrls))
    return iDone, lFailed


def cachedText(sKey):
    sPath = os.path.join(sCacheDir, sKey + ".html")
    return io.open(sPath, encoding="utf-8", errors="replace").read() if os.path.isfile(sPath) else ""


def discover(dUrls, oKb):
    """Song pages the Beatles Bible's song index lists that the source list lacks, and the official video named by each
    song page's player: {key: url}, new ones only."""
    dNew = {}
    setKnown = set(dUrls.values())
    for sUrl, sSlug in re.findall(r'href="(' + re.escape(sBible) + r'/songs/([a-z0-9-]+)/)"', cachedText("biblesongs")):
        # NOT A SONG (4 December 2026): the index also links its feed and its pages, which the first run fetched as songs.
        if sSlug in ("feed", "page") or sSlug.startswith("page-"): continue
        if sUrl not in setKnown and "song_" + sSlug not in dUrls: dNew["song_" + sSlug] = sUrl
    for sKey in sorted(set(dUrls) | set(dNew)):
        if not sKey.startswith("song_"): continue
        oMatch = re.search(r"youtube(?:-nocookie)?\.com/embed/([-_\w]{11})", cachedText(sKey))
        if oMatch and "oembed_" + oMatch.group(1) not in dUrls:
            dNew["oembed_" + oMatch.group(1)] = "https://www.youtube.com/oembed?url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3D" + oMatch.group(1) + "&format=json"
    oKb.log("DISCOVERED %s: %s" % (plural(len(dNew), "page"), ", ".join(sorted(dNew)) or "none"))
    return dNew


def fetchMusicBrainz(oKb):
    """The Beatles' release groups from MusicBrainz, saved in data\\Beatles\\musicbrainz.json; answers how many."""
    sBase = "https://musicbrainz.org/ws/2/"
    binBody, sReason = getUrl(sBase + "artist/" + sArtist + "?fmt=json", oKb)
    if binBody is None:
        oKb.log("MUSICBRAINZ artist not read: %s" % sReason)
        return 0
    sName = json.loads(binBody.decode("utf-8")).get("name", "")
    if sName != "The Beatles":
        oKb.log("MUSICBRAINZ the artist id names %r, not The Beatles, so the check is skipped" % sName)
        return 0
    lGroups = []
    iOffset, iTotal = 0, 1
    while iOffset < iTotal:
        sUrl = sBase + "release-group?artist=%s&type=album|single|ep&limit=100&offset=%d&fmt=json" % (sArtist, iOffset)
        binBody, sReason = getUrl(sUrl, oKb)
        if binBody is None:
            oKb.log("MUSICBRAINZ release groups at %d not read: %s" % (iOffset, sReason))
            return 0
        dPage = json.loads(binBody.decode("utf-8"))
        iTotal = dPage.get("release-group-count", 0)
        lPage = dPage.get("release-groups", [])
        if not lPage: break
        lGroups += [{"id": d["id"], "title": d.get("title", ""), "date": d.get("first-release-date", ""), "type": d.get("primary-type", "") or "",
                     "secondary": d.get("secondary-types", []) or []} for d in lPage]
        iOffset += len(lPage)
    writeJson(sMusicBrainz, {"artist": sArtist, "fetched": datetime.datetime.now().strftime("%Y-%m-%d"), "groups": lGroups})
    oKb.log("MUSICBRAINZ %s of %d saved" % (plural(len(lGroups), "release group"), iTotal))
    return len(lGroups)


def fetchAll(oKb):
    """Every source page, then the discovered ones, then MusicBrainz. Answers (dUrls, pages, failures)."""
    dUrls = readJson(sSources, {})
    dUrls.update(readJson(sDiscovered, {}))
    oKb.say("Fetching %s for Beatles.db, one a second; this takes about %d minutes." % (plural(len(dUrls), "page"), len(dUrls) // 55 + 1))
    iDone, lFailed = fetchList(dUrls, oKb, "Beatles pages")
    dNew = discover(dUrls, oKb)
    if dNew:
        oKb.say("Fetching %s new since the list was made." % plural(len(dNew), "page"))
        iMore, lMoreFailed = fetchList(dNew, oKb, "New Beatles pages")
        iDone += iMore
        lFailed += lMoreFailed
        dKept = readJson(sDiscovered, {})
        dKept.update({s: u for s, u in dNew.items() if s not in {t[0] for t in lMoreFailed}})
        writeJson(sDiscovered, dKept)
        dUrls.update(dKept)
    iGroups = fetchMusicBrainz(oKb)
    dHosts = {}
    for sKey, sUrl, sReason in lFailed: dHosts[sUrl.split("/")[2]] = dHosts.get(sUrl.split("/")[2], 0) + 1
    oKb.log("FETCH DONE %d fetched, %d failed%s; MusicBrainz %d release groups" % (
        iDone, len(lFailed), (" (by site: " + ", ".join("%s %d" % t for t in sorted(dHosts.items())) + ")") if dHosts else "", iGroups))
    oKb.say("Fetched %s%s." % (plural(iDone, "page"), (", %d failed; the log names them" % len(lFailed)) if lFailed else ""))
    writeStamp(iDone + len(lFailed), len(lFailed))
    return dUrls, iDone, lFailed


def harvest(dUrls, oKb):
    """The facts in the cached pages, as a snapshot dictionary."""
    import harvestBeatles
    oData = harvestBeatles.Collection(harvestBeatles.Path(sCacheDir), dUrls)
    for fnStep in (oData.seedPeople, oData.wikiSongs, oData.history, oData.live, oData.bibleSongs, oData.countryReleases,
                   oData.officialAlbums, oData.wikiTracks, oData.currentReleases, oData.publications):
        try:
            fnStep()
        except Exception as oError:
            oKb.log("HARVEST %s failed: %s\n%s" % (fnStep.__name__, oError, traceback.format_exc()))
            raise
        oKb.log("HARVEST %s: %s" % (fnStep.__name__, ", ".join("%s %d" % (t, len(r)) for t, r in sorted(oData.dTables.items()))))
    return oData.finish()


def shrinkage(dOld, dNew):
    """The main tables the new snapshot has more than a tenth fewer rows in: [(table, old, new)]."""
    lShrunk = []
    for sTable in ("songs", "albums", "tracks", "recordings", "events", "people"):
        iOld, iNew = len(dOld.get("tables", {}).get(sTable, {})), len(dNew.get("tables", {}).get(sTable, {}))
        if iOld and iNew * 100 < iOld * (100 - iShrinkPercent): lShrunk.append((sTable, iOld, iNew))
    return lShrunk


def snapshotStale():
    """True when the pages were fetched after the snapshot was written, so the snapshot is not what the cache holds.
    WHY (4 December 2026). The first real run fetched 931 pages and found 261 official videos, and the next DbDo.zip
    carried the older snapshot made elsewhere, which unzipping put over the new one: the build went back to 27 videos.
    The zip no longer carries the snapshot, and a snapshot is made again from the cache unless it says it was made from
    the last fetch. File times are not trusted, since unzipping can give a file any date."""
    dStamp = readStamp()
    if not dStamp.get("fetched") or not os.path.isdir(sCacheDir) or not os.listdir(sCacheDir): return False
    return readJson(sSnapshot, {}).get("fromFetch") != dStamp["fetched"]


def markWeighed():
    """Judged once: a kept snapshot is marked as weighed against the last fetch, so the next build does not read the
    pages again only to reach the same answer; the next fetch starts it over."""
    dOld = readJson(sSnapshot, {})
    if not dOld: return False
    dOld["fromFetch"] = readStamp().get("fetched", "")
    return writeJson(sSnapshot, dOld)


def refreshSnapshot(lsArgs, oKb):
    """Fetches and harvests when due, or harvests the cache again when the snapshot is older than it, keeping the new
    snapshot only when it is as full as the old. Answers True when a snapshot is there to build from."""
    bFetch = fetchDue(lsArgs)
    bStale = not bFetch and snapshotStale()
    if not bFetch and not bStale: return os.path.isfile(sSnapshot)
    if not ensureLxml(oKb):
        oKb.say("lxml could not be installed, so the pages were not read; Beatles.db is built from the facts already gathered.")
        return os.path.isfile(sSnapshot)
    if bFetch:
        dUrls, iDone, lFailed = fetchAll(oKb)
        if not iDone: return os.path.isfile(sSnapshot)
    else:
        oKb.say("The facts are older than the pages last fetched, so they are read again from the pages kept on this computer.")
        dUrls = readJson(sSources, {})
        dUrls.update(readJson(sDiscovered, {}))
    try:
        dNew = harvest(dUrls, oKb)
    except Exception as oError:
        # A SITE THAT CHANGED ITS PAGES is not a reason to lose the database: the facts already gathered stay.
        oKb.say("The new pages could not be read (%s); Beatles.db is built from the facts already gathered." % oError)
        markWeighed()
        return os.path.isfile(sSnapshot)
    dOld = readJson(sSnapshot, {})
    lShrunk = shrinkage(dOld, dNew)
    if lShrunk:
        writeJson(os.path.join(sDataDir, "SourceSnapshot.rejected.json"), dNew)
        sWhat = "; ".join("%s from %d to %d" % t for t in lShrunk)
        oKb.log("GUARD the new facts are kept apart, since tables shrank: " + sWhat)
        oKb.say("The new facts were not used, since some tables shrank (%s); Beatles.db keeps the facts it had." % sWhat)
        markWeighed()
        return os.path.isfile(sSnapshot)
    dNew["fromFetch"] = readStamp().get("fetched", "")
    writeJson(sSnapshot, dNew)
    oKb.log("SNAPSHOT %s: %s" % (sSnapshot, ", ".join("%s %d" % (t, len(r)) for t, r in sorted(dNew["tables"].items()))))
    return True


def memberCount(sText):
    """How many of the Beatles, early members included, a title names."""
    return len({sMember for sMember, oPattern in dMembers.items() if oPattern.search(sText or "")})


def outOfScope(sTitle):
    """The reason a dated event or a screen or book title is about one member's own work, or another act's, and so
    outside this database; "" when it is the group's. Jamal, 3 December 2026: "I only want data related to creations of
    two or more members of the group together, so for example, not with the solo careers of the Beatles afterward,
    unless they were doing something together." A title that names the Beatles, or two or more members, stays; one
    that names a single member stays out; so does one about another act, such as Wings, Yoko Ono or Jackie Lomax."""
    # The Ballad of John and Yoko is the Beatles' own single, though its title names a couple.
    if re.search(r"(?i)\bbeatles\b|ballad of john and yoko", sTitle or ""): return ""
    oAct = re.search(r"(?i)" + "|".join(re.escape(s) for s in lsOtherActs), sTitle or "")
    if oAct and memberCount(sTitle) < 2: return "about " + oAct.group(0)
    if memberCount(sTitle) == 1: return "names one member"
    return ""


def dateValue(sText):
    """A TEXTDATE value from the source's: the first year-month-day, year-month or year in it; "" when none."""
    oMatch = re.search(r"\b(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?\b", sText or "")
    return "-".join(s for s in oMatch.groups() if s) if oMatch else ""


def youtubeSearchUrl(sArtist, sTitle):
    """THE ADDRESS OF A YOUTUBE SEARCH FOR A SONG (5 December 2026, Jamal: "I would like Beatles.db and MichaelJackson.db
    to use the YouTube url syntax that searches for a track based on parameters in the url"). For a song with no known
    official recording, https://www.youtube.com/results?search_query=<artist> <title> is the best address there is: Open
    url shows the results in a browser, the address never goes stale as one video's can, and the kit's player plays
    the top match, which for a well-known recording is usually the official one (kit 1.402.0, Mpv.playableTarget).
    A version note in brackets, such as "(Take 2)" or "[Live]", is left out of the search, since it narrows it to
    nothing more often than it helps. Empty when there is no title.

    HERE, NOT IN KBCORE: kbCore's code is part of every knowledge base's fingerprint, so a change there rebuilds them
    all, TalkingBookTopics and AppHelpGuides among them. makeMichaelJackson already imports this script and counts it in
    its own fingerprint, so the two music databases share this and nothing else is rebuilt."""
    sTitle = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]\s*", " ", sTitle or "").strip()
    if not sTitle: return ""
    sQuery = " ".join(s for s in ((sArtist or "").strip(), sTitle) if s)
    return "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(sQuery)


def isYoutubeSearch(sUrl):
    """True for an address youtubeSearchUrl makes, so a saved search can tell a search from an official recording."""
    return "youtube.com/results?search_query=" in (sUrl or "")


def rowFor(sTable, dRow):
    """The row's values for its table, mending what the fields expect."""
    dOut = {s: dRow.get(s) for s in dSpecs[sTable][0] + ["notes", "tags", "url"] if s != "album_id" and dRow.get(s) not in (None, "")}
    for sField in ("event_date", "published", "recorded", "release_date", "released"):
        if sField in dOut and dOut[sField] != dateValue(str(dOut[sField])):
            sOriginal = str(dOut[sField])
            dOut[sField] = dateValue(sOriginal) or None
            dOut["notes"] = (dOut.get("notes") or "").rstrip() + "\n\n- %s, as the source gives it: %s" % (sField.replace("_", " ").capitalize(), sOriginal)
    if sTable == "albums":
        # ONE WORD FOR ONE KIND (3 December 2026): the discographies head their sections Albums, Singles and EPs, one
        # country's EP section EP, Costa Rica's list Discography, and Germany's East German releases East Germany.
        if dOut.get("category") == "East Germany": dOut["market"], dOut["category"] = "East Germany", "Album"
        dOut["category"] = dAlbumKinds.get(dOut.get("category"), dOut.get("category"))
    if sTable == "tracks" and dRow.get("duration_seconds"):
        iSeconds = int(dRow["duration_seconds"])
        dOut["length"] = "%d:%02d" % (iSeconds // 60, iSeconds % 60)
    return dOut


def insertRow(oDb, sTable, dValues):
    lsNames = list(dValues)
    return oDb.execute('INSERT INTO "%s" (%s) VALUES (%s) RETURNING "%s", prime' % (
        sTable, ", ".join('"%s"' % s for s in lsNames), ", ".join("?" for s in lsNames), dIds[sTable]), [dValues[s] for s in lsNames]).fetchone()


def musicBrainzNotes(oDb, oKb):
    """A MusicBrainz link in the notes of each release whose title one release group has, and the years compared."""
    dGroups = {}
    for dGroup in readJson(sMusicBrainz, {}).get("groups", []): dGroups.setdefault(textKey(dGroup["title"]), []).append(dGroup)
    # THE BEST MATCH, NOT THE ONLY ONE (4 December 2026): "The Beatles (White Album)" matched a 2000 release of that
    # name rather than the 1968 album, which MusicBrainz calls "The Beatles". A title is tried whole and without what is
    # in brackets, and among the groups found, a plain album or single (no secondary type) comes first, then the earliest.
    if not dGroups:
        oKb.log("MUSICBRAINZ no release groups saved yet, so none is linked")
        return 0
    iLinked, lDiffer = 0, []
    for iId, sTitle, sMarket, sDate, sNotes in oDb.execute("SELECT album_id, title, market, release_date, coalesce(notes, '') FROM albums").fetchall():
        lMatch = dGroups.get(textKey(sTitle), []) + dGroups.get(textKey(re.sub(r"\s*[\(\[].*?[\)\]]", "", sTitle or "")), [])
        if not lMatch: continue
        dGroup = sorted(lMatch, key=lambda d: (bool(d["secondary"]), d["date"] or "9999"))[0]
        sKind = " ".join([dGroup["type"]] + dGroup["secondary"]).strip().lower() or "release"
        sLine = "- MusicBrainz: [%s](https://musicbrainz.org/release-group/%s), %s, first released %s" % (dGroup["title"], dGroup["id"], sKind, dGroup["date"] or "on an unknown date")
        oDb.execute("UPDATE albums SET notes = ? WHERE album_id = ?", (sNotes.rstrip() + "\n" + sLine, iId))
        iLinked += 1
        # A RELEASE WITH NO DATE (4 December 2026): the first build with the fuller facts stopped here on a UK release
        # whose date the source does not give; such a release, or a group with no date, is simply not compared.
        sOurs, sTheirs = (sDate or "")[:4], (dGroup["date"] or "")[:4]
        if sMarket == "United Kingdom" and sOurs and sTheirs and sOurs != sTheirs:
            lDiffer.append("%s: UK edition %s, MusicBrainz %s" % (sTitle, sDate, dGroup["date"]))
    oKb.log("MUSICBRAINZ %s linked; %s whose UK year differs: %s" % (plural(iLinked, "release"), plural(len(lDiffer), "title"), "; ".join(lDiffer) or "none"))
    if lDiffer: oKb.say("MusicBrainz gives another first year for %s; the log names them." % plural(len(lDiffer), "UK release"))
    return iLinked


def build(oKb, dSnapshot):
    import makeMusicTrail as trail
    dRows = dSnapshot["tables"]
    oKb.log("SNAPSHOT pages read: %s" % dSnapshot.get("harvest", {}).get("pages", {}))
    # A song's stream_url: the official video that presents it, when one does.
    dVideoFor = {}
    for t1, k1, sKind, t2, k2, sUrl, sDetail in dSnapshot["maps"]:
        if t1 == "videos" and sKind == "presents" and t2 == "songs" and k1 in dRows.get("videos", {}): dVideoFor.setdefault(k2, dRows["videos"][k1].get("stream_url"))
    for sKey, sStream in dVideoFor.items():
        if sKey in dRows["songs"] and sStream: dRows["songs"][sKey]["stream_url"] = sStream
    # A YOUTUBE SEARCH WHERE NO OFFICIAL RECORDING IS KNOWN (5 December 2026, Jamal: "use the YouTube url syntax that
    # searches for a track based on parameters in the url ... so Control+P plays a YouTube music video of the current
    # record track"). A song without an official video, and every track and recording, gets the address of a YouTube
    # search for the Beatles and its title (youtubeSearchUrl, above). Play Media plays the search's top match through the
    # kit's player; Open url shows the results. An official address is never replaced, so Playable-Songs still lists
    # only those.
    dSearches = {}
    for sTable in ("songs", "tracks", "recordings"):
        for dRow in dRows.get(sTable, {}).values():
            if dRow.get("stream_url") or not dRow.get("title"): continue
            dRow["stream_url"] = youtubeSearchUrl("The Beatles", dRow["title"])
            dSearches[sTable] = dSearches.get(sTable, 0) + 1
    oKb.log("SEARCHES YouTube search addresses given: %s" % (", ".join("%s %d" % t for t in dSearches.items()) or "none"))
    # THE GROUP ONLY (3 December 2026): see outOfScope. Their links go with them, as a link with a missing end is skipped.
    for sTable in ("events", "books"):
        dDropped = {k: outOfScope(d.get("title", "")) for k, d in dRows.get(sTable, {}).items()}
        dDropped = {k: v for k, v in dDropped.items() if v}
        for sKey in dDropped: del dRows[sTable][sKey]
        oKb.log("SCOPE %s: %s left out as solo or another act's; for example %s" % (sTable, plural(len(dDropped), "record"),
                "; ".join("%s (%s)" % (k.split("\t")[-1] if "\t" in k else k, v) for k, v in list(dDropped.items())[:8]) or "none"))
    dCounts = {}
    for dTrack in dRows["tracks"].values(): dCounts[dTrack["album"]] = dCounts.get(dTrack["album"], 0) + 1
    for sKey, dAlbum in dRows["albums"].items(): dAlbum["track_count"] = 0
    oDb = oKb.newDatabase()
    oDb.execute("PRAGMA foreign_keys = ON")
    dAllTypes = {s: "TEXTLINE" for t in dSpecs.values() for s in t[0]}
    dAllTypes.update(dTypes)
    for sTable, (lsFields, lsLook, lsPrime) in dSpecs.items():
        oKb.table(oDb, sTable, dIds[sTable], lsFields, lsLook, lsPrime, dAllTypes)
    for sStatement in ('CREATE INDEX "idx_tracks_album_id" ON tracks (album_id, medium_part, position)',
                       'CREATE INDEX "idx_events_event_date" ON events (event_date)',
                       'CREATE INDEX "idx_albums_release_date" ON albums (release_date)',
                       # track_count keeps itself right as tracks are added, deleted or moved to another release.
                       "CREATE TRIGGER trg_tracks_count_insert AFTER INSERT ON tracks BEGIN UPDATE albums SET track_count = coalesce(track_count, 0) + 1 WHERE album_id = NEW.album_id; END",
                       "CREATE TRIGGER trg_tracks_count_delete AFTER DELETE ON tracks BEGIN UPDATE albums SET track_count = track_count - 1 WHERE album_id = OLD.album_id; END",
                       "CREATE TRIGGER trg_tracks_count_update AFTER UPDATE OF album_id ON tracks WHEN OLD.album_id IS NOT NEW.album_id BEGIN UPDATE albums SET track_count = track_count - 1 WHERE album_id = OLD.album_id; UPDATE albums SET track_count = coalesce(track_count, 0) + 1 WHERE album_id = NEW.album_id; END"):
        oDb.execute(sStatement)
    dRefs = {}
    for sTable in dSpecs:
        for sKey, dRow in dRows.get(sTable, {}).items():
            dValues = rowFor(sTable, dRow)
            if sTable == "tracks":
                dAlbum = rowFor("albums", dRows["albums"][dRow["album"]])
                dValues["album_id"] = dRefs["albums", dRow["album"]][0]
                dValues["edition"] = " / ".join(str(dAlbum.get(s) or "") for s in ("market", "release_date", "catalogue", "category"))
            try:
                dRefs[sTable, sKey] = insertRow(oDb, sTable, dValues)
            except sqlite3.IntegrityError as oError:
                oKb.log("DUPLICATE %s %r: %s; %r" % (sTable, sKey, oError, dValues))
                raise
        oKb.log("ROWS %s: %d" % (sTable, len(dRows.get(sTable, {}))))
    lMaps = [list(l) for l in dSnapshot["maps"]]
    dByTitle = {}
    for sKey, dAlbum in dRows["albums"].items(): dByTitle.setdefault(textKey(dAlbum["title"]), []).append(sKey)
    for lsKeys in dByTitle.values():
        if len(lsKeys) < 2: continue
        lsKeys.sort(key=lambda s: (dRows["albums"][s].get("market") != "Official catalogue", -dCounts.get(s, 0), s))
        for sOther in lsKeys[1:]: lMaps.append(["albums", lsKeys[0], "other_edition", "albums", sOther, "", "The same title in another listing; the editions can differ."])
    iSkipped = 0
    for t1, k1, sKind, t2, k2, sUrl, sDetail in lMaps:
        if (t1, k1) not in dRefs or (t2, k2) not in dRefs:
            iSkipped += 1
            continue
        sNotes = "\n\n".join(s for s in (sDetail, "[Source](%s)" % sUrl if sUrl else "") if s)
        oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES (?, ?, ?, ?, ?, ?)",
                    (t1, dRefs[t1, k1][1], sKind, t2, dRefs[t2, k2][1], sNotes or None))
    oKb.log("MAPS %d written, %d skipped for a missing end" % (oDb.execute("SELECT count(*) FROM maps").fetchone()[0], iSkipped))
    musicBrainzNotes(oDb, oKb)
    oKb.describe(oDb, dDescriptions)
    for sTable, lsFields in sorted(dPicks.items()):
        for sField in lsFields:
            lsValues = [r[0] for r in oDb.execute('SELECT DISTINCT "%s" FROM "%s" WHERE coalesce("%s", \'\') <> \'\'' % (sField, sTable, sField))]
            for iOrdinal, sValue in enumerate(sorted(lsValues, key=str.lower), 1):
                oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal) VALUES ('makeBeatles', ?, ?, ?, ?)", (sTable, sField, sValue, iOrdinal))
            oKb.log("PICK LIST %s.%s: %d values" % (sTable, sField, len(lsValues)))
    for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeBeatles', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
    oKb.facts(oDb, {
        "license": "Facts and links only; no source's writing is copied. Wikipedia facts under CC BY-SA 4.0; MusicBrainz data CC0",
        "licenseUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
        "notice": ("Facts gathered from The Beatles Bible (beatlesbible.com), Wikipedia (CC BY-SA 4.0), thebeatles.com, Open Library, "
                   "JPGR and YouTube, and checked against MusicBrainz (CC0). Each record's url is its source. Notes are written for DbDo."),
        "source": "The Beatles Bible, Wikipedia, thebeatles.com, Open Library, JPGR, YouTube and MusicBrainz",
        "sourceUrl": "https://www.beatlesbible.com",
    })
    oKb.index(oDb, "songs", "song_id", ["title", "writer", "lead_vocal", "notes", "tags"], "bm25(12.0, 5.0, 3.0, 1.0, 2.0)", ["yesterday", "harrison"], ["title"])
    oKb.index(oDb, "recordings", "recording_id", ["title", "version", "notes", "tags"], "bm25(12.0, 5.0, 1.0, 2.0)", ["\"george martin\"", "mellotron"], ["title", "version"])
    oKb.index(oDb, "people", "person_id", ["name", "role", "notes", "tags"], "bm25(12.0, 5.0, 1.0, 2.0)", ["engineer", "epstein"], ["name"])
    oKb.index(oDb, "events", "event_id", ["title", "venue", "place", "notes", "tags"], "bm25(12.0, 5.0, 4.0, 1.0, 2.0)", ["cavern", "\"shea stadium\""], ["event_date", "title"])
    oKb.index(oDb, "books", "book_id", ["title", "author", "notes", "tags"], "bm25(12.0, 5.0, 1.0, 2.0)", ["lewisohn", "anthology"], ["title"])
    lsAudit = []
    if oDb.execute("SELECT count(*) FROM albums a WHERE track_count <> (SELECT count(*) FROM tracks t WHERE t.album_id = a.album_id)").fetchone()[0]: lsAudit.append("a track count is wrong")
    if oDb.execute("PRAGMA foreign_key_check").fetchall(): lsAudit.append("a track names no release")
    if lsAudit: raise ValueError("; ".join(lsAudit))
    dTotals = {s: oDb.execute('SELECT count(*) FROM "%s"' % s).fetchone()[0] for s in dSpecs}
    iPlayable = oDb.execute("SELECT count(*) FROM songs WHERE coalesce(stream_url, '') <> '' AND stream_url NOT LIKE '%youtube.com/results?%'").fetchone()[0]
    oKb.log("TOTALS " + ", ".join("%s %d" % t for t in dTotals.items()) + "; %d songs with an official recording" % iPlayable)
    sSummary = "%s, %s, %s, %s and %s" % (plural(dTotals["songs"], "song"), plural(dTotals["albums"], "release"), plural(dTotals["tracks"], "track"),
                                          plural(dTotals["events"], "dated event"), plural(dTotals["people"], "person", "people"))
    return oKb.finish(oDb, sSummary)


def main(lsArgs):
    lsArgs = [s.lower() for s in lsArgs]
    lsUnknown = [s for s in lsArgs if s not in ("--due", "--offline", "--refresh")]
    if lsUnknown:
        print("makeBeatles does not know %s. It takes --due, --offline and --refresh." % ", ".join(lsUnknown))
        return 1
    oKb = kbCore.Builder("Beatles", "Beatles", __file__)
    sTemplate = oKb.sTemplate
    oKb.lsSources = [sSnapshot] + ([os.path.join(sTemplate, s) for s in os.listdir(sTemplate) if s.lower().endswith((".inix", ".sql", ".dbdo"))] if os.path.isdir(sTemplate) else [])
    lsExtra = [sHarvester, sSources]
    bFetch = fetchDue(lsArgs)
    if "--due" in lsArgs and not bFetch and not snapshotStale() and not oKb.isDue(lsExtra):
        print("Beatles.db is current.")
        return 0
    oKb.startLog()
    oKb.log("data %s; cache %s; fetch %s; last fetch %s" % (sDataDir, sCacheDir, "due" if bFetch else "not due", readStamp() or "never"))
    try:
        if not refreshSnapshot(lsArgs, oKb):
            oKb.say("Beatles.db was not built: there are no Beatles facts yet in %s, and the pages could not be fetched." % sDataDir)
            return 1
        oKb.isDue(lsExtra)
        return build(oKb, readJson(sSnapshot, {}))
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("Beatles.db was not built: %s" % oError)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
