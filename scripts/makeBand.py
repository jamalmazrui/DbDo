r"""makeBand.py -- builds a band's career database for DbDo's library from MusicBrainz: templates\<Band>\<Band>.db,
with every official album, single and EP, the tracks on each, the recordings and who produced, wrote, sang and played on
them, the songs and their writers, the members and everyone credited, and the concerts and tours MusicBrainz knows.

WHY (10 December 2026, Jamal: "I also want you to do optional dbs for a few more of my favorite bands:
RollingStones.db, Eagles.db, and Doors.db. Go ahead and make this Homer proud."). Beatles.db and MichaelJackson.db were
each made by a script of their own. A third, fourth and fifth script would repeat the same thousand lines, so this one
builds any band from a few lines that describe it -- dBands below -- and a new band is a new entry there and in
configs\Library.inix, not a new program. It is makeMichaelJackson's method, kept whole: the same MusicBrainz requests,
cache, monthly refresh, gap filling, one-record-per-identity rule, YouTube searches for Play Media, saved searches kept
only when they find records, and kbCore's checks. What was particular to Michael Jackson -- the Jacksons' scope after
1984 and ChatGPT's Wikipedia supplement -- stays in makeMichaelJackson. A band here still takes a supplement of its own,
data\<Band>\Supplement.json in that script's form (events, videos, media), if one is ever written.

THE SOURCE. MusicBrainz, the open music encyclopedia of the MetaBrainz Foundation, a nonprofit; its core data is in the
public domain (CC0), so the database can be shared freely. Its web service answers in JSON, one request a second, as its
rules ask (makeBeatles' fetcher). Every answer is kept in data\<Band>\mb, so a rebuild needs no network, and the whole
set is asked for again when the last fetch is more than 30 days old (7 after one with failures), or with --refresh.
--offline never fetches.

THE ARTIST is found by searching, not by a fixed id, with a word its life span or disambiguation must show (the year
the band formed), and the log says which was chosen and why. Its members come from MusicBrainz's "member of band"
relationships, each with the years and instruments MusicBrainz gives.

THE TABLES, alike in every band database, so a saved search or a habit carries from one to the next:
    albums      each official release group: an album, single or EP, live, compilation or soundtrack, with its first
                release date and one official release's country, label and catalogue number.
    tracks      the tracks of that release, side or disc and position, with their length.
    recordings  each distinct recording, its artist credit, version, length and first release, and its credits in notes.
    songs       each song (a MusicBrainz work), its writers and first release; Play Media (Control+P) plays it.
    people      the band, its members, and every person and group credited: writers, producers, engineers, musicians.
    events      concerts, tours and festivals MusicBrainz knows, with venue and place.
The links: a track contains a recording, a recording records a song, a person wrote a song, produced or recorded a
release, is credited on a recording, is a member of the band, or performed at an event.

    scripts\makeBand <Band> [--due] [--refresh] [--offline]     one band, by its database name (RollingStones)
    scripts\makeBand --all [--due] [--refresh] [--offline]      every band in dBands, as the build runs it

The log goes to logs\DbDo-make<Band>-<stamp>.log. Exit code 0, or 1 when a database could not be built.
"""

import datetime, hashlib, io, json, os, re, shutil, sys, traceback, urllib.parse

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore
import makeBeatles as web

iFailPercent, iPageSize, iRefreshDays, iReleasePages, iRetryDays = 5, 100, 30, 3, 7
sMbApi = "https://musicbrainz.org/ws/2/"
sMbSite = "https://musicbrainz.org/"

# THE BANDS. Each entry says what makes its database its own; everything else is shared.
#   artist      (MusicBrainz name, type, a word the right match's life span or disambiguation shows)
#   display     the band as a sentence says it; plain is the same without "the" for a heading
#   era         a phrase for the whole career, for the database's description
#   writers     the songwriting team its saved search looks for, each a LIKE pattern on songs.writer
#   producers   (search name, the producer's name as MusicBrainz spells it, as a LIKE pattern)
#   examples    full-text examples, two each for songs, recordings, people and albums, which kbCore checks find records
#   groups      for a solo artist (type Person), the groups he recorded with, each (MusicBrainz name, type, a word its
#               life span or disambiguation shows); their releases join his, and he is linked to each as a member
# A SOLO ARTIST TOO (12 December 2026, Jamal: "create these public, optional dbs, based on the music related schema of
# DbDo templates: Tupac.db and VanMorrison.db"). The same tables and searches serve one person's career: the artist is
# found as a Person, and the groups he belonged to -- Them for Van Morrison, Thug Life for Tupac -- add their releases.
dBands = {
    "RollingStones": {
        "artist": ("The Rolling Stones", "Group", "1962"),
        "display": "the Rolling Stones", "plain": "Rolling Stones",
        "era": "from their first singles in 1963 to their latest releases",
        "writers": ("Jagger-Richards-Songs", "the songs Mick Jagger and Keith Richards wrote together", ["%Jagger%", "%Richards%"]),
        "producers": [("Jimmy-Miller-Productions", "Jimmy Miller", "Jimmy Miller")],
        "examples": {"songs": ["satisfaction", "\"keith richards\""], "recordings": ["live", "\"mick jagger\""],
                     "people": ["jagger", "producer"], "albums": ["exile", "live"]},
    },
    "Eagles": {
        "artist": ("Eagles", "Group", "1971"),
        "display": "the Eagles", "plain": "Eagles",
        "era": "from their first album in 1972 to their reunion and later releases",
        "writers": ("Henley-Frey-Songs", "the songs Don Henley and Glenn Frey wrote together", ["%Henley%", "%Frey%"]),
        "producers": [("Bill-Szymczyk-Productions", "Bill Szymczyk", "Bill Szymczyk"), ("Glyn-Johns-Productions", "Glyn Johns", "Glyn Johns")],
        "examples": {"songs": ["desperado", "\"don henley\""], "recordings": ["live", "\"glenn frey\""],
                     "people": ["henley", "producer"], "albums": ["hotel", "live"]},
    },
    "Tupac": {
        "artist": ("2Pac", "Person", "1971"),
        "display": "Tupac Shakur", "plain": "Tupac Shakur",
        "era": "from his first album in 1991 through the releases after his death in 1996",
        "groups": [("Thug Life", "Group", "")],
        "writers": ("Tupac-Shakur-Songs", "the songs Tupac Shakur wrote or co-wrote", ["%Shakur%"]),
        "producers": [("Johnny-J-Productions", "Johnny \"J\"", "Johnny%J%")],
        "examples": {"songs": ["changes", "shakur"], "recordings": ["remix", "2pac"],
                     "people": ["shakur", "producer"], "albums": ["makaveli", "greatest"]},
    },
    "VanMorrison": {
        "artist": ("Van Morrison", "Person", "1945"),
        "display": "Van Morrison", "plain": "Van Morrison",
        "era": "from his first singles with Them in 1964 to his latest albums",
        "groups": [("Them", "Group", "1964")],
        "writers": ("Van-Morrison-Songs", "the songs Van Morrison wrote or co-wrote", ["%Morrison%"]),
        "producers": [("Lewis-Merenstein-Productions", "Lewis Merenstein", "Lewis Merenstein")],
        "examples": {"songs": ["moondance", "morrison"], "recordings": ["live", "\"van morrison\""],
                     "people": ["morrison", "producer"], "albums": ["astral", "live"]},
    },
    # QUEEN AND LED ZEPPELIN (14 December 2026, Jamal: "enrich the dbs for the library", with ChatGPT's Queen.db and
    # LedZeppelin.db). MusicBrainz gives each career as for the other bands; ChatGPT's concert lists, official videos and
    # books join it from data\<Band>\Supplement.json (see addSupplement).
    "LedZeppelin": {
        "artist": ("Led Zeppelin", "Group", "1968"),
        "display": "Led Zeppelin", "plain": "Led Zeppelin",
        "era": "from their first album in 1969 to the releases after they disbanded in 1980",
        "writers": ("Page-Plant-Songs", "the songs Jimmy Page and Robert Plant wrote together", ["%Page%", "%Plant%"]),
        "producers": [("Jimmy-Page-Productions", "Jimmy Page", "Jimmy Page")],
        "examples": {"songs": ["stairway", "\"robert plant\""], "recordings": ["live", "\"jimmy page\""],
                     "people": ["page", "producer"], "albums": ["houses", "live"]},
    },
    "Queen": {
        "artist": ("Queen", "Group", "1970"),
        "display": "Queen", "plain": "Queen",
        "era": "from their first album in 1973 to their latest releases",
        "writers": ("Freddie-Mercury-Songs", "the songs Freddie Mercury wrote or co-wrote", ["%Mercury%"]),
        "producers": [("Roy-Thomas-Baker-Productions", "Roy Thomas Baker", "Roy Thomas Baker")],
        "examples": {"songs": ["bohemian", "\"freddie mercury\""], "recordings": ["live", "\"brian may\""],
                     "people": ["mercury", "producer"], "albums": ["opera", "live"]},
    },
    "Doors": {
        "artist": ("The Doors", "Group", "1965"),
        "display": "the Doors", "plain": "Doors",
        "era": "from their first album in 1967 through Jim Morrison's years and after",
        "writers": ("Jim-Morrison-Songs", "the songs Jim Morrison wrote or co-wrote", ["%Morrison%"]),
        "producers": [("Paul-Rothchild-Productions", "Paul A. Rothchild", "Paul%Rothchild")],
        "examples": {"songs": ["fire", "\"jim morrison\""], "recordings": ["live", "\"ray manzarek\""],
                     "people": ["morrison", "producer"], "albums": ["waiting", "live"]},
    },
}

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
}
# A SUPPLEMENT'S TABLES (14 December 2026), made only for a band whose data\<Band>\Supplement.json has rows for them, so
# the other bands' databases stay as they were: official videos, and works such as books about the band.
dExtraSpecs = {
    "videos": (["title", "publisher", "category", "stream_url"], ["title", "category"], ["title", "stream_url"]),
    "works": (["title", "kind", "maker", "year"], ["title", "maker", "year"], ["title", "maker", "year"]),
}
dIds = {"songs": "song_id", "videos": "video_id", "works": "work_id", "albums": "album_id", "tracks": "track_id", "recordings": "recording_id", "people": "person_id", "events": "event_id"}
dTypes = {"album_id": "INTEGER NOT NULL REFERENCES albums(album_id) ON DELETE CASCADE", "born": "TEXTDATE", "died": "TEXTDATE",
          "event_date": "TEXTDATE", "first_released": "TEXTDATE", "position": "INTEGER", "release_date": "TEXTDATE", "track_count": "INTEGER"}
dPicks = {"albums": ["artist", "country", "kind"], "events": ["artist", "category"], "people": ["kind", "role"]}
dKinds = {
    "contains_recording": "The track is this recording.",
    "credited_on": "The person is credited on the recording, as the link's notes say.",
    "member_of": "The person is or was a member of the band; the link's notes give the years and instruments MusicBrainz knows.",
    "performed_at": "The band performed at the event.",
    "presents": "The video presents the song.",
    "produced": "The person produced the release.",
    "recorded": "The artist recorded the release.",
    "records_song": "The recording is of this song.",
    "wrote": "The person wrote the song; the link's notes say composer, lyricist or writer.",
}


def bandDescriptions(sDb, d):
    """Every table's and field's one-sentence description, in the band's words."""
    sBand, sPlain = d["display"], d["plain"]
    bSolo = d["artist"][1] == "Person"
    return {
        ("*", ""): "The music career of %s, %s: albums, singles and EPs, their tracks, the recordings and who made them, the songs and their writers, %s, and the concerts and tours MusicBrainz knows. From MusicBrainz, whose core data is in the public domain; each record's url is its source." % (sBand, d["era"], "the groups he recorded with and everyone credited" if bSolo else "the members and everyone credited"),
        ("albums", ""): "Each official album, single or EP by %s. Enter goes to its tracks, its producers and its artist." % sBand,
        ("tracks", ""): "One place on one release: its side or disc, its position and its length. Enter goes to the recording.",
        ("recordings", ""): "Each distinct recording: a studio take, mix, remix or live performance. Enter goes to the song, and to who produced, sang and played on it.",
        ("songs", ""): "Each song, with who wrote it and when it was first released. Play Media (Control+P) plays it. Enter goes to its recordings and writers.",
        ("people", ""): ("%s, the groups he belonged to, and everyone credited: writers, producers, engineers and musicians. Enter goes to what each is credited on, and from %s to his groups." % (sBand, sBand))
                        if bSolo else "The band, its members, and everyone credited: writers, producers, engineers and musicians. Enter goes to what each is credited on, and from a member to the band.",
        ("events", ""): "Concerts, tours and festivals of %s that MusicBrainz knows, earliest first by date." % sBand,
        ("albums", "title"): "The release's title.",
        ("albums", "artist"): "Who it is credited to: %s, or a shared credit. F4 lists them." % (sBand if bSolo else "the " + sPlain),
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
        ("tracks", "stream_url"): "A YouTube search for the song by the release's artist. Play Media (Control+P) plays the top match; Open url shows the results.",
        ("recordings", "title"): "The recording's title.",
        ("recordings", "artist"): "Who it is credited to.",
        ("recordings", "version"): "Which version, such as a live performance or a remix, when MusicBrainz says.",
        ("recordings", "length"): "Its length, in minutes and seconds.",
        ("recordings", "first_released"): "The earliest release date among the releases here that carry it.",
        ("recordings", "stream_url"): "A YouTube search for the song by its artist. Play Media (Control+P) plays the top match; Open url shows the results.",
        ("songs", "title"): "The song's title.",
        ("songs", "writer"): "Who wrote it: composers, lyricists and writers.",
        ("songs", "performer"): "Who first released a recording of it.",
        ("songs", "first_released"): "The earliest release date of a recording of it.",
        ("songs", "stream_url"): "A free official stream of a recording of it when MusicBrainz knows one, else a YouTube search for the song. Play Media (Control+P) plays it, or the search's top match.",
        ("people", "name"): "The person's or group's name.",
        ("people", "kind"): "Person or group. F4 lists them.",
        ("people", "role"): "The main way they appear here: artist, member, writer, producer, engineer, singer or musician. F4 lists them.",
        ("people", "born"): "Born, or for a group, formed.",
        ("people", "died"): "Died, or for a group, disbanded.",
        ("people", "nation"): "The country MusicBrainz gives.",
        ("events", "title"): "The event's name.",
        ("events", "event_date"): "When it began.",
        ("events", "category"): "Concert, festival or other kind. F4 lists them.",
        ("events", "artist"): "Whose event it was.",
        ("events", "venue"): "Where it was held.",
        ("events", "place"): "The town or city, when known.",
        ("videos", ""): "Official videos of %s on YouTube: music videos, live performances and channel videos. Play Media (Control+P) plays one; Enter goes to the song it presents." % sBand,
        ("videos", "title"): "The video's title, as its channel gives it.",
        ("videos", "publisher"): "The channel that published it.",
        ("videos", "category"): "Music video, live performance, audio or channel video. F4 lists them.",
        ("videos", "stream_url"): "The video's address. Play Media (Control+P) plays it.",
        ("works", ""): "Books and other works about %s, with who wrote or made them and when." % sBand,
        ("works", "title"): "The work's title.",
        ("works", "kind"): "Book, film or other kind of work.",
        ("works", "maker"): "Who wrote or made it.",
        ("works", "year"): "When it was published or released.",
    }


def bandCompanions(sDb, d):
    """The settings file, the reports and the saved searches, named for this band. A search is kept only when it finds
    records in the new database."""
    sBand, sPlain = d["display"], d["plain"]
    dFiles = {
        sDb + ".inix": """; %(db)s.inix -- how this database opens, and how each table is heard.
;
; THE MUSIC OF %(upper)s, %(era)s, from MusicBrainz, the open music encyclopedia, whose core data is in the public domain.
; Each record's url is its MusicBrainz page (Control+Shift+U).
;
; FIND ONE. The window opens on albums, oldest first. Type the first letters of a title to land on it. Keywords and
; Filter Records (Control+F) work on any table; Full-text match searches songs, recordings, people and albums.
;
; HEAR AND FOLLOW. Shift+W says the whole record and ends with what it is related to. Enter goes from an album to its
; tracks, producers and artist; from a track to its recording; from a recording to its song and its credits; from a
; person to what they made, and from a member to the band. Backspace comes back. The question mark says a record's notes.
;
; PLAY. Play Media (Control+P) plays a song, track or recording: a free official stream when MusicBrainz knows one,
; else the top match of a YouTube search for it by its artist.
;
; scripts\\makeBand %(db)s in DbDo's development folder builds this database and writes this file.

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
""" % {"db": sDb, "upper": sBand.upper(), "era": d["era"]},
        "report.inix": """; Report definitions for the %(db)s template. Run them with Run Report (Alt+Shift+R).

FileTask = report

; The studio albums, oldest first.
[studio_albums]
@table = albums
@filter = kind = 'Album'
@sort = release_date, title
header = \"\"\"
# Studio Albums of %(title)s
\"\"\"
detail = \"\"\"
## $title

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
""" % {"db": sDb, "title": sBand[0].upper() + sBand[1:]},
        "Studio-Albums.sql": """-- Studio-Albums.sql -- the studio albums of %s, oldest first.

SELECT release_date, title, label
FROM albums
WHERE kind = 'Album'
ORDER BY release_date, title;
""" % sBand,
        "Live-Albums.sql": """-- Live-Albums.sql -- the live albums of %s, oldest first.

SELECT release_date, title, label
FROM albums
WHERE kind LIKE '%%Live%%'
ORDER BY release_date, title;
""" % sBand,
        "Members.sql": """-- Members.sql -- the members of %s, with the years and instruments MusicBrainz gives.

SELECT p.name, p.born, p.died, m.notes AS membership
FROM people p JOIN maps m ON m.tbl1 = 'people' AND m.prime1 = p.prime AND m.kind = 'member_of'
ORDER BY p.name;
""" % sBand,
        "Most-Recorded-Songs.sql": """-- Most-Recorded-Songs.sql -- the songs with the most recordings here: versions, mixes and live takes.

SELECT s.title, count(*) AS recordings
FROM songs s JOIN maps m ON m.tbl2 = 'songs' AND m.prime2 = s.prime AND m.kind = 'records_song'
GROUP BY s.song_id
ORDER BY recordings DESC, s.title
LIMIT 50;
""",
        "Concerts.sql": """-- Concerts.sql -- every concert and festival MusicBrainz knows, in order, with where it was.

SELECT event_date, title, venue, place
FROM events
ORDER BY event_date, title;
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
    # A SOLO ARTIST HAS GROUPS, NOT MEMBERS (12 December 2026): Members.sql would list the artist himself.
    if d["artist"][1] == "Person":
        del dFiles["Members.sql"]
        dFiles["Groups.sql"] = """-- Groups.sql -- the groups %s belonged to.

SELECT g.name, g.born AS formed, g.died AS ended
FROM people g JOIN maps m ON m.tbl2 = 'people' AND m.prime2 = g.prime AND m.kind = 'member_of'
ORDER BY g.born, g.name;
""" % sBand
    sName, sWhat, lsPatterns = d["writers"]
    dFiles[sName + ".sql"] = "-- %s.sql -- %s, by first release.\n\nSELECT first_released, title, writer\nFROM songs\nWHERE %s\nORDER BY first_released, title;\n" % (
        sName, sWhat, " AND ".join("writer LIKE '%s'" % s for s in lsPatterns))
    for sName, sProducer, sPattern in d["producers"]:
        dFiles[sName + ".sql"] = ("-- %s.sql -- the releases %s produced, oldest first.\n\nSELECT a.release_date, a.title, a.kind\n"
                                  "FROM albums a JOIN maps m ON m.tbl2 = 'albums' AND m.prime2 = a.prime AND m.kind = 'produced'\n"
                                  "JOIN people p ON m.tbl1 = 'people' AND m.prime1 = p.prime\nWHERE p.name LIKE '%s'\nORDER BY a.release_date;\n") % (sName, sProducer, sPattern)
    return dFiles


class Band:
    """One band's build: its folders, its fetch record and its counts, so one run can build several."""

    def __init__(self, sDb, lsArgs):
        self.sDb, self.d = sDb, dBands[sDb]
        self.sDataDir = os.path.join(kbCore.sProject, "data", sDb)
        self.sMbDir = os.path.join(self.sDataDir, "mb")
        self.sStamp = os.path.join(self.sDataDir, "fetched.inix")
        self.bOffline = "--offline" in lsArgs
        self.bFull = "--refresh" in lsArgs or not os.path.isdir(os.path.join(kbCore.sProject, "data", sDb, "mb"))
        self.bFetch = self.fetchDue(lsArgs)
        self.iFetched = self.iFailed = self.iCached = self.iGaps = 0
        self.lsFailed = []
        self.oKb = None

    # THE CACHE AND THE FETCH RECORD, as makeMichaelJackson keeps them.
    def cachePath(self, sPath, dParams):
        sKey = sPath + "?" + urllib.parse.urlencode(sorted(dParams.items()))
        sSafe = re.sub(r"[^A-Za-z0-9]+", "_", sKey)[:120]
        return os.path.join(self.sMbDir, sSafe + "_" + hashlib.sha1(sKey.encode("utf-8")).hexdigest()[:10] + ".json")

    def mbGet(self, sPath, dParams):
        """A MusicBrainz web service answer, from the cache unless this run fetches; None when there is none. An answer
        missing from the cache is fetched on any run but an --offline one, so a gap a busy server left is filled."""
        dParams = dict(dParams, fmt="json")
        sCache = self.cachePath(sPath, dParams)
        # A MONTHLY REFRESH ASKS ONLY WHAT CHANGES (11 December 2026). An edition's tracks and credits, and which
        # editions a release group has, seldom change once entered, and asking again for all of them took the Rolling
        # Stones three hours. A refresh asks again for the band, its list of release groups and its events, so new
        # releases arrive and are then read; the saved answer about an edition stays. --refresh still asks for all.
        bKeep = sPath == "release" or sPath.startswith("release/")
        if self.bFetch and bKeep and not self.bFull and os.path.isfile(sCache):
            self.iCached += 1
            return json.loads(io.open(sCache, encoding="utf-8").read())
        if not self.bFetch and os.path.isfile(sCache):
            self.iCached += 1
            return json.loads(io.open(sCache, encoding="utf-8").read())
        if not self.bFetch and self.bOffline: return None
        if not self.bFetch: self.iGaps += 1
        sUrl = sMbApi + sPath + "?" + urllib.parse.urlencode(dParams, safe="|:")
        binBody, sReason = web.getUrl(sUrl, self.oKb)
        if binBody is None:
            self.iFailed += 1
            self.lsFailed.append("%s: %s" % (sUrl, sReason))
            self.oKb.log("FAILED %s: %s" % (sUrl, sReason))
            if os.path.isfile(sCache): return json.loads(io.open(sCache, encoding="utf-8").read())
            return None
        self.iFetched += 1
        os.makedirs(self.sMbDir, exist_ok=True)
        io.open(sCache + ".part", "wb").write(binBody)
        os.replace(sCache + ".part", sCache)
        self.oKb.log("FETCHED %s: %d bytes" % (sUrl, len(binBody)))
        self.oKb.heartbeat("%s: %d MusicBrainz answers fetched, %d failed so far." % (self.sDb, self.iFetched, self.iFailed))
        return json.loads(binBody.decode("utf-8"))

    def readStamp(self):
        dStamp = {}
        if os.path.isfile(self.sStamp):
            for sLine in io.open(self.sStamp, encoding="utf-8-sig").read().splitlines():
                if "=" in sLine and not sLine.startswith(";"): dStamp[sLine.split("=", 1)[0].strip()] = sLine.split("=", 1)[1].strip()
        return dStamp

    def fetchDue(self, lsArgs):
        if "--offline" in lsArgs: return False
        if "--refresh" in lsArgs or not os.path.isdir(self.sMbDir): return True
        dStamp = self.readStamp()
        try: dtLast = datetime.datetime.strptime(dStamp.get("fetched", ""), "%Y-%m-%d %H:%M:%S")
        except ValueError: return True
        iDone, iFailed = int(dStamp.get("fetched_answers", "0") or 0), int(dStamp.get("failed", "0") or 0)
        iDays = iRetryDays if iFailed * 100 > max(iDone + iFailed, 1) * iFailPercent else iRefreshDays
        return datetime.datetime.now() - dtLast > datetime.timedelta(days=iDays)

    def gapsDue(self):
        if self.bOffline: return False
        try: return int(self.readStamp().get("failed", "0") or 0) > 0
        except ValueError: return False

    def writeStamp(self, bGapsOnly=False):
        dOld = self.readStamp()
        sFetched = dOld.get("fetched") if bGapsOnly and dOld.get("fetched") else datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        iAnswers = (int(dOld.get("fetched_answers", "0") or 0) if bGapsOnly else 0) + self.iFetched
        lsLines = ["; When makeBand last asked MusicBrainz about %s, and how it went. Kept on this disk only." % self.d["display"], "[Fetch]",
                   "fetched=" + sFetched, "fetched_answers=%d" % iAnswers, "failed=%d" % self.iFailed]
        os.makedirs(self.sDataDir, exist_ok=True)
        io.open(self.sStamp, "wb").write(b"\xef\xbb\xbf" + ("\r\n".join(lsLines) + "\r\n").encode("utf-8"))

    # READING MUSICBRAINZ.
    def findBand(self, tArtist=None):
        sName, sType, sHint = tArtist or self.d["artist"]
        dAnswer = self.mbGet("artist", {"query": 'artist:"%s" AND type:%s' % (sName, sType.lower()), "limit": "10"}) or {}
        lHits = [d for d in dAnswer.get("artists", []) if d.get("type") == sType and (d.get("name", "").lower() == sName.lower() or
                 any(a.get("name", "").lower() == sName.lower() for a in d.get("aliases", []) or []))]
        lHits.sort(key=lambda d: (sHint not in (d.get("life-span", {}).get("begin", "") + " " + d.get("disambiguation", "")), -int(d.get("score", 0))))
        if not lHits:
            self.oKb.log("ARTIST %s: no %s matched in %s" % (sName, sType, [(d.get("name"), d.get("type"), d.get("score")) for d in dAnswer.get("artists", [])[:5]]))
            return None
        dPick = lHits[0]
        dFull = self.mbGet("artist/" + dPick["id"], {"inc": "artist-rels+url-rels+aliases"}) or dPick
        self.oKb.log("ARTIST %s: chose %s (%s, %s, formed %s, score %s) from %s" % (sName, dFull.get("name"), dFull.get("id"), dFull.get("disambiguation", ""),
                     dFull.get("life-span", {}).get("begin", ""), dPick.get("score"), plural(len(lHits), "match", "matches")))
        return dFull

    def releaseGroups(self, dArtist):
        lGroups, iOffset, iTotal = [], 0, 1
        while iOffset < iTotal:
            dPage = self.mbGet("release-group", {"artist": dArtist["id"], "limit": str(iPageSize), "offset": str(iOffset)})
            if not dPage: break
            iTotal = dPage.get("release-group-count", 0)
            lPage = dPage.get("release-groups", [])
            if not lPage: break
            lGroups += lPage
            iOffset += len(lPage)
        self.oKb.log("RELEASE GROUPS %s: %d of %d" % (dArtist.get("name"), len(lGroups), iTotal))
        # OLDEST FIRST, ORIGINALS BEFORE COMPILATIONS (11 December 2026): a recording's credits are read where it is
        # first met, so it should be met on the album it was made for, not a later compilation or live set. A
        # date of only a year sorts after the full dates of that year.
        lGroups.sort(key=lambda d: ((d.get("first-release-date") or "9999")[:10].ljust(10, "~"), bool(d.get("secondary-types")), (d.get("title") or "").lower()))
        return lGroups

    def chooseRelease(self, dGroup):
        """The release that stands for a release group: official, earliest, preferring the US, then Britain, then
        worldwide; "failed" when MusicBrainz did not answer, so the next run asks again."""
        lReleases, iFailedBefore = [], self.iFailed
        for iPage in range(iReleasePages):
            dPage = self.mbGet("release", {"release-group": dGroup["id"], "status": "official", "inc": "media", "limit": str(iPageSize), "offset": str(iPage * iPageSize)})
            if not dPage: break
            lReleases += dPage.get("releases", [])
            if len(lReleases) >= dPage.get("release-count", 0): break
        if not lReleases: return "failed" if self.iFailed > iFailedBefore else None
        lDated = [d for d in lReleases if dateText(d.get("date"))]
        dRank = {"US": 0, "GB": 1, "XW": 2}
        return sorted(lDated or lReleases, key=lambda d: (d.get("date") or "9999", dRank.get(d.get("country"), 3),
                                                          -sum(int(m.get("track-count") or 0) for m in d.get("media", []))))[0]

    def gather(self, dBand):
        """Everything the database holds, as plain rows keyed by MusicBrainz id, with the links between them."""
        dRows = {s: {} for s in dSpecs}
        lLinks, dTrackRelease = [], {}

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

        person(dBand, "Artist")
        dRows["people"][dBand["id"]]["role"] = "Artist"
        # THE MEMBERS, with their years and instruments in the link's notes and in their own notes.
        iMembers = 0
        setProduced = set()
        for dRel in dBand.get("relations", []):
            if dRel.get("type") != "member of band" or not dRel.get("artist") or dRel.get("direction") != "backward": continue
            sYears = "-".join(s for s in (dRel.get("begin") or "", dRel.get("end") or "") if s) or ""
            sDetail = "; ".join(s for s in (", ".join(dRel.get("attributes") or []), sYears) if s)
            sMember = person(dRel["artist"], "Member")
            dRows["people"][sMember]["role"] = "Member"
            lLinks.append(("people", sMember, "member_of", "people", dBand["id"], sDetail))
            dRow = dRows["people"][sMember]
            dRow["notes"] = (dRow.get("notes") or "## About") + "\n- Member of %s%s" % (self.d["display"], (": " + sDetail) if sDetail else "")
            iMembers += 1
        self.oKb.log("MEMBERS %d" % iMembers)

        lGroups = self.releaseGroups(dBand)
        # A SOLO ARTIST'S GROUPS (12 December 2026): each group's releases join his, and he is linked to it as a member.
        for tGroup in self.d.get("groups", []):
            dGroupArtist = self.findBand(tGroup)
            if not dGroupArtist:
                self.oKb.log("GROUP %s: not found, so its releases are left out" % tGroup[0])
                continue
            person(dGroupArtist, "Group")
            dRows["people"][dGroupArtist["id"]]["role"] = "Group"
            lLinks.append(("people", dBand["id"], "member_of", "people", dGroupArtist["id"], ""))
            lMore = [d for d in self.releaseGroups(dGroupArtist) if d["id"] not in {x["id"] for x in lGroups}]
            self.oKb.log("GROUP %s: %s added" % (dGroupArtist.get("name"), plural(len(lMore), "release group")))
            lGroups += lMore
        self.oKb.say("%s: %s to read." % (self.sDb, plural(len(lGroups), "release group")))
        for iIndex, dGroup in enumerate(lGroups, 1):
            self.oKb.heartbeat("%s: release group %d of %d, %s." % (self.sDb, iIndex, len(lGroups), dGroup.get("title")), iIndex == len(lGroups))
            if dGroup["id"] in dRows["albums"]: continue
            dChosen = self.chooseRelease(dGroup)
            if dChosen == "failed":
                self.oKb.log("SKIP %s (%s): MusicBrainz did not answer for its releases; the next run asks again" % (dGroup.get("title"), dGroup["id"]))
                continue
            if not dChosen:
                self.oKb.log("SKIP %s (%s): no official release" % (dGroup.get("title"), dGroup["id"]))
                continue
            dRelease = self.mbGet("release/" + dChosen["id"], {"inc": "recordings+artist-credits+labels+artist-rels+recording-level-rels+work-rels+work-level-rels+url-rels"})
            if not dRelease:
                self.oKb.log("SKIP %s (%s): its release %s could not be read" % (dGroup.get("title"), dGroup["id"], dChosen["id"]))
                continue
            lsKind = [dGroup.get("primary-type") or "Other"] + list(dGroup.get("secondary-types") or [])
            lLabels = dRelease.get("label-info") or []
            sArtistCredit = creditText(dRelease.get("artist-credit")) or dBand.get("name")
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
                    if (dRel["artist"].get("id"), dGroup["id"]) in setProduced: continue
                    setProduced.add((dRel["artist"].get("id"), dGroup["id"]))
                    lLinks.append(("people", person(dRel["artist"], "Producer"), "produced", "albums", dGroup["id"], dRel["type"]))
            sEdition = " / ".join(s for s in (sArtistCredit, dRelease.get("country"), dRelease.get("date"), dRows["albums"][dGroup["id"]]["catalogue"]) if s)
            for dMedium in dRelease.get("media", []):
                sPart = "%s %s" % (dMedium.get("format") or "Disc", dMedium.get("position") or 1)
                for dTrack in dMedium.get("tracks", []):
                    dRecording = dTrack.get("recording") or {}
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
                                # A PRODUCER OF A TRACK PRODUCED ITS RELEASE (11 December 2026). The Doors' producers are
                                # credited on each release, but the Eagles' and the Rolling Stones' on each recording, so
                                # their producer view had one row and Jimmy Miller's productions none.
                                if sType in ("producer", "co-producer") and (dRel["artist"].get("id"), dGroup["id"]) not in setProduced:
                                    setProduced.add((dRel["artist"].get("id"), dGroup["id"]))
                                    lLinks.append(("people", person(dRel["artist"], sPersonRole), "produced", "albums", dGroup["id"], sType))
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
        for dSong in dRows["songs"].values():
            lRecs = sorted([dRows["recordings"][s] for s in dSong.get("lsRecordings", []) if s in dRows["recordings"]], key=lambda d: d.get("first_released") or "9999")
            dSong["writer"] = "; ".join(dSong.get("lsWriters", [])) or None
            dSong["first_released"] = lRecs[0]["first_released"] if lRecs else None
            dSong["performer"] = lRecs[0]["artist"] if lRecs else None
            dSong["stream_url"] = next((d["stream"] for d in lRecs if d.get("stream")), None)
            dSong["notes"] = "## Song\n\n- Written by: %s\n- Recordings here: %d" % (dSong["writer"] or "not given by MusicBrainz", len(lRecs))
        for dRec in dRows["recordings"].values():
            dRec["notes"] = "## Credits\n\n" + ("\n".join("- " + s for s in sorted(set(dRec["lsCredits"]))) if dRec["lsCredits"] else "- None given by MusicBrainz")
            if dRec.get("stream"): dRec["notes"] += "\n\n[Listen](%s)" % dRec["stream"]

        iOffset, iTotal = 0, 1
        while iOffset < iTotal:
            dPage = self.mbGet("event", {"artist": dBand["id"], "limit": str(iPageSize), "offset": str(iOffset), "inc": "place-rels+area-rels"})
            if not dPage:
                dPage = self.mbGet("event", {"artist": dBand["id"], "limit": str(iPageSize), "offset": str(iOffset)})
                self.oKb.log("EVENTS at %d: asked without places, %s" % (iOffset, "answered" if dPage else "no answer"))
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
                dRows["events"][dEvent["id"]] = {"title": dEvent.get("name"), "event_date": dateText((dEvent.get("life-span") or {}).get("begin")),
                                                 "artist": dBand.get("name"), "category": dEvent.get("type") or "Event", "venue": sVenue, "place": sPlace,
                                                 "url": sMbSite + "event/" + dEvent["id"], "tags": dEvent.get("type") or "Event"}
                lLinks.append(("people", dBand["id"], "performed_at", "events", dEvent["id"], ""))
        self.oKb.log("EVENTS %d" % iTotal)
        return dRows, lLinks, dTrackRelease

    def addSupplement(self, dRows, lLinks):
        """data\\<Band>\\Supplement.json, when there is one: concerts and other dated events, official videos and works,
        in makeMichaelJackson's form, joined to MusicBrainz's records. An event on a date MusicBrainz already has, of the
        same category, is left out as the same event; a release event is left out, since albums carry release dates; a
        video presenting a song gives that song its stream, so Play Media plays the official video, not a search."""
        sPath = os.path.join(self.sDataDir, "Supplement.json")
        if not os.path.isfile(sPath):
            self.oKb.log("SUPPLEMENT none at %s" % sPath)
            return 0
        dSupplement = json.loads(io.open(sPath, encoding="utf-8-sig").read())
        sBandKey = next((k for k, d in dRows["people"].items() if d.get("role") == "Artist"), None)
        setKnown = {(d.get("event_date"), d.get("category")) for d in dRows["events"].values()}
        iEvents = iSkipped = 0
        for sKey, dEvent in dSupplement.get("events", {}).items():
            sCategory, sWhen = dEvent.get("category") or "Event", dateText(dEvent.get("event_date") or "")
            if sCategory == "Release" or (sWhen, sCategory) in setKnown:
                iSkipped += 1
                continue
            sPlace = ", ".join(s for s in (dEvent.get("place"), dEvent.get("nation")) if s) or None
            dRows["events"]["supplement:" + sKey] = {"title": dEvent.get("title"), "event_date": sWhen, "category": sCategory,
                                                     "artist": self.d["display"][0].upper() + self.d["display"][1:], "venue": dEvent.get("venue"),
                                                     "place": sPlace, "notes": dEvent.get("notes"), "tags": dEvent.get("tags") or sCategory, "url": dEvent.get("url")}
            if sBandKey and sCategory == "Concert": lLinks.append(("people", sBandKey, "performed_at", "events", "supplement:" + sKey, ""))
            iEvents += 1
        dSongsByTitle = {}
        for sKey, dSong in dRows["songs"].items(): dSongsByTitle.setdefault(kbKey(dSong.get("title")), sKey)
        sPrefix = r"^\s*(?:%s)\s*[-–:]\s*" % "|".join(re.escape(s) for s in {self.d["artist"][0], self.d["plain"], self.d["display"]})
        dRows["videos"], iPlayable = {}, 0
        for sKey, dVideo in dSupplement.get("videos", {}).items():
            dRows["videos"][sKey] = {s: dVideo.get(s) for s in ("title", "publisher", "category", "stream_url", "notes", "tags", "url")}
            sTitle = re.sub(r"\s*[\(\[].*?[\)\]]", "", re.sub(sPrefix, "", dVideo.get("title") or "", flags=re.I))
            sSong = dSongsByTitle.get(kbKey(sTitle))
            if sSong:
                lLinks.append(("videos", sKey, "presents", "songs", sSong, ""))
                if not dRows["songs"][sSong].get("stream_url") and dVideo.get("stream_url"):
                    dRows["songs"][sSong]["stream_url"] = dVideo["stream_url"]
                    iPlayable += 1
        dRows["works"] = {}
        for sKey, dWork in dSupplement.get("media", {}).items():
            dRows["works"][sKey] = {"title": dWork.get("title"), "kind": dWork.get("category") or "Book", "maker": dWork.get("author"),
                                    "year": dateText(dWork.get("published") or ""), "notes": dWork.get("notes"), "tags": dWork.get("tags"), "url": dWork.get("url")}
        self.oKb.log("SUPPLEMENT %d events (%d left out as releases or already in MusicBrainz), %d videos (%d songs given an official video), %d works" % (
            iEvents, iSkipped, len(dRows["videos"]), iPlayable, len(dRows["works"])))
        return iEvents + len(dRows["videos"]) + len(dRows["works"])

    def build(self, dRows, lLinks, dTrackRelease):
        oKb, sDb = self.oKb, self.sDb
        dSpecs = dict(globals()["dSpecs"])
        for sTable in ("videos", "works"):
            if dRows.get(sTable): dSpecs[sTable] = dExtraSpecs[sTable]
        # A YOUTUBE SEARCH WHERE NO OFFICIAL STREAM IS KNOWN, as in Beatles and MichaelJackson, so Play Media plays
        # every song, track and recording; an official address is never replaced.
        dSearches = {}
        for sTable in ("songs", "tracks", "recordings"):
            for sKey, dRow in dRows[sTable].items():
                if dRow.get("stream_url") or not dRow.get("title"): continue
                sArtist = dRow.get("performer") or dRow.get("artist") or ""
                if sTable == "tracks" and not sArtist: sArtist = (dRows["albums"].get(dTrackRelease.get(sKey), {}) or {}).get("artist") or ""
                dRow["stream_url"] = web.youtubeSearchUrl(sArtist or self.d["artist"][0], dRow["title"])
                dSearches[sTable] = dSearches.get(sTable, 0) + 1
        oKb.log("SEARCHES YouTube search addresses given: %s" % (", ".join("%s %d" % t for t in dSearches.items()) or "none"))
        dRefs, dPrimes = {}, {}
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
        for sTable in [s for s in ("people", "albums", "songs", "recordings", "events", "tracks", "videos", "works") if s in dSpecs]:
            iMerged = 0
            for sKey, dRow in dRows[sTable].items():
                dValues = {s: dRow.get(s) for s in dSpecs[sTable][0] + ["notes", "tags", "url"] if s != "album_id"}
                if sTable == "albums": dValues["track_count"] = 0
                if sTable == "tracks":
                    if ("albums", dTrackRelease[sKey]) not in dRefs: continue
                    dValues["album_id"] = dRefs["albums", dTrackRelease[sKey]][0]
                # ONE RECORD FOR ONE IDENTITY: two MusicBrainz entries alike in every prime field are one record here.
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
        oKb.describe(oDb, bandDescriptions(sDb, self.d))
        for sTable, lsFields in sorted(list(dPicks.items()) + [("videos", ["category"]), ("works", ["kind"])]):
            if sTable not in dSpecs: continue
            for sField in lsFields:
                lsValues = [r[0] for r in oDb.execute('SELECT DISTINCT "%s" FROM "%s" WHERE coalesce("%s", \'\') <> \'\'' % (sField, sTable, sField))]
                for iOrdinal, sValue in enumerate(sorted(lsValues, key=str.lower), 1):
                    oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal) VALUES ('makeBand', ?, ?, ?, ?)", (sTable, sField, sValue, iOrdinal))
        for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
            oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeBand', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
        bSupplement = "videos" in dSpecs or "works" in dSpecs or any(k.startswith("supplement:") for k in dRows["events"])
        oKb.facts(oDb, {
            "license": "CC0 1.0",
            "licenseUrl": "https://creativecommons.org/publicdomain/zero/1.0/",
            "notice": "Releases, tracks, recordings, songs, credits and events from MusicBrainz (musicbrainz.org), the open music encyclopedia of the MetaBrainz Foundation, whose core data is in the public domain under CC0. Each record's url is its source." + (
                " Further concerts, official videos and books about the band, as facts with a link to each source: the band's official concert archives, its YouTube channel, Wikipedia and Open Library." if bSupplement else ""),
            "source": "MusicBrainz",
            "sourceUrl": "https://musicbrainz.org",
        })
        dEx = self.d["examples"]
        oKb.index(oDb, "songs", "song_id", ["title", "writer", "performer", "notes", "tags"], "bm25(12.0, 5.0, 3.0, 1.0, 2.0)", dEx["songs"], ["title"])
        oKb.index(oDb, "recordings", "recording_id", ["title", "artist", "version", "notes"], "bm25(12.0, 4.0, 3.0, 1.0)", dEx["recordings"], ["title", "artist"])
        oKb.index(oDb, "people", "person_id", ["name", "role", "notes"], "bm25(12.0, 4.0, 1.0)", dEx["people"], ["name"])
        oKb.index(oDb, "albums", "album_id", ["title", "artist", "kind", "label", "notes"], "bm25(12.0, 5.0, 3.0, 2.0, 1.0)", dEx["albums"], ["title", "artist"])
        if oDb.execute("SELECT count(*) FROM albums a WHERE track_count <> (SELECT count(*) FROM tracks t WHERE t.album_id = a.album_id)").fetchone()[0]:
            raise ValueError("a track count is wrong")
        dTotals = {s: oDb.execute('SELECT count(*) FROM "%s"' % s).fetchone()[0] for s in dSpecs}
        oKb.log("TOTALS " + ", ".join("%s %d" % t for t in dTotals.items()))
        if not dTotals["albums"]: raise ValueError("no releases were read, so there is nothing to build")
        oDb.commit()
        self.writeCompanions(oDb)
        sSummary = "%s, %s, %s, %s, %s and %s" % (plural(dTotals["albums"], "release"), plural(dTotals["tracks"], "track"), plural(dTotals["recordings"], "recording"),
                                                 plural(dTotals["songs"], "song"), plural(dTotals["people"], "person", "people"), plural(dTotals["events"], "event"))
        if "videos" in dTotals: sSummary += ", %s" % plural(dTotals["videos"], "video")
        if "works" in dTotals: sSummary += ", %s" % plural(dTotals["works"], "book or work", "books and works")
        return oKb.finish(oDb, sSummary)

    def writeCompanions(self, oDb):
        """The settings, reports and every saved search that finds records, into the template folder; a saved search
        written before that now finds none is removed, since the build's template check stops on one that finds none."""
        for sName, sText in sorted(bandCompanions(self.sDb, self.d).items()):
            sPath = os.path.join(kbCore.sProject, "templates", self.sDb, sName)
            if sName.lower().endswith(".sql"):
                try: iRows = len(oDb.execute(re.sub(r"(?m)^--.*$", "", sText)).fetchall())
                except Exception as oError:
                    iRows = 0
                    self.oKb.log("SEARCH %s failed: %s" % (sName, oError))
                self.oKb.log("SEARCH %s: %s" % (sName, plural(iRows, "row")))
                if not iRows:
                    if os.path.isfile(sPath): os.remove(sPath)
                    continue
            io.open(sPath, "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))

    def cleanUp(self):
        """After a failed build with no database: no half-made template folder for the template check to stop on."""
        if os.path.isfile(self.oKb.sTarget) or not os.path.isdir(self.oKb.sTemplate): return False
        shutil.rmtree(self.oKb.sTemplate, ignore_errors=True)
        self.oKb.log("CLEANED %s, which held no database" % self.oKb.sTemplate)
        return True

    def run(self, lsArgs):
        self.oKb = oKb = kbCore.Builder(self.sDb, self.sDb, __file__)
        oKb.lsSources = [self.sStamp] + [s for s in [os.path.join(self.sDataDir, "Supplement.json")] if os.path.isfile(s)]
        lsExtra = [os.path.join(sHere, "makeBeatles.py")]
        if "--due" in lsArgs and not self.bFetch and not self.gapsDue() and not oKb.isDue(lsExtra):
            print("%s.db is current." % self.sDb)
            return 0
        oKb.startLog()
        oKb.log("band %s; data %s; fetch %s" % (self.d["artist"][0], self.sDataDir, "due" if self.bFetch else "not due, so the saved answers are used"))
        try:
            if self.bFetch: oKb.say("Asking MusicBrainz about %s, one request a second; the first time takes 10 to 30 minutes." % self.d["display"])
            dBand = self.findBand()
            if not dBand:
                oKb.say("%s.db was not built: MusicBrainz %s." % (self.sDb, "could not be reached" if self.bFetch else "has not been asked yet; run without --offline"))
                self.cleanUp()
                return 1
            dRows, lLinks, dTrackRelease = self.gather(dBand)
            self.addSupplement(dRows, lLinks)
            oKb.log("MUSICBRAINZ %d answers fetched, %d from the cache, %d failed%s" % (self.iFetched, self.iCached, self.iFailed,
                    (": " + "; ".join(self.lsFailed[:20])) if self.lsFailed else ""))
            if self.iGaps: oKb.say("MusicBrainz was asked again for %s the last run missed." % plural(self.iGaps, "answer"))
            if self.bFetch or self.iGaps:
                self.writeStamp(not self.bFetch)
                if self.iFailed: oKb.say("MusicBrainz did not answer %s; the log names them, and the next build asks again." % plural(self.iFailed, "request"))
            oKb.isDue(lsExtra)
            return self.build(dRows, lLinks, dTrackRelease)
        except Exception as oError:
            oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
            oKb.say("%s.db was not built: %s" % (self.sDb, oError))
            self.cleanUp()
            return 1


def plural(iCount, sOne, sMany=""):
    return kbCore.plural(iCount, sOne, sMany)


def lengthText(iMilliseconds):
    if not iMilliseconds: return None
    iSeconds = int(round(iMilliseconds / 1000.0))
    return "%d:%02d" % (iSeconds // 60, iSeconds % 60)


def dateText(sDate):
    return sDate if re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", sDate or "") else None


def creditText(lCredit):
    """An artist credit as it reads: names joined by their join phrases."""
    return "".join((d.get("name") or d.get("artist", {}).get("name", "")) + (d.get("joinphrase") or "") for d in lCredit or []).strip()


def kbKey(sText):
    return web.textKey(sText)


def insertRow(oDb, sTable, dValues):
    lsNames = [s for s in dValues if dValues[s] not in (None, "")]
    return oDb.execute('INSERT INTO "%s" (%s) VALUES (%s) RETURNING "%s", prime' % (
        sTable, ", ".join('"%s"' % s for s in lsNames), ", ".join("?" for s in lsNames), dIds[sTable]), [dValues[s] for s in lsNames]).fetchone()


def main(lsArgs):
    lsFlags = [s.lower() for s in lsArgs if s.startswith("-")]
    lsBands = [s for s in lsArgs if not s.startswith("-")]
    lsUnknown = [s for s in lsFlags if s not in ("--due", "--offline", "--refresh", "--all")]
    dByLower = {s.lower(): s for s in dBands}
    lsNotBands = [s for s in lsBands if s.lower() not in dByLower]
    if lsUnknown or lsNotBands or not (lsBands or "--all" in lsFlags):
        print("makeBand builds a band's database: makeBand <Band> or makeBand --all, with --due, --offline or --refresh.")
        print("Its bands: " + ", ".join(sorted(dBands)) + "." + ("" if not (lsUnknown or lsNotBands) else " It does not know " + ", ".join(lsUnknown + lsNotBands) + "."))
        return 1
    lsChosen = sorted(dBands) if "--all" in lsFlags else [dByLower[s.lower()] for s in lsBands]
    iFailed = 0
    for sDb in lsChosen:
        if Band(sDb, lsFlags).run(lsFlags): iFailed += 1
    return 1 if iFailed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
