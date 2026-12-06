r"""makeMichaelJackson.py -- builds templates\MichaelJackson\MichaelJackson.db: Michael Jackson's whole music career,
the Jackson 5 and the Jacksons included -- every official album, single and EP, the tracks on each, the recordings and
who produced, wrote, sang and played on them, the songs, the people and groups, and the concerts MusicBrainz knows.

WHY (3 December 2026, Jamal: "Now give me MichaelJackson.db and support files. In this case, I want data for his whole
music career, including the Jackson 5 and beyond."). It follows Beatles.db, made the same day, and shares its fetcher.

THE SOURCE. MusicBrainz, the open music encyclopedia of the MetaBrainz Foundation, a nonprofit; its core data is in the
public domain (CC0), so the database can be shared freely. Its web service answers in JSON, one request a second, as its
rules ask. Every answer is kept in data\MichaelJackson\mb, so a rebuild needs no network, and the whole set is asked for
again when the last fetch is more than 30 days old (7 after one with failures), or with --refresh. --offline never
fetches.

THE SUPPLEMENT (3 December 2026, learned from ChatGPT's own MichaelJackson.db, which Jamal shared). ChatGPT built one
from Wikipedia: its tours, tour dates, award shows and television specials (425 events, where MusicBrainz lists few),
eleven official videos on his YouTube channel, and his videography, films and books, with their directors. Those facts
are kept in data\MichaelJackson\Supplement.json and joined to MusicBrainz's: events, videos and works below. Its scope
rules are kept too: after Michael left the Jacksons in 1984, a Jacksons release keeps only the tracks he is credited
on (so 2300 Jackson Street keeps its title track), and the Jacksons' events after his death are left out.

THE ARTISTS are found by searching, not by fixed ids, and the log says which were chosen and why: Michael Jackson the
person born in 1958, and the groups the Jackson 5 and the Jacksons.

THE TABLES.
    albums      each official release group: an album, single or EP, live, compilation or soundtrack, with its first
                release date and one official release's country, label and catalogue number.
    tracks      the tracks of that release, side or disc and position, with their length.
    recordings  each distinct recording, its artist credit, version, length and first release, and its credits in notes.
    songs       each song (a MusicBrainz work), its writers and first release; stream_url plays it when MusicBrainz knows
                a free official stream, so Play Media (Control+P) works from Songs.
    people      every person and group named: the artists, members, writers, producers, engineers and musicians.
    events      concerts, tour dates, award shows and television specials, from MusicBrainz and the supplement.
    videos      official videos on his YouTube channel; Play Media (Control+P) plays one.
    works       his films, television appearances, music videos, video releases and books, with their makers.
The links: a video or music video presents a song; a person directed or wrote a work in works; a track contains a recording, a recording records a song, a person wrote a song, produced or recorded a
release, is credited on a recording, or is a member of a group.

THE SEARCHES, SETTINGS AND REPORTS are written by this script into the template folder after the database is built, and
a saved search is kept only when it finds records in the new database, since the build's template check stops on one
that finds none. If the build fails, no half-made template folder is left for the check to stop on.

    scripts\makeMichaelJackson [--due] [--refresh] [--offline]

The log goes to logs\DbDo-makeMichaelJackson-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import datetime, hashlib, io, json, os, re, shutil, sys, time, traceback, urllib.parse

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore
import makeBeatles as web

iFailPercent, iPageSize, iRefreshDays, iReleasePages, iRetryDays = 5, 100, 30, 3, 7
sMbApi = "https://musicbrainz.org/ws/2/"
sMbSite = "https://musicbrainz.org/"

sProject = kbCore.sProject
sDataDir = os.path.join(sProject, "data", "MichaelJackson")
sMbDir = os.path.join(sDataDir, "mb")
sStamp = os.path.join(sDataDir, "fetched.inix")
dState = {"bFetch": False, "bOffline": False, "iFetched": 0, "iFailed": 0, "iCached": 0, "iGaps": 0, "lsFailed": []}
# TRACKS KEPT FROM A LATER JACKSONS RELEASE WITHOUT HIS CREDIT (4 December 2026): MusicBrainz does not credit him on
# every recording he is on, so a release named here keeps the tracks named, by title.
dKeepTracks = {"2300 Jackson Street": ["2300 Jackson Street"]}

# (name, MusicBrainz type, a word that a right match's disambiguation or birth year shows, or "")
lArtists = [("Michael Jackson", "Person", "1958"), ("The Jackson 5", "Group", ""), ("The Jacksons", "Group", "")]

# (fields, look, prime) for each table; each also has notes, tags and url.
dSpecs = {
    "songs": (["title", "writer", "performer", "first_released", "stream_url"], ["title", "writer", "first_released"], ["title", "writer"]),
    "albums": (["title", "artist", "kind", "release_date", "country", "label", "catalogue", "track_count"], ["title", "artist", "release_date"],
               ["title", "artist", "kind", "release_date"]),
    "tracks": (["title", "release", "edition", "medium_part", "position", "length", "album_id", "stream_url"], ["title", "release", "position"],
               ["release", "edition", "medium_part", "position"]),
    "recordings": (["title", "artist", "version", "length", "first_released", "stream_url"], ["title", "artist", "version"],
                   ["title", "artist", "version", "length", "first_released"]),
    "people": (["name", "kind", "role", "born", "died", "nation"], ["name", "role"], ["name", "kind", "born"]),
    "events": (["title", "event_date", "category", "artist", "venue", "place"], ["title", "event_date", "place"], ["title", "event_date", "venue", "place"]),
    "videos": (["title", "publisher", "category", "stream_url"], ["title", "publisher"], ["title", "publisher", "stream_url"]),
    # WORKS, NOT MEDIA (4 December 2026): the kit's checkDb names a table's id by its singular, the name less its s,
    # so "media" with medium_id failed the push ("first column should be media_id"); works and work_id pass.
    "works": (["title", "kind", "maker", "year"], ["title", "kind", "year"], ["title", "kind", "year"]),
}
dIds = {"songs": "song_id", "albums": "album_id", "tracks": "track_id", "recordings": "recording_id", "people": "person_id", "events": "event_id", "videos": "video_id", "works": "work_id"}
dTypes = {"album_id": "INTEGER NOT NULL REFERENCES albums(album_id) ON DELETE CASCADE", "born": "TEXTDATE", "died": "TEXTDATE",
          "event_date": "TEXTDATE", "first_released": "TEXTDATE", "position": "INTEGER", "release_date": "TEXTDATE", "track_count": "INTEGER", "year": "TEXTDATE"}
dPicks = {"albums": ["artist", "country", "kind"], "events": ["artist", "category"], "works": ["kind"], "people": ["kind", "role"], "videos": ["publisher"]}
dKinds = {
    "contains_recording": "The track is this recording.",
    "directed": "The person directed the film, program or music video.",
    "presents": "The video or music video presents this song.",
    "credited_on": "The person is credited on the recording, as the link's notes say.",
    "member_of": "The person is or was a member of the group.",
    "produced": "The person produced the release.",
    "recorded": "The artist recorded the release.",
    "records_song": "The recording is of this song.",
    "performed_at": "The artist performed at the event.",
    "wrote": "The person wrote the song or book; for a song, the link's notes say composer, lyricist or writer.",
}
dDescriptions = {
    ("*", ""): "Michael Jackson's music career, from the Jackson 5 to his last releases: albums, singles and EPs, their tracks, the recordings and who made them, the songs and their writers, the people and groups, his tours and appearances, official videos, and films and books. From MusicBrainz, whose core data is in the public domain, and Wikipedia; each record's url is its source.",
    ("albums", ""): "Each official album, single or EP, by Michael Jackson, the Jackson 5 or the Jacksons. Alt+Right goes to its tracks, its producers and its artist.",
    ("tracks", ""): "One place on one release: its side or disc, its position and its length. Alt+Right goes to the recording.",
    ("recordings", ""): "Each distinct recording: a studio take, mix, remix or live performance. Alt+Right goes to the song, and to who produced, sang and played on it.",
    ("songs", ""): "Each song, with who wrote it and when it was first released. Play Media (Control+P) plays one that has a free official stream. Alt+Right goes to its recordings and writers.",
    ("people", ""): "Michael Jackson, the groups, and everyone credited: members, writers, producers, engineers and musicians. Alt+Right goes to what each is credited on.",
    ("events", ""): "Tours, tour dates, award shows, television specials and other events, earliest first by date, from MusicBrainz and Wikipedia.",
    ("videos", ""): "Official videos on Michael Jackson's YouTube channel. Play Media (Control+P) plays one; Alt+Right goes to its song.",
    ("works", ""): "His films, television appearances, music videos, video releases and books, from Wikipedia's videography. Alt+Right goes to the director or author, and from a music video to its song.",
    ("events", "artist"): "Whose event it was: Michael Jackson, the Jackson 5 or the Jacksons. F4 lists them.",
    ("videos", "title"): "The video's title on YouTube.",
    ("videos", "publisher"): "The channel that published it.",
    ("videos", "category"): "What kind of video it is.",
    ("videos", "stream_url"): "The video's address. Play Media (Control+P) plays it.",
    ("works", "title"): "The work's title.",
    ("works", "kind"): "Book, music video, screen appearance or video release. F4 lists them.",
    ("works", "maker"): "Its director, or for a book its author.",
    ("works", "year"): "When it came out: a day, a month or a year, as known.",
    ("albums", "title"): "The release's title.",
    ("albums", "artist"): "Who it is credited to: Michael Jackson, the Jackson 5, the Jacksons, or a shared credit. F4 lists them.",
    ("albums", "kind"): "Album, single or EP, and live, compilation, remix or soundtrack when it is one. F4 lists them.",
    ("albums", "release_date"): "When it was first released: a day, a month or a year, as known.",
    ("albums", "country"): "Where the official edition described here was released. F4 lists them.",
    ("albums", "label"): "That edition's record label.",
    ("albums", "catalogue"): "That edition's catalogue number.",
    ("albums", "track_count"): "How many tracks are listed. It keeps itself right as tracks are added or deleted.",
    ("tracks", "title"): "The title as this release lists it.",
    ("tracks", "release"): "The release's title.",
    ("tracks", "edition"): "Which edition: artist, country, date and catalogue number.",
    ("tracks", "medium_part"): "The disc or side.",
    ("tracks", "position"): "The track's number on its disc or side.",
    ("tracks", "length"): "Its length, in minutes and seconds.",
    ("tracks", "album_id"): "The release this track is on.",
    ("recordings", "title"): "The recording's title.",
    ("recordings", "artist"): "Who it is credited to.",
    ("recordings", "version"): "Which version, such as a live performance or a remix, when MusicBrainz says.",
    ("recordings", "length"): "Its length, in minutes and seconds.",
    ("recordings", "first_released"): "The earliest release date among the releases here that carry it.",
    ("songs", "title"): "The song's title.",
    ("songs", "writer"): "Who wrote it: composers, lyricists and writers.",
    ("songs", "performer"): "Who first released a recording of it.",
    ("songs", "first_released"): "The earliest release date of a recording of it.",
    ("songs", "stream_url"): "A free official stream of a recording of it when one is known, else a YouTube search for the song. Play Media (Control+P) plays it, or the search's top match.",
    ("tracks", "stream_url"): "A YouTube search for the song by the release's artist. Play Media (Control+P) plays the top match; Open url shows the results.",
    ("recordings", "stream_url"): "A YouTube search for the song by its artist. Play Media (Control+P) plays the top match; Open url shows the results.",
    ("people", "name"): "The person's or group's name.",
    ("people", "kind"): "Person or group. F4 lists them.",
    ("people", "role"): "The main way they appear here: artist, member, writer, producer, engineer or musician. F4 lists them.",
    ("people", "born"): "Born, or for a group, formed.",
    ("people", "died"): "Died, or for a group, disbanded.",
    ("people", "nation"): "The country MusicBrainz gives.",
    ("events", "title"): "The event's name.",
    ("events", "event_date"): "When it began.",
    ("events", "category"): "Concert, festival or other kind. F4 lists them.",
    ("events", "venue"): "Where it was held.",
    ("events", "place"): "The town or city, when known.",
}

# THE COMPANION FILES (name, text). A .sql file is kept only when it finds records in the new database.
dCompanions = {
    "MichaelJackson.inix": """; MichaelJackson.inix -- how this database opens, and how each table is heard.
;
; MICHAEL JACKSON'S MUSIC CAREER, from the Jackson 5 to his last releases, from MusicBrainz, the open music encyclopedia,
; whose core data is in the public domain. Each record's url is its MusicBrainz page (Control+Shift+U).
;
; FIND ONE. The window opens on albums, oldest first. Type the first letters of a title to land on it. Keywords and
; Filter Records (Control+F) work on any table; Full-text match searches songs, recordings, people and albums.
;
; HEAR AND FOLLOW. Shift+W says the whole record and ends with what it is related to. Alt+Right goes from an album to its
; tracks, producers and artist; from a track to its recording; from a recording to its song and its credits; from a
; person to what they made. Alt+Left comes back. The question mark says a record's notes.
;
; PLAY. Play Media (Control+P) plays a record in videos, his official videos, and a song that has one or a free official
; stream.
;
; MORE. events holds his tours, tour dates, award shows and television specials; works his films, television
; appearances, music videos, video releases and books, with who made them. They come from Wikipedia, gathered by
; ChatGPT; the rest from MusicBrainz.
;
; scripts\\makeMichaelJackson in DbDo's development folder builds this database and writes this file.

[Database]
; A REFERENCE DATABASE: rebuilt from MusicBrainz, so the copy DbDo opens follows each newer build.
FollowTemplate = yes

InitialTable = albums

[Table:albums]

SelectFields = title, artist, release_date
OrderFields = release_date, title

[Table:tracks]

SelectFields = title, release, position

[Table:recordings]

SelectFields = title, artist, version

[Table:songs]

SelectFields = title, writer, first_released

[Table:people]

SelectFields = name, role

[Table:events]

SelectFields = title, event_date, place
OrderFields = event_date, title

[Table:videos]

SelectFields = title, publisher

[Table:works]

SelectFields = title, kind, year
OrderFields = year, title
""",
    "report.inix": """; Report definitions for the MichaelJackson template. Run them with Run Report (Alt+Shift+R).

FileTask = report

; The studio albums, oldest first.
[studio_albums]
@table = albums
@filter = kind = 'Album'
@sort = release_date, title
header = \"\"\"
# Studio Albums
\"\"\"
detail = \"\"\"
## $title

- By: $artist
{{ $release_date ? "- Released: " + $release_date : "" }}
{{ $label ? "- Label: " + $label : "" }}
- [MusicBrainz]($url)
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "album" : "albums" }}.**
\"\"\"

; The songs you have marked, with who wrote them.
[marked_songs]
@table = songs
@filter = marked = 1
@sort = title
header = \"\"\"
# My Marked Songs
\"\"\"
detail = \"\"\"
## $title

{{ $writer ? "- Written by: " + $writer : "" }}
{{ $first_released ? "- First released: " + $first_released : "" }}
{{ $stream_url ? "- [Listen](" + $stream_url + ")" : "" }}
\"\"\"
footer = \"\"\"
**$count {{ $count == 1 ? "song" : "songs" }}.**
\"\"\"
""",
    "Studio-Albums.sql": """-- Studio-Albums.sql -- the studio albums of Michael Jackson, the Jackson 5 and the Jacksons, oldest first.

SELECT release_date, title, artist, label
FROM albums
WHERE kind = 'Album'
ORDER BY release_date, title;
""",
    "Jackson-5-Years.sql": """-- Jackson-5-Years.sql -- the releases of the Jackson 5 and the Jacksons, oldest first.

SELECT release_date, title, kind
FROM albums
WHERE artist LIKE '%Jackson 5%' OR artist LIKE '%Jacksons%'
ORDER BY release_date, title;
""",
    "Songs-He-Wrote.sql": """-- Songs-He-Wrote.sql -- the songs Michael Jackson wrote or co-wrote, by first release.

SELECT first_released, title, writer
FROM songs
WHERE writer LIKE '%Michael Jackson%'
ORDER BY first_released, title;
""",
    "Quincy-Jones-Productions.sql": """-- Quincy-Jones-Productions.sql -- the releases Quincy Jones produced.

SELECT a.release_date, a.title, a.artist
FROM albums a JOIN maps m ON m.tbl2 = 'albums' AND m.prime2 = a.prime AND m.kind = 'produced'
JOIN people p ON m.tbl1 = 'people' AND m.prime1 = p.prime
WHERE p.name = 'Quincy Jones'
ORDER BY a.release_date;
""",
    "Most-Recorded-Songs.sql": """-- Most-Recorded-Songs.sql -- the songs with the most recordings here: versions, mixes and live takes.

SELECT s.title, count(*) AS recordings
FROM songs s JOIN maps m ON m.tbl2 = 'songs' AND m.prime2 = s.prime AND m.kind = 'records_song'
GROUP BY s.song_id
ORDER BY recordings DESC, s.title
LIMIT 50;
""",
    "Tour-Dates.sql": """-- Tour-Dates.sql -- every tour date, in order, with where it was.

SELECT event_date, title, place, artist
FROM events
WHERE category IN ('Tour date', 'Concert')
ORDER BY event_date, title;
""",
    "Music-Videos.sql": """-- Music-Videos.sql -- his music videos and who directed them, oldest first.

SELECT year, title, maker
FROM works
WHERE kind = 'Music video'
ORDER BY year, title;
""",
    "Official-Videos.sql": """-- Official-Videos.sql -- the official videos that Play Media (Control+P) plays.

SELECT title, publisher, stream_url
FROM videos
WHERE coalesce(stream_url, '') <> ''
ORDER BY title;
""",
    "Playable-Songs.sql": """-- Playable-Songs.sql -- songs that Play Media (Control+P) plays from a free official stream. Every other song
-- plays the top match of a YouTube search for it, whose address begins https://www.youtube.com/results.

SELECT title, performer, stream_url
FROM songs
WHERE coalesce(stream_url, '') <> '' AND stream_url NOT LIKE '%youtube.com/results?%'
ORDER BY title;
""",
    "Longest-Tracks.sql": """-- Longest-Tracks.sql -- the longest recordings, longest first.

SELECT title, artist, version, length
FROM recordings
WHERE length IS NOT NULL
ORDER BY CAST(substr(length, 1, instr(length, ':') - 1) AS INTEGER) * 60 + CAST(substr(length, instr(length, ':') + 1) AS INTEGER) DESC
LIMIT 50;
""",
}


def plural(iCount, sOne, sMany=""):
    return kbCore.plural(iCount, sOne, sMany)


def mbCachePath(sPath, dParams):
    sKey = sPath + "?" + urllib.parse.urlencode(sorted(dParams.items()))
    sSafe = re.sub(r"[^A-Za-z0-9]+", "_", sKey)[:120]
    return os.path.join(sMbDir, sSafe + "_" + hashlib.sha1(sKey.encode("utf-8")).hexdigest()[:10] + ".json")


def mbGet(sPath, dParams, oKb):
    """A MusicBrainz web service answer, from the cache unless this run fetches; None when there is none."""
    dParams = dict(dParams, fmt="json")
    sCache = mbCachePath(sPath, dParams)
    if not dState["bFetch"] and os.path.isfile(sCache):
        dState["iCached"] += 1
        return json.loads(io.open(sCache, encoding="utf-8").read())
    # GAPS ARE FILLED (4 December 2026). The first real run met MusicBrainz's 503s, and "The Jackson 5" artist search
    # failed all three tries; every later run read the cache and never asked again, so the group stayed out. An answer
    # missing from the cache is now fetched on any run but an --offline one.
    if not dState["bFetch"] and dState["bOffline"]: return None
    if not dState["bFetch"]: dState["iGaps"] += 1
    sUrl = sMbApi + sPath + "?" + urllib.parse.urlencode(dParams, safe="|:")
    binBody, sReason = web.getUrl(sUrl, oKb)
    if binBody is None:
        dState["iFailed"] += 1
        dState["lsFailed"].append("%s: %s" % (sUrl, sReason))
        oKb.log("FAILED %s: %s" % (sUrl, sReason))
        if os.path.isfile(sCache): return json.loads(io.open(sCache, encoding="utf-8").read())
        return None
    dState["iFetched"] += 1
    os.makedirs(sMbDir, exist_ok=True)
    io.open(sCache + ".part", "wb").write(binBody)
    os.replace(sCache + ".part", sCache)
    oKb.log("FETCHED %s: %d bytes" % (sUrl, len(binBody)))
    oKb.heartbeat("MusicBrainz: %d answers fetched, %d failed so far." % (dState["iFetched"], dState["iFailed"]))
    return json.loads(binBody.decode("utf-8"))


def fetchDue(lsArgs):
    if "--offline" in lsArgs: return False
    if "--refresh" in lsArgs or not os.path.isdir(sMbDir): return True
    dStamp = readStamp()
    try: dtLast = datetime.datetime.strptime(dStamp.get("fetched", ""), "%Y-%m-%d %H:%M:%S")
    except ValueError: return True
    iDone, iFailed = int(dStamp.get("fetched_answers", "0") or 0), int(dStamp.get("failed", "0") or 0)
    iDays = iRetryDays if iFailed * 100 > max(iDone + iFailed, 1) * iFailPercent else iRefreshDays
    return datetime.datetime.now() - dtLast > datetime.timedelta(days=iDays)


def readStamp():
    dStamp = {}
    if os.path.isfile(sStamp):
        for sLine in io.open(sStamp, encoding="utf-8-sig").read().splitlines():
            if "=" in sLine and not sLine.startswith(";"): dStamp[sLine.split("=", 1)[0].strip()] = sLine.split("=", 1)[1].strip()
    return dStamp


def gapsDue(lsArgs):
    """True when the last run left requests unanswered, so a --due build fills them in from MusicBrainz."""
    if "--offline" in lsArgs: return False
    try: return int(readStamp().get("failed", "0") or 0) > 0
    except ValueError: return False


def writeStamp(bGapsOnly=False):
    """The fetch record. A run that only filled gaps keeps the date of the last full fetch, so the 30 days still count
    from it, and records how many requests are still unanswered."""
    dOld = readStamp()
    sFetched = dOld.get("fetched") if bGapsOnly and dOld.get("fetched") else datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    iAnswers = (int(dOld.get("fetched_answers", "0") or 0) if bGapsOnly else 0) + dState["iFetched"]
    lsLines = ["; When makeMichaelJackson last asked MusicBrainz, and how it went. Kept on this disk only.", "[Fetch]",
               "fetched=" + sFetched, "fetched_answers=%d" % iAnswers, "failed=%d" % dState["iFailed"]]
    os.makedirs(sDataDir, exist_ok=True)
    io.open(sStamp, "wb").write(b"\xef\xbb\xbf" + ("\r\n".join(lsLines) + "\r\n").encode("utf-8"))
    return True


def lengthText(iMilliseconds):
    if not iMilliseconds: return None
    iSeconds = int(round(iMilliseconds / 1000.0))
    return "%d:%02d" % (iSeconds // 60, iSeconds % 60)


def dateText(sDate):
    return sDate if re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", sDate or "") else None


def creditText(lCredit):
    """An artist credit as it reads: names joined by their join phrases."""
    return "".join((d.get("name") or d.get("artist", {}).get("name", "")) + (d.get("joinphrase") or "") for d in lCredit or []).strip()


def earliest(*lsDates):
    lsGood = sorted(s for s in lsDates if dateText(s))
    return lsGood[0] if lsGood else None


def findArtists(oKb):
    """The chosen artists: [{id, name, type, ...}], with the log saying why each was chosen."""
    lFound = []
    for sName, sType, sHint in lArtists:
        dAnswer = mbGet("artist", {"query": 'artist:"%s" AND type:%s' % (sName, sType.lower()), "limit": "10"}, oKb) or {}
        lHits = [d for d in dAnswer.get("artists", []) if d.get("type") == sType and (d.get("name", "").lower() == sName.lower() or
                 any(a.get("name", "").lower() == sName.lower() for a in d.get("aliases", []) or []))]
        if sHint: lHits.sort(key=lambda d: (sHint not in (d.get("life-span", {}).get("begin", "") + " " + d.get("disambiguation", "")), -int(d.get("score", 0))))
        else: lHits.sort(key=lambda d: -int(d.get("score", 0)))
        if not lHits:
            oKb.log("ARTIST %s: no %s matched in %s" % (sName, sType, [(d.get("name"), d.get("type"), d.get("score")) for d in dAnswer.get("artists", [])[:5]]))
            continue
        dPick = lHits[0]
        if dPick["id"] in {d["id"] for d in lFound}:
            oKb.log("ARTIST %s: the same as %s, already chosen" % (sName, dPick.get("name")))
            continue
        dFull = mbGet("artist/" + dPick["id"], {"inc": "artist-rels+url-rels+aliases"}, oKb) or dPick
        lFound.append(dFull)
        oKb.log("ARTIST %s: chose %s (%s, %s, %s, score %s) from %s" % (sName, dFull.get("name"), dFull.get("id"), dFull.get("type"),
                dFull.get("life-span", {}).get("begin", ""), dPick.get("score"), plural(len(lHits), "match", "matches")))
    return lFound


def releaseGroups(dArtist, oKb):
    lGroups, iOffset, iTotal = [], 0, 1
    while iOffset < iTotal:
        dPage = mbGet("release-group", {"artist": dArtist["id"], "limit": str(iPageSize), "offset": str(iOffset)}, oKb)
        if not dPage: break
        iTotal = dPage.get("release-group-count", 0)
        lPage = dPage.get("release-groups", [])
        if not lPage: break
        lGroups += lPage
        iOffset += len(lPage)
    oKb.log("RELEASE GROUPS %s: %d of %d" % (dArtist.get("name"), len(lGroups), iTotal))
    return lGroups


def chooseRelease(dGroup, oKb):
    """The release that stands for a release group: official, earliest, preferring the US, then Britain, then worldwide."""
    lReleases = []
    iFailedBefore = dState["iFailed"]
    for iPage in range(iReleasePages):
        dPage = mbGet("release", {"release-group": dGroup["id"], "status": "official", "inc": "media", "limit": str(iPageSize), "offset": str(iPage * iPageSize)}, oKb)
        if not dPage: break
        lReleases += dPage.get("releases", [])
        if len(lReleases) >= dPage.get("release-count", 0): break
    lDated = [d for d in lReleases if dateText(d.get("date"))]
    # NOT ASKED IS NOT NONE (4 December 2026): a browse that failed was logged as "no official release"; it says so now.
    if not lReleases: return "failed" if dState["iFailed"] > iFailedBefore else None
    dRank = {"US": 0, "GB": 1, "XW": 2}
    lPick = sorted(lDated or lReleases, key=lambda d: (d.get("date") or "9999", dRank.get(d.get("country"), 3), -sum(int(m.get("track-count") or 0) for m in d.get("media", []))))
    return lPick[0]


def gather(lArtists, oKb):
    """Everything the database holds, as plain rows keyed by MusicBrainz id, with the links between them."""
    dRows = {s: {} for s in dSpecs}
    lLinks = []
    dTrackRelease = {}

    def person(dArtist, sRole):
        sId = dArtist.get("id")
        if not sId: return ""
        dRow = dRows["people"].setdefault(sId, {"name": dArtist.get("name"), "kind": dArtist.get("type") or "Person", "role": sRole,
                                                "url": sMbSite + "artist/" + sId, "tags": sRole})
        if dArtist.get("disambiguation") and not dRow.get("notes"): dRow["notes"] = "## About\n\n- " + dArtist["disambiguation"]
        dSpan = dArtist.get("life-span") or {}
        if dateText(dSpan.get("begin")) and not dRow.get("born"): dRow["born"] = dSpan.get("begin")
        if dateText(dSpan.get("end")) and not dRow.get("died"): dRow["died"] = dSpan.get("end")
        if (dArtist.get("country") or "") and not dRow.get("nation"): dRow["nation"] = dArtist.get("country")
        return sId

    for dArtist in lArtists:
        person(dArtist, "Artist")
        dRows["people"][dArtist["id"]]["role"] = "Artist"
        for dRel in dArtist.get("relations", []):
            if dRel.get("type") == "member of band" and dRel.get("artist"):
                sAttributes = ", ".join(dRel.get("attributes") or [])
                if dRel.get("direction") == "backward":
                    lLinks.append(("people", person(dRel["artist"], "Member"), "member_of", "people", dArtist["id"], sAttributes))
                else:
                    lLinks.append(("people", dArtist["id"], "member_of", "people", person(dRel["artist"], "Artist"), sAttributes))

    sHim = next((d["id"] for d in lArtists if d.get("type") == "Person"), "")
    sDied = next((d.get("life-span", {}).get("end", "") for d in lArtists if d.get("type") == "Person"), "") or "9999"
    lAllGroups = []
    for dArtist in lArtists:
        for dGroup in releaseGroups(dArtist, oKb): lAllGroups.append((dArtist, dGroup))
    oKb.say("MichaelJackson: %s to read." % plural(len(lAllGroups), "release group"))
    for iIndex, (dArtist, dGroup) in enumerate(lAllGroups, 1):
        oKb.heartbeat("MichaelJackson: release group %d of %d, %s." % (iIndex, len(lAllGroups), dGroup.get("title")), iIndex == len(lAllGroups))
        if dGroup["id"] in dRows["albums"]: continue
        dChosen = chooseRelease(dGroup, oKb)
        if dChosen == "failed":
            oKb.log("SKIP %s (%s): MusicBrainz did not answer for its releases; the next run asks again" % (dGroup.get("title"), dGroup["id"]))
            continue
        if not dChosen:
            oKb.log("SKIP %s (%s): no official release" % (dGroup.get("title"), dGroup["id"]))
            continue
        dRelease = mbGet("release/" + dChosen["id"], {"inc": "recordings+artist-credits+labels+artist-rels+recording-level-rels+work-rels+work-level-rels+url-rels"}, oKb)
        if not dRelease:
            oKb.log("SKIP %s (%s): its release %s could not be read" % (dGroup.get("title"), dGroup["id"], dChosen["id"]))
            continue
        lsKind = [dGroup.get("primary-type") or "Other"] + list(dGroup.get("secondary-types") or [])
        lLabels = dRelease.get("label-info") or []
        sArtistCredit = creditText(dRelease.get("artist-credit")) or dArtist.get("name")
        dRows["albums"][dGroup["id"]] = {
            "title": dGroup.get("title"), "artist": sArtistCredit, "kind": ", ".join(lsKind),
            "release_date": dateText(dGroup.get("first-release-date")) or dateText(dRelease.get("date")),
            "country": dRelease.get("country"), "label": (lLabels[0].get("label") or {}).get("name") if lLabels else None,
            "catalogue": "; ".join(sorted({d.get("catalog-number") for d in lLabels if d.get("catalog-number")})) or None,
            "url": sMbSite + "release-group/" + dGroup["id"], "tags": "\n".join(lsKind),
            "notes": "## Release\n\n- Kind: %s\n- Edition described: %s, %s\n- Formats: %s\n- [The edition on MusicBrainz](%srelease/%s)" % (
                ", ".join(lsKind), dRelease.get("country") or "country unknown", dRelease.get("date") or "date unknown",
                ", ".join(m.get("format") or "unknown" for m in dRelease.get("media", [])) or "unknown", sMbSite, dRelease["id"])}
        for dCredit in dRelease.get("artist-credit") or []:
            if dCredit.get("artist"): lLinks.append(("people", person(dCredit["artist"], "Artist"), "recorded", "albums", dGroup["id"], ""))
        for dRel in dRelease.get("relations", []):
            if dRel.get("artist") and dRel.get("type") in ("producer", "executive producer", "co-producer"):
                lLinks.append(("people", person(dRel["artist"], "Producer"), "produced", "albums", dGroup["id"], dRel["type"]))
        # HIS PART ONLY (ChatGPT's scope, 3 December 2026): a Jacksons release after he left in 1984 keeps the tracks he
        # is credited on, and none of the others; one with none of his is left out.
        # NOT TOO STRICT (4 December 2026, from the first real run). That rule dropped the Jackson 5's later releases
        # whole -- Live at the Forum kept 0 of 38 tracks, and the Ed Sullivan Show recordings went too -- because
        # MusicBrainz credits the group, not him. Every Jackson 5 recording has him, so the Jackson 5's releases are kept
        # whole; for the Jacksons, a track also stays when its recording first came out by 1984, when he was a member, and
        # dKeepTracks names the few later ones he is on without a credit.
        # THE JACKSON 5 BY ITS CREDIT (4 December 2026, from the first real run). MusicBrainz keeps the Jackson 5 and the
        # Jacksons as one artist, The Jacksons, so the search for the Jackson 5 found nothing and the rule above never
        # applied: Soul Legends (1995) kept 0 of 24 tracks. A release credited to the Jackson 5 (or Jackson Five) is now
        # kept whole.
        bJackson5 = bool(re.search(r"(?i)jackson\s*(5|five)", sArtistCredit or "")) or "jackson 5" in (dArtist.get("name") or "").lower()
        bOnlyHis = dArtist.get("type") == "Group" and (dGroup.get("first-release-date") or "") > "1984-12-31" and bool(sHim) and not bJackson5
        lsKeepTitles = [kbKey(t) for t in dKeepTracks.get(dGroup.get("title") or "", [])]
        iLeftOut = 0
        sEdition = " / ".join(s for s in (sArtistCredit, dRelease.get("country"), dRelease.get("date"), dRows["albums"][dGroup["id"]]["catalogue"]) if s)
        for dMedium in dRelease.get("media", []):
            sPart = "%s %s" % (dMedium.get("format") or "Disc", dMedium.get("position") or 1)
            for dTrack in dMedium.get("tracks", []):
                dRecording = dTrack.get("recording") or {}
                if bOnlyHis and not involvesHim(dRecording, sHim) and not (dateText(dRecording.get("first-release-date")) or "9999") <= "1984-12-31" \
                        and kbKey(dTrack.get("title")) not in lsKeepTitles:
                    iLeftOut += 1
                    continue
                sTrack = dTrack.get("id") or "%s-%s-%s" % (dRelease["id"], dMedium.get("position"), dTrack.get("position"))
                dRows["tracks"][sTrack] = {"title": dTrack.get("title"), "release": dGroup.get("title"), "edition": sEdition, "medium_part": sPart,
                                           "position": dTrack.get("position"), "length": lengthText(dTrack.get("length") or dRecording.get("length")),
                                           "url": sMbSite + "release/" + dRelease["id"]}
                dTrackRelease[sTrack] = dGroup["id"]
                if not dRecording.get("id"): continue
                sRec = dRecording["id"]
                sReleased = dateText(dRelease.get("date"))
                dRec = dRows["recordings"].get(sRec)
                if dRec is None:
                    dRec = dRows["recordings"][sRec] = {"title": dRecording.get("title"), "artist": creditText(dRecording.get("artist-credit")) or sArtistCredit,
                                                        "version": dRecording.get("disambiguation") or None, "length": lengthText(dRecording.get("length")),
                                                        "first_released": sReleased, "url": sMbSite + "recording/" + sRec, "lsCredits": []}
                    for dRel in dRecording.get("relations", []):
                        sType = dRel.get("type", "")
                        if dRel.get("artist"):
                            sRole = sType + (" (" + ", ".join(dRel.get("attributes") or []) + ")" if dRel.get("attributes") else "")
                            dRec["lsCredits"].append("%s: %s" % (sRole, dRel["artist"].get("name")))
                            sPersonRole = {"producer": "Producer", "engineer": "Engineer", "mix": "Engineer", "recording": "Engineer",
                                           "vocal": "Singer", "instrument": "Musician", "arranger": "Arranger"}.get(sType, "Musician")
                            lLinks.append(("people", person(dRel["artist"], sPersonRole), "credited_on", "recordings", sRec, sRole))
                        elif dRel.get("work"):
                            dWork = dRel["work"]
                            dSong = dRows["songs"].setdefault(dWork["id"], {"title": dWork.get("title"), "url": sMbSite + "work/" + dWork["id"], "lsWriters": []})
                            for dWorkRel in dWork.get("relations", []):
                                if dWorkRel.get("artist") and dWorkRel.get("type") in ("composer", "lyricist", "writer"):
                                    sWriter = dWorkRel["artist"].get("name")
                                    if sWriter not in dSong["lsWriters"]: dSong["lsWriters"].append(sWriter)
                                    lLinks.append(("people", person(dWorkRel["artist"], "Writer"), "wrote", "songs", dWork["id"], dWorkRel["type"]))
                            dSong.setdefault("lsRecordings", []).append(sRec)
                            lLinks.append(("recordings", sRec, "records_song", "songs", dWork["id"], ""))
                        elif dRel.get("url") and "youtube.com" in dRel["url"].get("resource", "") and "stream" in sType:
                            dRec.setdefault("stream", dRel["url"]["resource"])
                elif sReleased and (not dRec.get("first_released") or sReleased < dRec["first_released"]):
                    dRec["first_released"] = sReleased
                lLinks.append(("tracks", sTrack, "contains_recording", "recordings", sRec, ""))
        if bOnlyHis:
            iKept = sum(1 for s in dTrackRelease.values() if s == dGroup["id"])
            oKb.log("SCOPE %s (%s): %d of his tracks kept, %d left out" % (dGroup.get("title"), dGroup.get("first-release-date"), iKept, iLeftOut))
            if not iKept: del dRows["albums"][dGroup["id"]]

    # A song for each recording with no work, by its title, so every recording leads to a song.
    dByTitle = {kbKey(d["title"]): k for k, d in dRows["songs"].items()}
    setWithSong = {l[1] for l in lLinks if l[2] == "records_song"}
    for sRec, dRec in dRows["recordings"].items():
        if sRec in setWithSong: continue
        sTitle = re.sub(r"\s*[\(\[].*?[\)\]]\s*$", "", dRec["title"] or "").strip() or dRec["title"]
        sSong = dByTitle.get(kbKey(sTitle))
        if not sSong:
            sSong = "title:" + kbKey(sTitle)
            dRows["songs"][sSong] = {"title": sTitle, "lsWriters": [], "url": dRec["url"]}
            dByTitle[kbKey(sTitle)] = sSong
        dRows["songs"][sSong].setdefault("lsRecordings", []).append(sRec)
        lLinks.append(("recordings", sRec, "records_song", "songs", sSong, "matched by title"))
    for sSong, dSong in dRows["songs"].items():
        lRecs = [dRows["recordings"][s] for s in dSong.get("lsRecordings", []) if s in dRows["recordings"]]
        lRecs.sort(key=lambda d: d.get("first_released") or "9999")
        dSong["writer"] = "; ".join(dSong.get("lsWriters", [])) or None
        dSong["first_released"] = lRecs[0]["first_released"] if lRecs else None
        dSong["performer"] = lRecs[0]["artist"] if lRecs else None
        dSong["stream_url"] = next((d["stream"] for d in lRecs if d.get("stream")), None)
        dSong["notes"] = "## Song\n\n- Written by: %s\n- Recordings here: %d" % (dSong["writer"] or "not given by MusicBrainz", len(lRecs))
    for dRec in dRows["recordings"].values():
        dRec["notes"] = "## Credits\n\n" + ("\n".join("- " + s for s in sorted(set(dRec["lsCredits"]))) if dRec["lsCredits"] else "- None given by MusicBrainz")
        if dRec.get("stream"): dRec["notes"] += "\n\n[Listen](%s)" % dRec["stream"]

    for dArtist in lArtists:
        iOffset, iTotal = 0, 1
        while iOffset < iTotal:
            dPage = mbGet("event", {"artist": dArtist["id"], "limit": str(iPageSize), "offset": str(iOffset), "inc": "place-rels+area-rels"}, oKb)
            # A BROWSE THAT REFUSES THE PLACES is asked again without them, so the events still come (test and learn: the
            # log says which answered).
            if not dPage:
                dPage = mbGet("event", {"artist": dArtist["id"], "limit": str(iPageSize), "offset": str(iOffset)}, oKb)
                oKb.log("EVENTS %s at %d: asked without places, %s" % (dArtist.get("name"), iOffset, "answered" if dPage else "no answer"))
            if not dPage: break
            iTotal = dPage.get("event-count", 0)
            lPage = dPage.get("events", [])
            if not lPage: break
            iOffset += len(lPage)
            for dEvent in lPage:
                sVenue = sPlace = None
                for dRel in dEvent.get("relations", []):
                    if dRel.get("place"): sVenue = sVenue or dRel["place"].get("name"); sPlace = sPlace or (dRel["place"].get("area") or {}).get("name")
                    if dRel.get("area"): sPlace = sPlace or dRel["area"].get("name")
                sWhen = dateText((dEvent.get("life-span") or {}).get("begin")) or ""
                if dArtist.get("type") == "Group" and sWhen > sDied: continue
                dRows["events"][dEvent["id"]] = {"title": dEvent.get("name"), "event_date": sWhen or None, "artist": dArtist.get("name"),
                                                 "category": dEvent.get("type") or "Event", "venue": sVenue, "place": sPlace,
                                                 "url": sMbSite + "event/" + dEvent["id"], "tags": dEvent.get("type") or "Event"}
                lLinks.append(("people", dArtist["id"], "performed_at", "events", dEvent["id"], ""))
        oKb.log("EVENTS %s: %d" % (dArtist.get("name"), iTotal))
    addSupplement(dRows, lLinks, person, sDied, oKb)
    return dRows, lLinks, dTrackRelease


def songTitleKey(sTitle):
    """A video or music video's title as a song's: without "Michael Jackson - " and without what is in brackets."""
    sTitle = re.sub(r"^\s*(?:Michael Jackson|The Jackson 5|The Jacksons)\s*[-–:]\s*", "", sTitle or "")
    return kbKey(re.sub(r"\s*[\(\[].*?[\)\]]", "", sTitle))


def addSupplement(dRows, lLinks, fnPerson, sDied, oKb):
    """The supplement's events, videos and works, joined to MusicBrainz's records by name and title."""
    sPath = os.path.join(sDataDir, "Supplement.json")
    if not os.path.isfile(sPath):
        oKb.log("SUPPLEMENT none at %s" % sPath)
        return 0
    dSupplement = json.loads(io.open(sPath, encoding="utf-8-sig").read())
    dPeopleByName = {kbKey(d.get("name")): k for k, d in dRows["people"].items()}
    dSongsByTitle = {}
    for sKey, dSong in dRows["songs"].items(): dSongsByTitle.setdefault(kbKey(dSong.get("title")), sKey)

    def personNamed(sName, sRole):
        sKey = dPeopleByName.get(kbKey(sName))
        if sKey: return sKey
        sKey = "wikipedia:" + kbKey(sName)
        dPeopleByName[kbKey(sName)] = fnPerson({"id": sKey, "name": sName, "type": "Person"}, sRole)
        dRows["people"][sKey]["url"] = None
        return sKey

    setMbDates = {d.get("event_date") for d in dRows["events"].values()}
    iEvents = iSkipped = 0
    for sKey, dEvent in dSupplement.get("events", {}).items():
        sWhen, sArtist = dEvent.get("event_date") or "", dEvent.get("source") or "Michael Jackson"
        if sArtist != "Michael Jackson" and sWhen > sDied or sWhen in setMbDates and dEvent.get("category") == "Tour date":
            iSkipped += 1
            continue
        sPlace = dEvent.get("place")
        dRows["events"]["wikipedia:" + sKey] = {"title": dEvent.get("title"), "event_date": dateText(sWhen), "category": dEvent.get("category"),
                                                "artist": sArtist, "place": sPlace, "notes": dEvent.get("notes"), "tags": dEvent.get("tags"), "url": dEvent.get("url")}
        lLinks.append(("people", personNamed(sArtist, "Artist"), "performed_at", "events", "wikipedia:" + sKey, ""))
        iEvents += 1
    iPlayable = 0
    for sKey, dVideo in dSupplement.get("videos", {}).items():
        dRows["videos"][sKey] = {s: dVideo.get(s) for s in ("title", "publisher", "category", "stream_url", "notes", "tags", "url")}
        sSong = dSongsByTitle.get(songTitleKey(dVideo.get("title")))
        if sSong:
            lLinks.append(("videos", sKey, "presents", "songs", sSong, ""))
            if not dRows["songs"][sSong].get("stream_url"):
                dRows["songs"][sSong]["stream_url"] = dVideo.get("stream_url")
                iPlayable += 1
    iMedia = 0
    for sKey, dWork in dSupplement.get("media", {}).items():
        dRows["works"][sKey] = {"title": dWork.get("title"), "kind": dWork.get("category"), "maker": dWork.get("author"), "year": dateText(dWork.get("published")),
                                "notes": dWork.get("notes"), "tags": dWork.get("tags"), "url": dWork.get("url")}
        if dWork.get("author"):
            bBook = dWork.get("category") == "Book"
            lLinks.append(("people", personNamed(dWork["author"], "Author" if bBook else "Director"), "wrote" if bBook else "directed", "works", sKey, ""))
        if dWork.get("category") == "Music video":
            sSong = dSongsByTitle.get(songTitleKey(dWork.get("title")))
            if sSong: lLinks.append(("works", sKey, "presents", "songs", sSong, ""))
        iMedia += 1
    oKb.log("SUPPLEMENT %d events (%d left out as after his death or already in MusicBrainz), %d videos (%d songs made playable), %d works" % (
        iEvents, iSkipped, len(dSupplement.get("videos", {})), iPlayable, iMedia))
    return iEvents + iMedia


def involvesHim(dRecording, sHim):
    """True when Michael Jackson is in a recording's artist credit or its relationships."""
    if any((d.get("artist") or {}).get("id") == sHim for d in dRecording.get("artist-credit") or []): return True
    return any((d.get("artist") or {}).get("id") == sHim for d in dRecording.get("relations") or [])


def kbKey(sText):
    return web.textKey(sText)


def insertRow(oDb, sTable, dValues):
    lsNames = [s for s in dValues if dValues[s] not in (None, "")]
    return oDb.execute('INSERT INTO "%s" (%s) VALUES (%s) RETURNING "%s", prime' % (
        sTable, ", ".join('"%s"' % s for s in lsNames), ", ".join("?" for s in lsNames), dIds[sTable]), [dValues[s] for s in lsNames]).fetchone()


def build(oKb, dRows, lLinks, dTrackRelease):
    # A YOUTUBE SEARCH WHERE NO OFFICIAL STREAM IS KNOWN (5 December 2026, Jamal: "use the YouTube url syntax that
    # searches for a track based on parameters in the url ... so Control+P plays a YouTube music video of the current
    # record track"). A song without a free official stream, and every track and recording, gets the address of a
    # YouTube search for its artist and title (makeBeatles' youtubeSearchUrl): a song's first performer, a recording's artist,
    # a track's release's artist, else Michael Jackson. Play Media plays the top match through the kit's player; Open url
    # shows the results. An official address is never replaced, so Playable-Songs still lists only those.
    dSearches = {}
    for sTable in ("songs", "tracks", "recordings"):
        for sKey, dRow in dRows.get(sTable, {}).items():
            if dRow.get("stream_url") or not dRow.get("title"): continue
            sArtist = dRow.get("performer") or dRow.get("artist") or ""
            if sTable == "tracks" and not sArtist:
                sArtist = (dRows.get("albums", {}).get(dTrackRelease.get(sKey), {}) or {}).get("artist") or ""
            dRow["stream_url"] = web.youtubeSearchUrl(sArtist or "Michael Jackson", dRow["title"])
            dSearches[sTable] = dSearches.get(sTable, 0) + 1
    oKb.log("SEARCHES YouTube search addresses given: %s" % (", ".join("%s %d" % t for t in dSearches.items()) or "none"))
    dRefs = {}
    oDb = oKb.newDatabase()
    oDb.execute("PRAGMA foreign_keys = ON")
    dAllTypes = {s: "TEXTLINE" for t in dSpecs.values() for s in t[0]}
    dAllTypes.update(dTypes)
    for sTable, (lsFields, lsLook, lsPrime) in dSpecs.items(): oKb.table(oDb, sTable, dIds[sTable], lsFields, lsLook, lsPrime, dAllTypes)
    for sStatement in ('CREATE INDEX "idx_tracks_album_id" ON tracks (album_id, medium_part, position)',
                       'CREATE INDEX "idx_albums_release_date" ON albums (release_date)',
                       'CREATE INDEX "idx_events_event_date" ON events (event_date)',
                       "CREATE TRIGGER trg_tracks_count_insert AFTER INSERT ON tracks BEGIN UPDATE albums SET track_count = coalesce(track_count, 0) + 1 WHERE album_id = NEW.album_id; END",
                       "CREATE TRIGGER trg_tracks_count_delete AFTER DELETE ON tracks BEGIN UPDATE albums SET track_count = track_count - 1 WHERE album_id = OLD.album_id; END",
                       "CREATE TRIGGER trg_tracks_count_update AFTER UPDATE OF album_id ON tracks WHEN OLD.album_id IS NOT NEW.album_id BEGIN UPDATE albums SET track_count = track_count - 1 WHERE album_id = OLD.album_id; UPDATE albums SET track_count = coalesce(track_count, 0) + 1 WHERE album_id = NEW.album_id; END"):
        oDb.execute(sStatement)
    dPrimes = {}
    for sTable in ("people", "albums", "songs", "recordings", "events", "tracks", "videos", "works"):
        iMerged = 0
        for sKey, dRow in dRows[sTable].items():
            dValues = {s: dRow.get(s) for s in dSpecs[sTable][0] + ["notes", "tags", "url"] if s != "album_id"}
            dValues["track_count"] = 0 if sTable == "albums" else dValues.get("track_count")
            if sTable == "tracks":
                if (("albums", dTrackRelease[sKey])) not in dRefs: continue
                dValues["album_id"] = dRefs["albums", dTrackRelease[sKey]][0]
            # ONE RECORD FOR ONE IDENTITY. Two MusicBrainz entries that read the same in every prime field are one record
            # here, the first, and the second's links go to it, as a person would expect.
            sPrime = "\x1f".join(str(dValues.get(s) or "") for s in dSpecs[sTable][2])
            if (sTable, sPrime) in dPrimes:
                dRefs[sTable, sKey] = dPrimes[sTable, sPrime]
                iMerged += 1
                continue
            dRefs[sTable, sKey] = dPrimes[sTable, sPrime] = insertRow(oDb, sTable, dValues)
        oKb.log("ROWS %s: %d, %d merged as the same" % (sTable, len(dRows[sTable]), iMerged))
    iSkipped = 0
    for t1, k1, sKind, t2, k2, sDetail in lLinks:
        if (t1, k1) not in dRefs or (t2, k2) not in dRefs:
            iSkipped += 1
            continue
        oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES (?, ?, ?, ?, ?, ?)",
                    (t1, dRefs[t1, k1][1], sKind, t2, dRefs[t2, k2][1], sDetail or None))
    oKb.log("MAPS %d written, %d skipped for a missing end" % (oDb.execute("SELECT count(*) FROM maps").fetchone()[0], iSkipped))
    oKb.describe(oDb, dDescriptions)
    for sTable, lsFields in sorted(dPicks.items()):
        for sField in lsFields:
            lsValues = [r[0] for r in oDb.execute('SELECT DISTINCT "%s" FROM "%s" WHERE coalesce("%s", \'\') <> \'\'' % (sField, sTable, sField))]
            for iOrdinal, sValue in enumerate(sorted(lsValues, key=str.lower), 1):
                oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal) VALUES ('makeMichaelJackson', ?, ?, ?, ?)", (sTable, sField, sValue, iOrdinal))
    for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeMichaelJackson', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
    oKb.facts(oDb, {
        "license": "CC0 1.0 for the MusicBrainz data; facts from Wikipedia under CC BY-SA 4.0",
        "licenseUrl": "https://creativecommons.org/publicdomain/zero/1.0/",
        "notice": "Releases, tracks, recordings, songs and credits from MusicBrainz (musicbrainz.org), the open music encyclopedia of the MetaBrainz Foundation, whose core data is in the public domain under CC0. Events, videos and screen works from Wikipedia (CC BY-SA 4.0) and YouTube. Each record's url is its source.",
        "source": "MusicBrainz, Wikipedia and YouTube",
        "sourceUrl": "https://musicbrainz.org",
    })
    oKb.index(oDb, "songs", "song_id", ["title", "writer", "performer", "notes", "tags"], "bm25(12.0, 5.0, 3.0, 1.0, 2.0)", ["thriller", "\"rod temperton\""], ["title"])
    oKb.index(oDb, "recordings", "recording_id", ["title", "artist", "version", "notes"], "bm25(12.0, 4.0, 3.0, 1.0)", ["remix", "\"quincy jones\""], ["title", "artist"])
    oKb.index(oDb, "people", "person_id", ["name", "role", "notes"], "bm25(12.0, 4.0, 1.0)", ["jackson", "producer"], ["name"])
    oKb.index(oDb, "works", "work_id", ["title", "kind", "maker", "notes"], "bm25(12.0, 3.0, 5.0, 1.0)", ["moonwalker", "landis"], ["title"])
    oKb.index(oDb, "albums", "album_id", ["title", "artist", "kind", "label", "notes"], "bm25(12.0, 5.0, 3.0, 2.0, 1.0)", ["bad", "motown"], ["title", "artist"])
    if oDb.execute("SELECT count(*) FROM albums a WHERE track_count <> (SELECT count(*) FROM tracks t WHERE t.album_id = a.album_id)").fetchone()[0]:
        raise ValueError("a track count is wrong")
    dTotals = {s: oDb.execute('SELECT count(*) FROM "%s"' % s).fetchone()[0] for s in dSpecs}
    oKb.log("TOTALS " + ", ".join("%s %d" % t for t in dTotals.items()))
    if not dTotals["albums"]: raise ValueError("no releases were read, so there is nothing to build")
    oDb.commit()
    writeCompanions(oDb, oKb)
    sSummary = "%s, %s, %s, %s and %s" % (plural(dTotals["albums"], "release"), plural(dTotals["tracks"], "track"), plural(dTotals["recordings"], "recording"),
                                          plural(dTotals["songs"], "song"), plural(dTotals["people"], "person", "people")) + ", %s, %s and %s" % (
                                          plural(dTotals["events"], "event"), plural(dTotals["videos"], "video"), plural(dTotals["works"], "screen work or book", "screen works and books"))
    return oKb.finish(oDb, sSummary)


def writeCompanions(oDb, oKb):
    """The settings, reports and every saved search that finds records in the new database, into the template folder;
    a saved search written before that now finds none is removed."""
    for sName, sText in sorted(dCompanions.items()):
        sPath = os.path.join(kbCore.sProject, "templates", "MichaelJackson", sName)
        if sName.lower().endswith(".sql"):
            try: iRows = len(oDb.execute(re.sub(r"(?m)^--.*$", "", sText)).fetchall())
            except Exception as oError:
                iRows = 0
                oKb.log("SEARCH %s failed: %s" % (sName, oError))
            oKb.log("SEARCH %s: %s" % (sName, plural(iRows, "row")))
            if not iRows:
                if os.path.isfile(sPath): os.remove(sPath)
                continue
        io.open(sPath, "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    return True


def cleanUp(oKb):
    """After a failed build with no database: no half-made template folder for the template check to stop on."""
    sTemplate = oKb.sTemplate
    if os.path.isfile(oKb.sTarget) or not os.path.isdir(sTemplate): return False
    shutil.rmtree(sTemplate, ignore_errors=True)
    oKb.log("CLEANED %s, which held no database" % sTemplate)
    return True


def main(lsArgs):
    lsArgs = [s.lower() for s in lsArgs]
    lsUnknown = [s for s in lsArgs if s not in ("--due", "--offline", "--refresh")]
    if lsUnknown:
        print("makeMichaelJackson does not know %s. It takes --due, --offline and --refresh." % ", ".join(lsUnknown))
        return 1
    oKb = kbCore.Builder("MichaelJackson", "MichaelJackson", __file__)
    oKb.lsSources = [sStamp]
    lsExtra = [os.path.join(sHere, "makeBeatles.py")]
    dState["bFetch"] = fetchDue(lsArgs)
    dState["bOffline"] = "--offline" in lsArgs
    if "--due" in lsArgs and not dState["bFetch"] and not gapsDue(lsArgs) and not oKb.isDue(lsExtra):
        print("MichaelJackson.db is current.")
        return 0
    oKb.startLog()
    oKb.log("data %s; fetch %s" % (sDataDir, "due" if dState["bFetch"] else "not due, so the saved answers are used"))
    try:
        if dState["bFetch"]: oKb.say("Asking MusicBrainz about Michael Jackson, one request a second; the first time takes about 20 minutes.")
        lArtists = findArtists(oKb)
        if not lArtists:
            oKb.say("MichaelJackson.db was not built: MusicBrainz %s." % ("could not be reached" if dState["bFetch"] else "has not been asked yet; run without --offline"))
            cleanUp(oKb)
            return 1
        dRows, lLinks, dTrackRelease = gather(lArtists, oKb)
        oKb.log("MUSICBRAINZ %d answers fetched, %d from the cache, %d failed%s" % (dState["iFetched"], dState["iCached"], dState["iFailed"],
                (": " + "; ".join(dState["lsFailed"][:20])) if dState["lsFailed"] else ""))
        if dState["iGaps"]:
            oKb.say("MusicBrainz was asked again for %s the last run missed." % plural(dState["iGaps"], "answer"))
            oKb.log("GAPS %s missing from the cache asked for: %d fetched, %d failed" % (plural(dState["iGaps"], "answer"), dState["iFetched"], dState["iFailed"]))
        if dState["bFetch"] or dState["iGaps"]:
            writeStamp(not dState["bFetch"])
            if dState["iFailed"]: oKb.say("MusicBrainz did not answer %s; the log names them, and the next build asks again." % plural(dState["iFailed"], "request"))
        oKb.isDue(lsExtra)
        return build(oKb, dRows, lLinks, dTrackRelease)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("MichaelJackson.db was not built: %s" % oError)
        cleanUp(oKb)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
