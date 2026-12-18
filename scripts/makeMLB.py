r"""makeMLB.py -- builds templates\MLB\MLB.db: Major League Baseball from 1871 on, every player, team season, batting,
pitching and fielding line, manager, award, Hall of Fame ballot, postseason series, salary, college and ballpark, from
the Lahman Baseball Database.

WHY (12 December 2026, Jamal: "evaluate and prepare a schema for a sport, e.g., Tennis.db, NFL.db, or MLB.db, containing
individual and team stats that are publicly available", then "Go with MLB.db"). Of the three, baseball's statistics are
the most completely and freely published: the Lahman Baseball Database, kept by SABR, has every major-league season
since 1871, the Negro Leagues' too, under Creative Commons Attribution-ShareAlike 3.0, the license DbDo's other public
databases built from Wikipedia carry in its newer form. Tennis's best files forbid commercial use, and the NFL's data
belongs to its owners, so they wait.

THE SOURCE, tried in this order, each download kept in data\MLB\cache and read again after 90 days or when this script
changes:
    SABR's comma-delimited release   the newest version, read from SABR's Box share page (sBoxShare): its CSV files,
                                     or the CSV files of a zip it holds
    the Baseball Databank's copies   the same tables, one CSV each, on GitHub (lsMirrors), perhaps seasons behind;
                                     the one with the latest season is used when SABR's release is not whole, and any
                                     table the chosen source lacks comes from the next
TEST AND LEARN: the log names where each table came from, how many rows it had, and the first bytes of any download
that was not what was asked for, so a moved file shows in the next cycle's log.

THE TABLES, as DbDo keeps any table. Each begins with a letter no other table here uses, and none with d or m, which
DbDo's own defs and maps take, so first-letter navigation in the table list reaches each one:
    awards       each award won, vote received for one, or All-Star selection
    ballplayers  every player, manager and Hall of Famer: born, died, bats, throws, size, career; notes give a career summary
    colleges     the schools players attended (maps link each player to his)
    fielders     a player's season at one position for one team
    hitters      a player's batting season for one team
    inductees    every Hall of Fame ballot a person appeared on
    pitchers     a player's pitching season for one team
    rounds       every postseason series
    skippers     a manager's season with one team (managers would share m with maps)
    teams        a team's season: standings, runs, attendance, park
    venues       the ballparks (maps link each team season to its home parks)
    wages        player salaries by year, from 1985 (salaries would share s with skippers)
A season line links to its player and its team season through ballplayer_id and team_id, so the question mark, Enter and
Shift+W reach the player's whole record; Enter on a player lists his seasons.

    scripts\makeMLB [--due] [--offline]

--offline uses only the cache. The log goes to logs\DbDo-makeMLB-<stamp>.log. Exit code 0, or 1 when the database could
not be built.
"""

import csv, io, os, re, sqlite3, sys, time, traceback, urllib.request, zipfile

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore

iRefreshDays, iTimeout, iMinPeople = 90, 180, 20000
sData = os.path.join(kbCore.sProject, "data", "MLB")
sCache = os.path.join(sData, "cache")
sAgent = "DbDo-makeMLB/1.0 (+https://github.com/JamalMazrui/DbDo)"
sLahmanPage = "https://sabr.org/lahman-database/"
# SABR'S BOX SHARE (12 December 2026, the first build's log). The /shared/static/<id>.zip form answered 404: the share
# is a Box page, not a direct link. gather reads the page, finds the files it lists (and one level of folders), and
# downloads each through Box's shared-file download address, the one the page's own Download button uses.
sBoxHost = "https://sabr.box.com"
sBoxShare = "y1prhc795jk8zvmelfd3jq7tl389y6cd"
# THE DATABANK'S COPIES (12 December 2026). chadwickbureau/baseballdatabank is gone from GitHub (404 for every file);
# these repositories keep copies of it in the same core/ layout. Each is tried on master and main, and the one with
# the latest season wins; the log says which, and how many seasons it has.
lsMirrors = ["cbwinslow/baseballdatabank", "aarbizu/baseballdatabank", "chadwickbureau/baseballdatabank"]
sMirrorUrl = "https://raw.githubusercontent.com/%s/%s/core/%s"
lsFiles = ["AllstarFull.csv", "AwardsPlayers.csv", "AwardsSharePlayers.csv", "Batting.csv", "CollegePlaying.csv", "Fielding.csv",
           "HallOfFame.csv", "HomeGames.csv", "Managers.csv", "Parks.csv", "People.csv", "Pitching.csv", "Salaries.csv", "Schools.csv",
           "SeriesPost.csv", "Teams.csv", "TeamsFranchises.csv"]

sPlayer = "INTEGER REFERENCES ballplayers(ballplayer_id)"
sTeam = "INTEGER REFERENCES teams(team_id)"
dSpecs = {
    "awards": (["award", "year", "league", "result", "player", "ballplayer_id", "points", "points_possible", "first_place_votes", "position", "code"],
               ["award", "year", "player"], ["code", "award", "year", "league", "result"]),
    "ballplayers": (["name", "given_name", "born", "birthplace", "died", "deathplace", "bats", "throws", "height_inches", "weight_pounds",
                     "debut", "final_game", "hall_of_fame", "code"], ["name"], ["name", "code"]),
    "colleges": (["name", "city", "state", "country", "code"], ["name"], ["name", "code"]),
    "fielders": (["player", "year", "team", "position", "games", "starts", "innings", "putouts", "assists", "errors", "double_plays",
                  "fielding_average", "ballplayer_id", "team_id", "stint", "code"], ["player", "year", "position"], ["code", "year", "stint", "position"]),
    "hitters": (["player", "year", "team", "league", "games", "at_bats", "runs", "hits", "doubles", "triples", "home_runs", "runs_batted_in",
                 "stolen_bases", "caught_stealing", "walks", "strikeouts", "intentional_walks", "hit_by_pitch", "sacrifice_hits",
                 "sacrifice_flies", "double_plays", "batting_average", "on_base_percentage", "slugging_percentage", "ballplayer_id", "team_id",
                 "stint", "code"], ["player", "year", "team"], ["code", "year", "stint"]),
    "inductees": (["name", "year", "voted_by", "category", "ballots", "votes_needed", "votes", "inducted", "ballplayer_id", "code"],
                  ["name", "year"], ["code", "year", "voted_by"]),
    "pitchers": (["player", "year", "team", "league", "wins", "losses", "games", "starts", "complete_games", "shutouts", "saves", "innings",
                  "hits", "runs", "earned_runs", "home_runs", "walks", "strikeouts", "earned_run_average", "batters_faced", "ballplayer_id",
                  "team_id", "stint", "code"], ["player", "year", "team"], ["code", "year", "stint"]),
    "rounds": (["year", "round", "winner", "loser", "wins", "losses", "ties", "team_id"], ["year", "round"], ["year", "round"]),
    "skippers": (["manager", "year", "team", "games", "wins", "losses", "finish", "player_manager", "ballplayer_id", "team_id", "order_in_season", "code"],
                 ["manager", "year", "team"], ["code", "year", "order_in_season", "team"]),
    "teams": (["name", "year", "league", "division", "franchise", "finish", "games", "wins", "losses", "division_winner", "wild_card_winner",
               "league_champion", "world_series_champion", "runs", "runs_allowed", "home_runs", "earned_run_average", "attendance", "park", "code"],
              ["name", "year"], ["year", "code"]),
    "venues": (["name", "other_names", "city", "state", "country", "code"], ["name", "city"], ["name", "code"]),
    "wages": (["player", "year", "team", "league", "salary", "ballplayer_id", "code"], ["player", "year"], ["code", "year", "team"]),
}
dIds = {"awards": "award_id", "ballplayers": "ballplayer_id", "colleges": "college_id", "fielders": "fielder_id", "hitters": "hitter_id",
        "inductees": "inductee_id", "pitchers": "pitcher_id", "rounds": "round_id", "skippers": "skipper_id", "teams": "team_id",
        "venues": "venue_id", "wages": "wage_id"}
lsIntegers = ["assists", "at_bats", "attendance", "ballots", "batters_faced", "caught_stealing", "complete_games", "double_plays", "doubles",
              "earned_runs", "errors", "first_place_votes", "games", "hall_of_fame", "height_inches", "hit_by_pitch", "hits", "home_runs",
              "intentional_walks", "losses", "order_in_season", "putouts", "runs", "runs_allowed", "runs_batted_in", "sacrifice_flies",
              "sacrifice_hits", "salary", "saves", "shutouts", "starts", "stint", "stolen_bases", "strikeouts", "ties", "triples", "votes",
              "votes_needed", "walks", "weight_pounds", "wins", "year", "finish"]
lsReals = ["batting_average", "earned_run_average", "fielding_average", "innings", "on_base_percentage", "points", "points_possible", "slugging_percentage"]
lsDates = ["born", "debut", "died", "final_game"]
dTypes = dict([(s, "INTEGER") for s in lsIntegers] + [(s, "REAL") for s in lsReals] + [(s, "TEXTDATE") for s in lsDates])
dTypes.update({"ballplayer_id": sPlayer, "team_id": sTeam})
for _lsFields, _lsLook, _lsPrime in dSpecs.values():
    for _sField in _lsFields: dTypes.setdefault(_sField, "TEXTLINE")
dTypes["other_names"] = "TEXTMEMO"

dLeagues = {"AL": "American League", "NL": "National League", "AA": "American Association", "UA": "Union Association",
            "PL": "Players' League", "FL": "Federal League", "NA": "National Association", "NNL": "Negro National League",
            "NN2": "Negro National League (1933-1948)", "ECL": "Eastern Colored League", "ANL": "American Negro League",
            "EWL": "East-West League", "NSL": "Negro Southern League", "NAL": "Negro American League", "ML": "Major League"}
dPositions = {"P": "pitcher", "C": "catcher", "1B": "first base", "2B": "second base", "3B": "third base", "SS": "shortstop",
              "LF": "left field", "CF": "center field", "RF": "right field", "OF": "outfield", "DH": "designated hitter"}
dHands = {"R": "right", "L": "left", "B": "both", "S": "both"}
dKinds = {
    "attended": "The player attended this college; the link's notes give the years.",
    "played_at": "The team played home games at this ballpark that season; the link's notes give the dates and games.",
}

dDescriptions = {
    ("*", ""): ("Major League Baseball from 1871 on, with the Negro Leagues: every player, team season, batting, pitching and fielding "
                "line, manager, award, Hall of Fame ballot, postseason series, salary, college and ballpark, from the Lahman Baseball "
                "Database. Start in ballplayers; the question mark reads a player's career, and Enter lists his seasons."),
    ("awards", ""): "Each award a player won, each vote he received for one, and each All-Star selection. Control+F2 on award lists the awards.",
    ("ballplayers", ""): ("Every player, manager and Hall of Famer. The question mark reads his life and career totals; Enter lists his "
                          "batting, pitching and fielding seasons, awards and ballots."),
    ("colleges", ""): "The colleges players attended. Enter lists the players who went there.",
    ("fielders", ""): "A player's season at one position for one team: games, putouts, assists, errors and his fielding average.",
    ("hitters", ""): "A player's batting season for one team, with his batting average, on-base and slugging percentages worked out.",
    ("inductees", ""): "Every Hall of Fame ballot a person appeared on, and whether that ballot inducted him.",
    ("pitchers", ""): "A player's pitching season for one team: wins, losses, saves, innings, strikeouts and earned run average.",
    ("rounds", ""): "Every postseason series: the World Series, the league championships and earlier rounds, with who won and by how much.",
    ("skippers", ""): "A manager's season with one team: games, wins, losses and where the team finished.",
    ("teams", ""): "A team's season: its league and division, record, finish, titles, runs, attendance and home ballpark.",
    ("venues", ""): "The ballparks. Enter lists the team seasons played there.",
    ("wages", ""): "A player's salary for a season, from 1985 on.",
    ("awards", "award"): "The award, such as Most Valuable Player, or All-Star Game.",
    ("awards", "result"): "Won, the award was his; votes, he received votes but did not win; selected, he was named an All-Star.",
    ("awards", "points"): "Points he received in the vote.",
    ("awards", "points_possible"): "The most points anyone could receive in that vote.",
    ("awards", "first_place_votes"): "First-place votes he received.",
    ("awards", "position"): "For an All-Star, the position he started at, if he started.",
    ("ballplayers", "name"): "His name as commonly known, first and last.",
    ("ballplayers", "given_name"): "His full given name.",
    ("ballplayers", "hall_of_fame"): "The year the Hall of Fame inducted him, if it has.",
    ("ballplayers", "code"): "The Lahman database's code for him, as in ruthba01; Baseball-Reference uses the same.",
    ("ballplayers", "bats"): "The side he batted from: right, left or both.",
    ("ballplayers", "throws"): "The hand he threw with.",
    ("fielders", "innings"): "Innings in the field, from the outs he was on the field for.",
    ("fielders", "fielding_average"): "Putouts and assists divided by chances, to three places.",
    ("hitters", "batting_average"): "Hits divided by at bats, to three places.",
    ("hitters", "on_base_percentage"): "Times on base divided by plate appearances, as Major League Baseball works it out.",
    ("hitters", "slugging_percentage"): "Total bases divided by at bats.",
    ("hitters", "stint"): "Which of his teams that season this was: 1 for the first.",
    ("pitchers", "innings"): "Innings pitched, from the outs he recorded; 6.333 is six and a third.",
    ("pitchers", "earned_run_average"): "Earned runs per nine innings.",
    ("rounds", "round"): "The round, such as World Series or ALCS.",
    ("rounds", "wins"): "Games the winner won.",
    ("rounds", "losses"): "Games the winner lost.",
    ("skippers", "player_manager"): "Yes when he played for the team he managed that season.",
    ("teams", "finish"): "Where the team finished in its league or division.",
    ("teams", "park"): "The team's home ballpark that season, as named then.",
    ("wages", "salary"): "His salary that season, in dollars of the day.",
}

# HOW THE DATABASE OPENS (written beside it, and packed into it by kbCore.finish).
dCompanions = {
    "MLB.inix": """; MLB.inix -- how this database opens, and how each table is heard.
;
; MLB. Major League Baseball from 1871 on, with the Negro Leagues, from the Lahman Baseball Database. The window opens on
; ballplayers, by name. The question mark reads a player's life and career; Enter lists his seasons, awards and ballots,
; and Backspace comes back. Control+K finds a player by any words in his name, birthplace or career.
;
; scripts\\makeMLB in DbDo's development folder builds this database and writes this file.

[Database]
; A REFERENCE DATABASE: rebuilt from the Lahman files, so the copy DbDo opens follows each newer build.
FollowTemplate = yes

InitialTable = ballplayers

; FOUR TO A ROW (17 December 2026, the template audit): a row is heard, and four fields is the ceiling, so each table
; keeps the fields a fan asks for first -- a hitter's home runs and average, a pitcher's wins and earned run average.
; The rest, team and games among them, are one keystroke away in the record (Enter), and Choose Columns adds them back.

[Table:ballplayers]

SelectFields = name, birthplace, debut
OrderFields = name

[Table:hitters]

SelectFields = player, year, home_runs, batting_average
OrderFields = player, year, stint

[Table:pitchers]

SelectFields = player, year, wins, earned_run_average
OrderFields = player, year, stint

[Table:fielders]

SelectFields = player, year, position, fielding_average
OrderFields = player, year, stint

[Table:teams]

SelectFields = name, year, wins, losses
OrderFields = year DESC, name

[Table:awards]

SelectFields = award, year, player, result
OrderFields = award, year DESC

[Table:rounds]

SelectFields = year, round, winner, loser
OrderFields = year DESC, round
""",
}


def keyOf(sName):
    return re.sub(r"[^a-z0-9]", "", (sName or "").lower())


def fetchBytes(sUrl, oKb):
    for iTry in range(1, 4):
        try:
            oKb.heartbeat("Downloading %s ..." % sUrl.rsplit("/", 1)[-1], True)
            oRequest = urllib.request.Request(sUrl, headers={"User-Agent": sAgent})
            with urllib.request.urlopen(oRequest, timeout=iTimeout) as oAnswer:
                bData = oAnswer.read()
                oKb.log("GET %s -- %d bytes, %s, final address %s" % (sUrl, len(bData), oAnswer.headers.get("Content-Type", ""), oAnswer.geturl()))
                return bData
        except Exception as oError:
            oKb.log("GET %s -- try %d: %s" % (sUrl, iTry, oError))
            if "404" in str(oError) or "403" in str(oError): break
            time.sleep(3 * iTry)
    return None


def fresh(sPath):
    return os.path.isfile(sPath) and (time.time() - os.path.getmtime(sPath)) < iRefreshDays * 86400


def boxPageItems(sPage):
    """[(kind, id, name)] of the items one Box share page names."""
    lItems = re.findall(r'"typedID"\s*:\s*"([fd])_(\d+)"[^{}]*?"name"\s*:\s*"([^"]+)"', sPage)
    lItems += [(t[1], t[2], t[0]) for t in re.findall(r'"name"\s*:\s*"([^"]+)"[^{}]*?"typedID"\s*:\s*"([fd])_(\d+)"', sPage)]
    return lItems


def boxItems(sUrl, oKb, iDepth=0):
    """[(name, file id)] of the files a Box share lists, on every page of it, reading one level of folders too.
    EVERY PAGE (13 December 2026). The first build with Box found 20 CSV files and a folder: AllstarFull, AwardsPlayers
    and AwardsSharePlayers were missing, so MLB had no awards. Box shows a shared folder 20 items to a page, so the
    rest are on ?page=2 and after; pages are read until one adds nothing new (or pageCount, when the page gives it)."""
    lItems, setSeen, iPages = [], set(), 1
    for iPage in range(1, 21):
        bPage = fetchBytes(sUrl if iPage == 1 else sUrl + ("&" if "?" in sUrl else "?") + "page=%d" % iPage, oKb)
        if not bPage: break
        sPage = bPage.decode("utf-8", "replace")
        if iPage == 1:
            mCount = re.search(r'"pageCount"\s*:\s*(\d+)', sPage)
            iPages = int(mCount.group(1)) if mCount else 0
            oKb.log("BOX %s: pageCount %s" % (sUrl, iPages or "not given"))
        lNew = [t for t in boxPageItems(sPage) if (t[0], t[1]) not in setSeen]
        if iPage == 1 and not lNew:
            # A single shared file names itself with itemID and itemName.
            mId, mName = re.search(r'"itemID"\s*:\s*"?(\d+)', sPage), re.search(r'"itemName"\s*:\s*"([^"]+)"', sPage)
            if mId: lNew = [("f", mId.group(1), mName.group(1) if mName else "lahman.zip")]
            else:
                iAt = max(sPage.find("typedID"), sPage.find("itemID"), 0)
                oKb.log("BOX page shows no items; near the first id it reads %r" % sPage[iAt:iAt + 400])
        oKb.log("BOX %s page %d: %d bytes, %d new items: %s" % (sUrl, iPage, len(bPage), len(lNew), ", ".join("%s_%s %s" % t for t in lNew)))
        if not lNew: break
        for t in lNew: setSeen.add((t[0], t[1]))
        lItems += lNew
        if iPages and iPage >= iPages: break
    lFiles = []
    for sKind, sId, sName in lItems:
        if sKind == "f": lFiles.append((sName, sId))
        elif iDepth == 0: lFiles += [t for t in boxItems("%s/s/%s/folder/%s" % (sBoxHost, sBoxShare, sId), oKb, 1) if t[1] not in set(x[1] for x in lFiles)]
    return lFiles


def fromBox(oKb):
    """{file name: bytes} from SABR's Box share: its CSV files, or the CSV files inside a zip it holds."""
    dGot = {}
    setWanted = set(s.lower() for s in lsFiles)
    for sName, sId in boxItems("%s/s/%s" % (sBoxHost, sBoxShare), oKb):
        sLower = os.path.basename(sName).lower()
        if sLower.startswith("readme") and sLower.endswith(".txt"):
            bReadme = fetchBytes("%s/index.php?rm=box_download_shared_file&shared_name=%s&file_id=f_%s" % (sBoxHost, sBoxShare, sId), oKb)
            if bReadme: oKb.log("README %s:\n%s" % (sName, bReadme.decode("utf-8", "replace")[:6000]))
            continue
        if sLower in dGot or sLower in set(s.lower() for s in dGot): continue
        if not (sLower in setWanted or sLower.endswith(".zip")): continue
        bData = fetchBytes("%s/index.php?rm=box_download_shared_file&shared_name=%s&file_id=f_%s" % (sBoxHost, sBoxShare, sId), oKb)
        if not bData: continue
        if bData[:2] == b"PK":
            try:
                with zipfile.ZipFile(io.BytesIO(bData)) as oZip:
                    dInZip = dict((os.path.basename(s).lower(), s) for s in oZip.namelist() if s.lower().endswith(".csv"))
                    oKb.log("ZIP %s holds %d CSV files: %s" % (sName, len(dInZip), ", ".join(sorted(dInZip))))
                    for sFile in lsFiles:
                        if sFile.lower() in dInZip: dGot[sFile] = oZip.read(dInZip[sFile.lower()])
            except zipfile.BadZipFile as oError:
                oKb.log("ZIP %s could not be opened: %s" % (sName, oError))
        elif looksCsv(bData):
            dGot[[s for s in lsFiles if s.lower() == sLower][0]] = bData
        else:
            oKb.log("BOX %s was not a CSV or zip; it began %r" % (sName, bData[:200]))
    return dGot


def looksCsv(bData):
    return bool(bData) and b"," in bData[:400] and bData.lstrip()[:1] != b"<"


def lastSeason(dGot):
    """The latest season in a set of files, from Teams.csv, or 0."""
    lYears = [num(get(d, "yearid")) for d in rowsOf(dGot, "Teams.csv")]
    return max([i for i in lYears if i] or [0])


def fromMirror(sRepo, oKb):
    """{file name: bytes} from one GitHub copy of the Databank, on whichever of master or main has People.csv."""
    for sBranch in ("master", "main"):
        bPeople = fetchBytes(sMirrorUrl % (sRepo, sBranch, "People.csv"), oKb)
        if not looksCsv(bPeople): continue
        dGot = {"People.csv": bPeople}
        for sName in lsFiles:
            if sName in dGot: continue
            bCsv = fetchBytes(sMirrorUrl % (sRepo, sBranch, sName), oKb)
            if looksCsv(bCsv): dGot[sName] = bCsv
            elif bCsv: oKb.log("CSV %s from %s was not a CSV; it began %r" % (sName, sRepo, bCsv[:200]))
        return dGot
    return {}


def gather(bOffline, oKb):
    """{file name: bytes} for every table, from the cache, SABR's Box share or a copy of the Databank, and {file name:
    where from}. One source gives every table it has, so seasons are not mixed; another fills only a table it lacks."""
    os.makedirs(sCache, exist_ok=True)
    dFiles, dFrom = {}, {}
    bNeedFetch = not bOffline and not all(fresh(os.path.join(sCache, s)) for s in lsFiles)
    if bNeedFetch:
        lCandidates = []
        dBox = fromBox(oKb)
        lCandidates.append(("SABR's Lahman release", dBox))
        if len(rowsOf(dBox, "People.csv")) < iMinPeople or len(dBox) < len(lsFiles):
            for sRepo in lsMirrors: lCandidates.append(("the Baseball Databank copy at github.com/" + sRepo, fromMirror(sRepo, oKb)))
        for sWhere, dGot in lCandidates:
            oKb.log("CANDIDATE %s: %d of %d tables, %d people, last season %d" % (sWhere, len(dGot), len(lsFiles), len(rowsOf(dGot, "People.csv")), lastSeason(dGot)))
        lGood = [t for t in lCandidates if len(rowsOf(t[1], "People.csv")) >= iMinPeople]
        # SABR's own release first when it is whole; otherwise the copy with the latest season and the most tables.
        lGood.sort(key=lambda t: (t[0].startswith("SABR") and len(t[1]) == len(lsFiles), lastSeason(t[1]), len(t[1])), reverse=True)
        for sWhere, dGot in lGood:
            for sName, bData in dGot.items():
                if sName in dFrom: continue
                open(os.path.join(sCache, sName), "wb").write(bData)
                dFrom[sName] = sWhere
        if lGood: oKb.log("CHOSEN %s, last season %d" % (lGood[0][0], lastSeason(lGood[0][1])))
        # A TABLE FROM AN OLDER SOURCE IS SAID PLAINLY (13 December 2026): the first Box build took AllstarFull from a
        # copy that ends in 2022 beside SABR's 2025, so the All-Star list stopped three seasons early, unremarked.
        if lGood:
            iChosen = lastSeason(lGood[0][1])
            for sWhere, dGot in lGood[1:]:
                iOlder = lastSeason(dGot)
                for sName in sorted(s for s in dFrom if dFrom[s] == sWhere):
                    if iOlder < iChosen: oKb.log("OLDER %s came from %s, which ends in %d, not %d; it is the only source that had it" % (sName, sWhere, iOlder, iChosen))
    for sName in lsFiles:
        sPath = os.path.join(sCache, sName)
        if os.path.isfile(sPath):
            dFiles[sName] = open(sPath, "rb").read()
            dFrom.setdefault(sName, "the cache, from an earlier build")
    for sName in lsFiles: oKb.log("SOURCE %s: %s" % (sName, ("%s, %d bytes" % (dFrom[sName], len(dFiles[sName]))) if sName in dFiles else "MISSING"))
    oKb.lsSources = [os.path.join(sCache, s) for s in lsFiles if os.path.isfile(os.path.join(sCache, s))]
    return dFiles, dFrom


def rowsOf(dFiles, sName):
    """A CSV's rows as dictionaries keyed by keyOf(column), so 2B and X2B, park.key and parkkey are one name."""
    bData = dFiles.get(sName)
    if not bData: return []
    try: sText = bData.decode("utf-8-sig")
    except UnicodeDecodeError: sText = bData.decode("cp1252")
    oReader = csv.reader(io.StringIO(sText))
    lsHeader = [keyOf(s) for s in next(oReader, [])]
    return [dict(zip(lsHeader, lRow)) for lRow in oReader if lRow]


def get(dRow, *lsNames):
    for sName in lsNames:
        sValue = dRow.get(keyOf(sName))
        if sValue not in (None, "", "NA", "NULL"): return sValue.strip()
    return ""


def num(sValue):
    try: return int(float(sValue))
    except (TypeError, ValueError): return None


def real(sValue):
    try: return float(sValue)
    except (TypeError, ValueError): return None


def dateOf(sYear, sMonth, sDay):
    iYear, iMonth, iDay = num(sYear), num(sMonth), num(sDay)
    if not iYear: return None
    if not iMonth: return "%04d" % iYear
    if not iDay: return "%04d-%02d" % (iYear, iMonth)
    return "%04d-%02d-%02d" % (iYear, iMonth, iDay)


def ratio(nTop, nBottom, iPlaces=3):
    return round(nTop / float(nBottom), iPlaces) if nBottom else None


dTwins = {}
fnLog = print


def insert(oDb, sTable, dValues):
    """A record, answered as (id, prime). A second record with the same prime is left out and counted (TWIN in the log):
    the source holds a few, such as a ballot listed twice, and one must not stop the build."""
    dValues = dict((k, v) for k, v in dValues.items() if v not in (None, ""))
    sId = dIds[sTable]
    try:
        return oDb.execute('INSERT INTO "%s" (%s) VALUES (%s) RETURNING "%s", prime' % (sTable, ", ".join('"%s"' % k for k in dValues),
                           ", ".join("?" for k in dValues), sId), list(dValues.values())).fetchone()
    except sqlite3.IntegrityError as oError:
        dTwins[sTable] = dTwins.get(sTable, 0) + 1
        if dTwins[sTable] <= 5: fnLog("TWIN %s: %s (%s)" % (sTable, dict((k, dValues[k]) for k in dSpecs[sTable][2] if k in dValues), oError))
        return (None, None)


def place(*lsParts):
    return ", ".join(s for s in lsParts if s)


def build(oKb, bOffline):
    global fnLog
    fnLog = oKb.log
    dFiles, dFrom = gather(bOffline, oKb)
    lPeople = rowsOf(dFiles, "People.csv")
    if len(lPeople) < iMinPeople:
        raise ValueError("People.csv has %d people, fewer than %d; the download did not work, and the log says why" % (len(lPeople), iMinPeople))
    oDb = oKb.newDatabase()
    for sTable, (lsFields, lsLook, lsPrime) in dSpecs.items():
        oKb.table(oDb, sTable, dIds[sTable], lsFields, lsLook, lsPrime, dTypes,
                  [s for s in ("ballplayer_id", "team_id", "year") if s in lsFields])

    # Team seasons first: every line links to one. Franchise names by their code.
    dFranchises = dict((get(d, "franchID"), get(d, "franchName")) for d in rowsOf(dFiles, "TeamsFranchises.csv"))
    dTeams = {}
    lTeams = rowsOf(dFiles, "Teams.csv")
    oKb.say("Team seasons: %s." % "{:,}".format(len(lTeams)))
    for d in lTeams:
        sYear, sCode = get(d, "yearID"), get(d, "teamID")
        sLeague = get(d, "lgID")
        dValues = {"name": get(d, "name"), "year": num(sYear), "league": dLeagues.get(sLeague, sLeague), "division": get(d, "divID"),
                   "franchise": dFranchises.get(get(d, "franchID"), get(d, "franchID")), "finish": num(get(d, "Rank")), "games": num(get(d, "G")),
                   "wins": num(get(d, "W")), "losses": num(get(d, "L")), "division_winner": {"Y": "yes", "N": "no"}.get(get(d, "DivWin"), ""),
                   "wild_card_winner": {"Y": "yes", "N": "no"}.get(get(d, "WCWin"), ""), "league_champion": {"Y": "yes", "N": "no"}.get(get(d, "LgWin"), ""),
                   "world_series_champion": {"Y": "yes", "N": "no"}.get(get(d, "WSWin"), ""), "runs": num(get(d, "R")),
                   "runs_allowed": num(get(d, "RA")), "home_runs": num(get(d, "HR")), "earned_run_average": real(get(d, "ERA")),
                   "attendance": num(get(d, "attendance")), "park": get(d, "park"), "code": sCode}
        sBbref = get(d, "teamIDBR")
        if sBbref and sYear: dValues["url"] = "https://www.baseball-reference.com/teams/%s/%s.shtml" % (sBbref, sYear)
        dValues["tags"] = "\n".join(s for s in (dValues["league"], dValues["franchise"]) if s)
        if dValues["world_series_champion"] == "yes": dValues["tags"] += "\nWorld Series champion"
        iId, sPrime = insert(oDb, "teams", dValues)
        if iId: dTeams[(sYear, sCode)] = (iId, sPrime, dValues["name"])

    # Players, with their careers summed from the season files read first.
    lBatting, lPitching, lFielding = rowsOf(dFiles, "Batting.csv"), rowsOf(dFiles, "Pitching.csv"), rowsOf(dFiles, "Fielding.csv")
    dCareer = {}
    def career(sCode):
        return dCareer.setdefault(sCode, {"years": set(), "teams": [], "ab": 0, "h": 0, "hr": 0, "rbi": 0, "sb": 0, "w": 0, "l": 0, "sv": 0,
                                          "so": 0, "outs": 0, "er": 0, "pos": {}})
    for d in lBatting:
        dC = career(get(d, "playerID"))
        dC["years"].add(num(get(d, "yearID")))
        sTeamName = dTeams.get((get(d, "yearID"), get(d, "teamID")), (0, "", get(d, "teamID")))[2]
        if sTeamName and sTeamName not in dC["teams"]: dC["teams"].append(sTeamName)
        for sKey, sCol in (("ab", "AB"), ("h", "H"), ("hr", "HR"), ("rbi", "RBI"), ("sb", "SB")): dC[sKey] += num(get(d, sCol)) or 0
    for d in lPitching:
        dC = career(get(d, "playerID"))
        dC["years"].add(num(get(d, "yearID")))
        for sKey, sCol in (("w", "W"), ("l", "L"), ("sv", "SV"), ("so", "SO"), ("outs", "IPouts"), ("er", "ER")): dC[sKey] += num(get(d, sCol)) or 0
    for d in lFielding:
        dC = career(get(d, "playerID"))
        sPos = get(d, "POS")
        dC["pos"][sPos] = dC["pos"].get(sPos, 0) + (num(get(d, "G")) or 0)
    dHall = {}
    for d in rowsOf(dFiles, "HallOfFame.csv"):
        if get(d, "inducted") == "Y": dHall.setdefault(get(d, "playerID"), num(get(d, "yearID")))

    oKb.say("Players: %s." % "{:,}".format(len(lPeople)))
    dPlayers = {}
    for iRow, d in enumerate(lPeople, 1):
        sCode = get(d, "playerID")
        sName = " ".join(s for s in (get(d, "nameFirst"), get(d, "nameLast")) if s) or sCode
        sBorn = dateOf(get(d, "birthYear"), get(d, "birthMonth"), get(d, "birthDay"))
        sDied = dateOf(get(d, "deathYear"), get(d, "deathMonth"), get(d, "deathDay"))
        sBirthplace = place(get(d, "birthCity"), get(d, "birthState"), get(d, "birthCountry"))
        sDeathplace = place(get(d, "deathCity"), get(d, "deathState"), get(d, "deathCountry"))
        dC = dCareer.get(sCode)
        lsNotes = []
        sLife = "%s%s" % (sName, (" (%s)" % get(d, "nameGiven")) if get(d, "nameGiven") and get(d, "nameGiven") != sName else "")
        if sBorn: sLife += ", born %s%s" % (sBorn, (" in " + sBirthplace) if sBirthplace else "")
        if sDied: sLife += "; died %s%s" % (sDied, (" in " + sDeathplace) if sDeathplace else "")
        lsNotes.append(sLife + ".")
        lsBody = []
        if get(d, "bats") or get(d, "throws"):
            lsBody.append("He batted %s and threw %s." % (dHands.get(get(d, "bats"), "unknown"), dHands.get(get(d, "throws"), "unknown")))
        if num(get(d, "height")) and num(get(d, "weight")):
            lsBody.append("He stood %d feet %d inches and weighed %d pounds." % (num(get(d, "height")) // 12, num(get(d, "height")) % 12, num(get(d, "weight"))))
        if dC and dC["years"] - {None}:
            lYears = sorted(dC["years"] - {None})
            lsBody.append("He played %s, for %s." % (("in %d" % lYears[0]) if lYears[0] == lYears[-1] else ("from %d to %d" % (lYears[0], lYears[-1])),
                          ", ".join(dC["teams"][:8]) + (" and others" if len(dC["teams"]) > 8 else "")))
            if dC["ab"]:
                # A BATTING AVERAGE IS SAID AS BASEBALL SAYS IT: .342, not 0.342.
                lsBody.append("As a batter: %s hits in %s at bats, a %s average, %s home runs, %s runs batted in and %s stolen bases." % (
                    "{:,}".format(dC["h"]), "{:,}".format(dC["ab"]), ("%.3f" % (dC["h"] / float(dC["ab"]))).lstrip("0"), "{:,}".format(dC["hr"]), "{:,}".format(dC["rbi"]), "{:,}".format(dC["sb"])))
            if dC["outs"]:
                lsBody.append("As a pitcher: %d wins and %d losses, %d saves, %s strikeouts in %s innings, a %.2f earned run average." % (
                    dC["w"], dC["l"], dC["sv"], "{:,}".format(dC["so"]), "{:,.1f}".format(dC["outs"] / 3.0), dC["er"] * 27.0 / dC["outs"]))
            if dC["pos"]:
                sMost = max(dC["pos"].items(), key=lambda t: t[1])[0]
                lsBody.append("His position was mostly %s." % dPositions.get(sMost, sMost))
        if sCode in dHall: lsBody.append("The Hall of Fame inducted him in %d." % dHall[sCode])
        if lsBody: lsNotes += ["", " ".join(lsBody)]
        sBbref = get(d, "bbrefID") or sCode
        dValues = {"name": sName, "given_name": get(d, "nameGiven"), "born": sBorn, "birthplace": sBirthplace, "died": sDied, "deathplace": sDeathplace,
                   "bats": dHands.get(get(d, "bats"), ""), "throws": dHands.get(get(d, "throws"), ""), "height_inches": num(get(d, "height")),
                   "weight_pounds": num(get(d, "weight")), "debut": (get(d, "debut") or "")[:10], "final_game": (get(d, "finalGame") or "")[:10],
                   "hall_of_fame": dHall.get(sCode), "code": sCode, "notes": "\n".join(lsNotes),
                   "url": "https://www.baseball-reference.com/players/%s/%s.shtml" % (sBbref[:1], sBbref) if sBbref else "",
                   "tags": "\n".join(s for s in ([dPositions.get(max(dC["pos"].items(), key=lambda t: t[1])[0], "")] if dC and dC["pos"] else []) +
                                     (["Hall of Fame"] if sCode in dHall else []) + [get(d, "birthCountry")] if s)}
        iId, sPrime = insert(oDb, "ballplayers", dValues)
        if iId: dPlayers[sCode] = (iId, sName)
        oKb.heartbeat("Players: %d of %d" % (iRow, len(lPeople)))

    def player(sCode):
        return dPlayers.get(sCode, (None, sCode))

    def team(sYear, sCode):
        return dTeams.get((sYear, sCode), (None, "", sCode))

    oKb.say("Batting lines: %s." % "{:,}".format(len(lBatting)))
    for iRow, d in enumerate(lBatting, 1):
        sCode, sYear = get(d, "playerID"), get(d, "yearID")
        iAb, iH, iBb, iHbp, iSf = (num(get(d, s)) or 0 for s in ("AB", "H", "BB", "HBP", "SF"))
        i2, i3, iHr = (num(get(d, s)) or 0 for s in ("2B", "3B", "HR"))
        iPlayer, sName = player(sCode)
        iTeam, sTeamPrime, sTeamName = team(sYear, get(d, "teamID"))
        insert(oDb, "hitters", {"player": sName, "year": num(sYear), "team": sTeamName, "league": dLeagues.get(get(d, "lgID"), get(d, "lgID")),
                                "games": num(get(d, "G")), "at_bats": num(get(d, "AB")), "runs": num(get(d, "R")), "hits": num(get(d, "H")),
                                "doubles": num(get(d, "2B")), "triples": num(get(d, "3B")), "home_runs": num(get(d, "HR")), "runs_batted_in": num(get(d, "RBI")),
                                "stolen_bases": num(get(d, "SB")), "caught_stealing": num(get(d, "CS")), "walks": num(get(d, "BB")),
                                "strikeouts": num(get(d, "SO")), "intentional_walks": num(get(d, "IBB")), "hit_by_pitch": num(get(d, "HBP")),
                                "sacrifice_hits": num(get(d, "SH")), "sacrifice_flies": num(get(d, "SF")), "double_plays": num(get(d, "GIDP")),
                                "batting_average": ratio(iH, iAb), "on_base_percentage": ratio(iH + iBb + iHbp, iAb + iBb + iHbp + iSf),
                                "slugging_percentage": ratio(iH + i2 + 2 * i3 + 3 * iHr, iAb), "ballplayer_id": iPlayer, "team_id": iTeam,
                                "stint": num(get(d, "stint")) or 1, "code": sCode})
        oKb.heartbeat("Batting lines: %d of %d" % (iRow, len(lBatting)))

    oKb.say("Pitching lines: %s." % "{:,}".format(len(lPitching)))
    for iRow, d in enumerate(lPitching, 1):
        sCode, sYear = get(d, "playerID"), get(d, "yearID")
        iOuts, iEr = num(get(d, "IPouts")) or 0, num(get(d, "ER")) or 0
        iPlayer, sName = player(sCode)
        iTeam, sTeamPrime, sTeamName = team(sYear, get(d, "teamID"))
        insert(oDb, "pitchers", {"player": sName, "year": num(sYear), "team": sTeamName, "league": dLeagues.get(get(d, "lgID"), get(d, "lgID")),
                                 "wins": num(get(d, "W")), "losses": num(get(d, "L")), "games": num(get(d, "G")), "starts": num(get(d, "GS")),
                                 "complete_games": num(get(d, "CG")), "shutouts": num(get(d, "SHO")), "saves": num(get(d, "SV")),
                                 "innings": round(iOuts / 3.0, 3) if iOuts else None, "hits": num(get(d, "H")), "runs": num(get(d, "R")),
                                 "earned_runs": num(get(d, "ER")), "home_runs": num(get(d, "HR")), "walks": num(get(d, "BB")),
                                 "strikeouts": num(get(d, "SO")), "earned_run_average": ratio(iEr * 27.0, iOuts, 2) if iOuts else real(get(d, "ERA")),
                                 "batters_faced": num(get(d, "BFP")), "ballplayer_id": iPlayer, "team_id": iTeam, "stint": num(get(d, "stint")) or 1, "code": sCode})
        oKb.heartbeat("Pitching lines: %d of %d" % (iRow, len(lPitching)))

    oKb.say("Fielding lines: %s." % "{:,}".format(len(lFielding)))
    for iRow, d in enumerate(lFielding, 1):
        sCode, sYear = get(d, "playerID"), get(d, "yearID")
        iPo, iA, iE = (num(get(d, s)) or 0 for s in ("PO", "A", "E"))
        iPlayer, sName = player(sCode)
        iTeam, sTeamPrime, sTeamName = team(sYear, get(d, "teamID"))
        iInnOuts = num(get(d, "InnOuts"))
        insert(oDb, "fielders", {"player": sName, "year": num(sYear), "team": sTeamName, "position": dPositions.get(get(d, "POS"), get(d, "POS")),
                                 "games": num(get(d, "G")), "starts": num(get(d, "GS")), "innings": round(iInnOuts / 3.0, 3) if iInnOuts else None,
                                 "putouts": num(get(d, "PO")), "assists": num(get(d, "A")), "errors": num(get(d, "E")), "double_plays": num(get(d, "DP")),
                                 "fielding_average": ratio(iPo + iA, iPo + iA + iE), "ballplayer_id": iPlayer, "team_id": iTeam,
                                 "stint": num(get(d, "stint")) or 1, "code": sCode})
        oKb.heartbeat("Fielding lines: %d of %d" % (iRow, len(lFielding)))

    for d in rowsOf(dFiles, "Managers.csv"):
        sCode, sYear = get(d, "playerID"), get(d, "yearID")
        iPlayer, sName = player(sCode)
        iTeam, sTeamPrime, sTeamName = team(sYear, get(d, "teamID"))
        insert(oDb, "skippers", {"manager": sName, "year": num(sYear), "team": sTeamName, "games": num(get(d, "G")), "wins": num(get(d, "W")),
                                 "losses": num(get(d, "L")), "finish": num(get(d, "rank")), "player_manager": {"Y": "yes", "N": "no"}.get(get(d, "plyrMgr"), ""),
                                 "ballplayer_id": iPlayer, "team_id": iTeam, "order_in_season": num(get(d, "inseason")) or 1, "code": sCode})

    # Awards: won, votes received, and All-Star selections, one table.
    setWon = set()
    for d in rowsOf(dFiles, "AwardsPlayers.csv"):
        sCode = get(d, "playerID")
        iPlayer, sName = player(sCode)
        setWon.add((sCode, get(d, "awardID"), get(d, "yearID"), get(d, "lgID")))
        insert(oDb, "awards", {"award": get(d, "awardID"), "year": num(get(d, "yearID")), "league": dLeagues.get(get(d, "lgID"), get(d, "lgID")),
                               "result": "won (tie)" if get(d, "tie") == "Y" else "won", "player": sName, "ballplayer_id": iPlayer, "code": sCode,
                               "notes": get(d, "notes")})
    for d in rowsOf(dFiles, "AwardsSharePlayers.csv"):
        sCode = get(d, "playerID")
        if (sCode, get(d, "awardID"), get(d, "yearID"), get(d, "lgID")) in setWon: continue
        iPlayer, sName = player(sCode)
        insert(oDb, "awards", {"award": get(d, "awardID"), "year": num(get(d, "yearID")), "league": dLeagues.get(get(d, "lgID"), get(d, "lgID")),
                               "result": "votes", "player": sName, "ballplayer_id": iPlayer, "points": real(get(d, "pointsWon")),
                               "points_possible": real(get(d, "pointsMax")), "first_place_votes": num(get(d, "votesFirst")), "code": sCode})
    setStars = set()
    for d in rowsOf(dFiles, "AllstarFull.csv"):
        sCode, sYear = get(d, "playerID"), get(d, "yearID")
        sGame = get(d, "gameNum")
        sResult = "selected" + ((" (game %s)" % sGame) if sGame and sGame != "0" else "")
        if (sCode, sYear, sResult) in setStars: continue
        setStars.add((sCode, sYear, sResult))
        iPlayer, sName = player(sCode)
        sPos = get(d, "startingPos")
        insert(oDb, "awards", {"award": "All-Star Game", "year": num(sYear), "league": dLeagues.get(get(d, "lgID"), get(d, "lgID")), "result": sResult,
                               "player": sName, "ballplayer_id": iPlayer, "code": sCode,
                               "position": {"1": "pitcher", "2": "catcher", "3": "first base", "4": "second base", "5": "third base", "6": "shortstop",
                                            "7": "left field", "8": "center field", "9": "right field", "10": "designated hitter"}.get(sPos, "")})

    for d in rowsOf(dFiles, "HallOfFame.csv"):
        sCode = get(d, "playerID")
        iPlayer, sName = player(sCode)
        insert(oDb, "inductees", {"name": sName, "year": num(get(d, "yearID")), "voted_by": get(d, "votedBy"), "category": get(d, "category"),
                                  "ballots": num(get(d, "ballots")), "votes_needed": num(get(d, "needed")), "votes": num(get(d, "votes")),
                                  "inducted": {"Y": "yes", "N": "no"}.get(get(d, "inducted"), ""), "ballplayer_id": iPlayer, "code": sCode,
                                  "notes": get(d, "needed_note")})

    for d in rowsOf(dFiles, "SeriesPost.csv"):
        sYear = get(d, "yearID")
        iWinner, sWinnerPrime, sWinner = team(sYear, get(d, "teamIDwinner"))
        iLoser, sLoserPrime, sLoser = team(sYear, get(d, "teamIDloser"))
        insert(oDb, "rounds", {"year": num(sYear), "round": get(d, "round"), "winner": sWinner, "loser": sLoser, "wins": num(get(d, "wins")),
                               "losses": num(get(d, "losses")), "ties": num(get(d, "ties")), "team_id": iWinner,
                               "notes": "%s beat %s, %s games to %s%s." % (sWinner, sLoser, get(d, "wins") or "?", get(d, "losses") or "?",
                                                                          (", with %s tied" % get(d, "ties")) if num(get(d, "ties")) else "")})

    for d in rowsOf(dFiles, "Salaries.csv"):
        sCode, sYear = get(d, "playerID"), get(d, "yearID")
        iPlayer, sName = player(sCode)
        insert(oDb, "wages", {"player": sName, "year": num(sYear), "team": team(sYear, get(d, "teamID"))[2], "league": dLeagues.get(get(d, "lgID"), get(d, "lgID")),
                              "salary": num(get(d, "salary")), "ballplayer_id": iPlayer, "code": sCode})

    dColleges = {}
    for d in rowsOf(dFiles, "Schools.csv"):
        sCode = get(d, "schoolID")
        iId, sPrime = insert(oDb, "colleges", {"name": get(d, "name_full", "schoolName") or sCode, "city": get(d, "city", "schoolCity"),
                                               "state": get(d, "state", "schoolState"), "country": get(d, "country", "schoolNick"), "code": sCode})
        if sPrime: dColleges[sCode] = sPrime
    dAttended = {}
    for d in rowsOf(dFiles, "CollegePlaying.csv"):
        dAttended.setdefault((get(d, "playerID"), get(d, "schoolID")), []).append(num(get(d, "yearID")))
    dPlayerPrime = dict((sCode, sPrime) for sCode, sPrime in oDb.execute("SELECT code, prime FROM ballplayers"))
    iAttended = 0
    for (sCode, sSchool), lYears in dAttended.items():
        if sCode not in dPlayerPrime or sSchool not in dColleges: continue
        lYears = sorted(y for y in lYears if y)
        oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES ('ballplayers', ?, 'attended', 'colleges', ?, ?)",
                    (dPlayerPrime[sCode], dColleges[sSchool], ("%d to %d" % (lYears[0], lYears[-1]) if lYears and lYears[0] != lYears[-1] else
                                                             (str(lYears[0]) if lYears else ""))))
        iAttended += 1

    dVenues = {}
    for d in rowsOf(dFiles, "Parks.csv"):
        sCode = get(d, "park.key", "parkkey", "parkID")
        iId, sPrime = insert(oDb, "venues", {"name": get(d, "park.name", "parkname") or sCode, "other_names": get(d, "park.alias", "parkalias").replace(";", "\n"),
                                             "city": get(d, "city"), "state": get(d, "state"), "country": get(d, "country"), "code": sCode})
        if sPrime: dVenues[sCode] = sPrime
    iPlayedAt = 0
    for d in rowsOf(dFiles, "HomeGames.csv"):
        sYear, sTeam, sPark = get(d, "year.key", "yearkey"), get(d, "team.key", "teamkey"), get(d, "park.key", "parkkey")
        tTeam = dTeams.get((sYear, sTeam))
        if not tTeam or sPark not in dVenues: continue
        oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES ('teams', ?, 'played_at', 'venues', ?, ?)",
                    (tTeam[1], dVenues[sPark], "%s to %s, %s games" % (get(d, "span.first", "spanfirst"), get(d, "span.last", "spanlast"), get(d, "games") or "?")))
        iPlayedAt += 1
    oKb.log("MAPS attended %d; played_at %d" % (iAttended, iPlayedAt))
    if dTwins: oKb.log("TWINS left out: " + "; ".join("%s %d" % t for t in sorted(dTwins.items())))

    oKb.describe(oDb, dDescriptions)
    for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeMLB', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
    for sTable, sField in (("awards", "award"), ("awards", "result"), ("fielders", "position"), ("rounds", "round"), ("teams", "league")):
        for iOrdinal, (sValue,) in enumerate(oDb.execute('SELECT DISTINCT "%s" FROM "%s" WHERE "%s" IS NOT NULL ORDER BY 1 COLLATE NOCASE' % (sField, sTable, sField)).fetchall(), 1):
            oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal) VALUES ('makeMLB', ?, ?, ?, ?)", (sTable, sField, sValue, iOrdinal))
    iLast = oDb.execute("SELECT max(year) FROM hitters").fetchone()[0] or 0
    lsFrom = sorted(set(dFrom.values()))
    oKb.facts(oDb, {
        "license": "Creative Commons Attribution-ShareAlike 3.0 Unported",
        "licenseUrl": "https://creativecommons.org/licenses/by-sa/3.0/",
        "notice": ("MLB, made for Jamal Mazrui from the Lahman Baseball Database (seasons 1871 to %d), copyright Sean Lahman and SABR, through %s, "
                   "under CC BY-SA 3.0; this database is shared under the same license. Negro Leagues statistics are licensed by the Lahman "
                   "database from Seamheads.com. The ballparks and home games are based on Retrosheet's: the information used here was "
                   "obtained free of charge from and is copyrighted by Retrosheet; interested parties may contact Retrosheet at "
                   "www.retrosheet.org. Career summaries and the averages are worked out by the builder.") % (iLast, " and ".join(lsFrom)),
        "source": "The Lahman Baseball Database (SABR), through " + " and ".join(lsFrom),
        "sourceUrl": sLahmanPage,
    })
    oKb.index(oDb, "ballplayers", "ballplayer_id", ["name", "given_name", "birthplace", "notes", "tags"], "bm25(10.0, 5.0, 2.0, 1.0, 2.0)",
              ["ruth", "\"hall of fame\"", "\"dominican republic\""], ["name", "born"])
    oDb.commit()
    for sName, sText in sorted(dCompanions.items()):
        io.open(os.path.join(oKb.sTemplate, sName), "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    dCounts = dict((s, oDb.execute('SELECT count(*) FROM "%s"' % s).fetchone()[0]) for s in dSpecs)
    oKb.log("COUNTS " + "; ".join("%s %d" % t for t in sorted(dCounts.items())))
    return oKb.finish(oDb, "%s, %s, %s batting, %s pitching and %s fielding lines, seasons to %d" % (
        kbCore.plural(dCounts["ballplayers"], "player"), kbCore.plural(dCounts["teams"], "team season"), "{:,}".format(dCounts["hitters"]),
        "{:,}".format(dCounts["pitchers"]), "{:,}".format(dCounts["fielders"]), iLast))


def due(lsArgs, oKb):
    """Due when this script changed, the database is missing, or the cached files are older than 90 days."""
    if oKb.isDue(): return True
    if "--offline" in lsArgs: return False
    return not all(fresh(os.path.join(sCache, s)) for s in lsFiles)


def main(lsArgs):
    lsArgs = [s.lower() for s in lsArgs]
    lsUnknown = [s for s in lsArgs if s not in ("--due", "--offline")]
    if lsUnknown:
        print("makeMLB does not know %s. It takes --due and --offline." % ", ".join(lsUnknown))
        return 1
    oKb = kbCore.Builder("MLB", "MLB", __file__)
    if "--due" in lsArgs and not due(lsArgs, oKb):
        print("MLB.db is current.")
        return 0
    oKb.startLog()
    try:
        return build(oKb, "--offline" in lsArgs)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("MLB.db was not built: %s" % oError)
        cleanFolder(oKb)
        return 1


def cleanFolder(oKb):
    """With no database built yet, the folder keeps nothing of this builder's, so the template check does not find a
    settings file without its database: the build goes on as if MLB had never been tried."""
    if os.path.isfile(oKb.sTarget): return False
    for sName in list(dCompanions) + ["MLB.db.building", "MLB.db.building-journal"]:
        sPath = os.path.join(oKb.sTemplate, sName)
        try:
            if os.path.isfile(sPath):
                os.remove(sPath)
                oKb.log("REMOVED %s, since there is no database beside it" % sPath)
        except OSError as oError: oKb.log("LEFT %s: %s" % (sName, oError))
    try:
        if os.path.isdir(oKb.sTemplate) and not os.listdir(oKb.sTemplate): os.rmdir(oKb.sTemplate)
    except OSError: pass
    return True


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
