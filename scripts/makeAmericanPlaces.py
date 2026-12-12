r"""makeAmericanPlaces.py -- builds templates\AmericanPlaces\AmericanPlaces.db: every state, county, city, town and ZIP code
area of the United States and Puerto Rico, each with its population where the Census Bureau estimates one, its land and
water area, the point at its center, and for each place, the places nearest it with their distance and compass
direction.

WHY (12 December 2026, Jamal: "There is a special geo kind of extension for SQLite that seems popular. Please
investigate whether a template DbDo database might illustrate its features", then "Go ahead and create AmericanPlaces.db
to test"). The geo extension is SpatiaLite. It was set aside for now: it is a chain of DLLs (GEOS, PROJ and more), it has
a shaky record through the SQLite ODBC driver DbDo uses, and its strengths are map geometry. What a screen reader user
asks of places is how far and which way -- "Shoreline, 8 miles north" -- and that needs only latitude, longitude and
arithmetic. So this database keeps each center as two plain REAL columns that any SQLite reads, and works out the
nearest places, their distances and their directions here, at build time, into notes and maps. Nothing in it needs an
extension: a place's notes name its neighbors, Enter lists them for a larger place, and the saved searches find places in a box of latitude and longitude
with ordinary SQL. DbDo.exe's --probe-geo, run in the build, reports whether the R*Tree module and SQLean's
trigonometry answer through the ODBC driver, which decides what a later version may add.

THE SOURCES, all from the U.S. Census Bureau, works of the U.S. government and so in the public domain:
    the Gazetteer files     every place, county and ZIP Code Tabulation Area, with its land and water area and the
                            latitude and longitude of its internal point
    the population estimates (SUB-EST)  the latest July estimate for each state, county and incorporated place; a
                            census-designated place, a ZIP code area and Puerto Rico's places have none in this file
The newest year the Bureau has published is used: each file is tried for 2025, then 2024, then 2023. Downloads are
kept in data\AmericanPlaces\cache and read again only after 90 days or when this script changes.

THE TABLES, as DbDo keeps any table:
    states      the 50 states, the District of Columbia and Puerto Rico
    counties    every county and county equivalent (parish, borough, municipio)
    places      every incorporated place and census-designated place; its notes name its nearest places, and maps
                link the largest places to theirs, the link's notes saying how far and which way (the size budget
                below says why only the largest)
    zips        every ZIP Code Tabulation Area -- the Census Bureau's areas built from ZIP codes -- with the place
                nearest its center, as a field and a sentence in its notes
A record's url opens OpenStreetMap at its center, for a sighted companion or a map reader. Its notes say it in words.

    scripts\makeAmericanPlaces [--due] [--offline]

--offline uses only what is in the cache. The log goes to logs\DbDo-makeAmericanPlaces-<stamp>.log. Exit code 0, or 1
when the database could not be built.
"""

import csv, datetime, io, math, os, re, sys, time, traceback, urllib.request, zipfile

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import kbCore

iRefreshDays, iTimeout, iNeighbors, nNearMiles = 90, 120, 5, 30.0
# THE SIZE BUDGET (12 December 2026). The first real build made a 134 MB file, and push refused it: GitHub takes no file
# over 100 MB. Measured on a full-size stand-in (140.6 MB): the maps table and its three indexes were 78 MB, nearly all
# of it the 162,000 "near" links, because every link in DbDo's standard schema carries two timestamps, both records'
# prime strings, and a stored look and prime of its own -- about 330 bytes a link. A place's notes already name its
# nearest places, with how far and which way, for about a tenth of that. So now: every place's notes keep that list;
# the links Enter follows are made only for the largest places, by population, until iMaxNearLinks is reached (about
# 7 MB); and a ZIP code area keeps its nearest place as a field and a sentence, with no link (the link said nothing the
# field and the sentence did not). The full-size build came to 66.5 MB. LocalFiles.txt keeps the file off the
# repository, as it does AliMazrui.db and AccessICT.db; it reaches people as a DbDo Library download (Library.inix). To go back to links for every place, set iMaxNearLinks to None.
# REBUILT ONCE MORE (12 December 2026, early afternoon): the build's geo probe had opened the template itself with SQLean,
# which added a sqlean_define table, and the library would not publish the changed file. The probe now asks a copy; this
# note changes the script, so the build makes a clean file.
iMaxNearLinks = 25000
nEarthMiles = 3958.8
lsYears = ["2025", "2024", "2023"]
sData = os.path.join(kbCore.sProject, "data", "AmericanPlaces")
sCache = os.path.join(sData, "cache")
sAgent = "DbDo-makeAmericanPlaces/1.0 (+https://github.com/JamalMazrui/DbDo)"
sGazetteerUrl = "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/{y}_Gazetteer/{y}_Gaz_{kind}_national.zip"
sPopulationUrl = "https://www2.census.gov/programs-surveys/popest/datasets/2020-{y}/cities/totals/sub-est{y}.csv"
sGazetteerPage = "https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html"
sPopulationPage = "https://www.census.gov/programs-surveys/popest.html"

# The states and equivalents, by postal code: their names and FIPS codes do not change, so they are not fetched.
dStates = {
    "AK": ("Alaska", "02"), "AL": ("Alabama", "01"), "AR": ("Arkansas", "05"), "AZ": ("Arizona", "04"), "CA": ("California", "06"),
    "CO": ("Colorado", "08"), "CT": ("Connecticut", "09"), "DC": ("District of Columbia", "11"), "DE": ("Delaware", "10"),
    "FL": ("Florida", "12"), "GA": ("Georgia", "13"), "HI": ("Hawaii", "15"), "IA": ("Iowa", "19"), "ID": ("Idaho", "16"),
    "IL": ("Illinois", "17"), "IN": ("Indiana", "18"), "KS": ("Kansas", "20"), "KY": ("Kentucky", "21"), "LA": ("Louisiana", "22"),
    "MA": ("Massachusetts", "25"), "MD": ("Maryland", "24"), "ME": ("Maine", "23"), "MI": ("Michigan", "26"), "MN": ("Minnesota", "27"),
    "MO": ("Missouri", "29"), "MS": ("Mississippi", "28"), "MT": ("Montana", "30"), "NC": ("North Carolina", "37"),
    "ND": ("North Dakota", "38"), "NE": ("Nebraska", "31"), "NH": ("New Hampshire", "33"), "NJ": ("New Jersey", "34"),
    "NM": ("New Mexico", "35"), "NV": ("Nevada", "32"), "NY": ("New York", "36"), "OH": ("Ohio", "39"), "OK": ("Oklahoma", "40"),
    "OR": ("Oregon", "41"), "PA": ("Pennsylvania", "42"), "PR": ("Puerto Rico", "72"), "RI": ("Rhode Island", "44"),
    "SC": ("South Carolina", "45"), "SD": ("South Dakota", "46"), "TN": ("Tennessee", "47"), "TX": ("Texas", "48"),
    "UT": ("Utah", "49"), "VA": ("Virginia", "51"), "VT": ("Vermont", "50"), "WA": ("Washington", "53"), "WI": ("Wisconsin", "55"),
    "WV": ("West Virginia", "54"), "WY": ("Wyoming", "56"),
}
dFipsToUsps = dict((sFips, sUsps) for sUsps, (sName, sFips) in dStates.items())

# A Gazetteer place's NAME ends with its kind: "Seattle city", "Abbeville CDP". Longest first, so "city and borough" wins.
lsKinds = sorted(["city", "town", "village", "borough", "CDP", "municipality", "city and borough", "consolidated government (balance)",
                  "metropolitan government (balance)", "unified government (balance)", "urban county", "metro government (balance)",
                  "zona urbana", "comunidad", "corporation", "plantation"], key=len, reverse=True)
dKindWords = {"CDP": "census-designated place"}

dSpecs = {
    "counties": (["name", "state", "population", "land_sq_mi", "water_sq_mi", "latitude", "longitude", "geoid"], ["name", "state"], ["name", "state", "geoid"]),
    "places": (["name", "kind", "state", "population", "land_sq_mi", "water_sq_mi", "latitude", "longitude", "geoid"], ["name", "state"], ["name", "state", "geoid"]),
    "states": (["name", "usps", "population", "land_sq_mi", "water_sq_mi", "latitude", "longitude", "geoid"], ["name"], ["name"]),
    "zips": (["zip", "state", "nearest_place", "land_sq_mi", "water_sq_mi", "latitude", "longitude"], ["zip"], ["zip"]),
}
dIds = {"counties": "county_id", "places": "place_id", "states": "state_id", "zips": "zip_id"}
dTypes = {"geoid": "TEXTLINE", "kind": "TEXTLINE", "land_sq_mi": "REAL", "latitude": "REAL", "longitude": "REAL", "name": "TEXTLINE",
          "nearest_place": "TEXTLINE", "population": "INTEGER", "state": "TEXTLINE", "usps": "TEXTLINE", "water_sq_mi": "REAL", "zip": "TEXTLINE"}
dKinds = {
    "near": "A place among the nearest to this one, within %d miles; the link's notes say how far and which way." % int(nNearMiles),
}

dDescriptions = {
    ("*", ""): ("Every state, county, city, town and ZIP code area of the United States and Puerto Rico, with population, area, "
                "and the point at its center, from the Census Bureau. Start in places; a place's notes name the places nearest it, "
                "with how far and which way, and Enter on a larger place lists them."),
    ("states", ""): "The 50 states, the District of Columbia and Puerto Rico. The question mark reads a state's figures.",
    ("counties", ""): "Every county and county equivalent, such as a parish, borough or municipio.",
    ("places", ""): ("Every city, town, village and census-designated place. Its notes name the places nearest it, with how far and "
                     "which way; Enter lists them for a larger place; Control+Shift+U opens a map at its center."),
    ("zips", ""): "Every ZIP Code Tabulation Area, the Census Bureau's areas built from ZIP codes, with the place nearest its center.",
    ("counties", "name"): "The county's name, such as King County or Orleans Parish.",
    ("counties", "state"): "Its state's two-letter postal code. Control+F2 lists them.",
    ("counties", "population"): "The Census Bureau's latest estimate of the people living there.",
    ("counties", "land_sq_mi"): "Its land area, in square miles.",
    ("counties", "water_sq_mi"): "Its water area, in square miles.",
    ("counties", "latitude"): "The latitude of its center, in degrees north of the equator.",
    ("counties", "longitude"): "The longitude of its center, in degrees; a negative number is west of Greenwich.",
    ("counties", "geoid"): "The Census Bureau's code: the state's two digits, then the county's three.",
    ("places", "name"): "The place's name, without its kind.",
    ("places", "kind"): "City, town, village, borough, census-designated place and so on. Control+F2 lists them.",
    ("places", "state"): "Its state's two-letter postal code. Control+F2 lists them.",
    ("places", "population"): "The Census Bureau's latest estimate for an incorporated place; blank for a census-designated place, which the estimates leave out.",
    ("places", "land_sq_mi"): "Its land area, in square miles.",
    ("places", "water_sq_mi"): "Its water area, in square miles.",
    ("places", "latitude"): "The latitude of its center, in degrees north of the equator.",
    ("places", "longitude"): "The longitude of its center, in degrees; a negative number is west of Greenwich.",
    ("places", "geoid"): "The Census Bureau's code: the state's two digits, then the place's five.",
    ("states", "name"): "The state's name.",
    ("states", "usps"): "Its two-letter postal code.",
    ("states", "population"): "The Census Bureau's latest estimate of the people living there.",
    ("states", "land_sq_mi"): "Its land area, in square miles, the sum of its counties'.",
    ("states", "water_sq_mi"): "Its water area, in square miles, the sum of its counties'.",
    ("states", "latitude"): "The latitude of its middle, worked out from its counties' centers, weighted by their land.",
    ("states", "longitude"): "The longitude of its middle, worked out the same way.",
    ("states", "geoid"): "The Census Bureau's two-digit code for the state.",
    ("zips", "zip"): "The five-digit ZIP code the area is built from.",
    ("zips", "state"): "The state of the place nearest its center. Control+F2 lists them.",
    ("zips", "nearest_place"): "The place whose center is nearest the area's center, with its state.",
    ("zips", "land_sq_mi"): "Its land area, in square miles.",
    ("zips", "water_sq_mi"): "Its water area, in square miles.",
    ("zips", "latitude"): "The latitude of its center, in degrees north of the equator.",
    ("zips", "longitude"): "The longitude of its center, in degrees; a negative number is west of Greenwich.",
}

dCompanions = {
    "AmericanPlaces.inix": """; AmericanPlaces.inix -- how this database opens, and how each table is heard.
;
; AMERICANPLACES. Every state, county, city, town and ZIP code area of the United States and Puerto Rico, from the Census
; Bureau. The window opens on places, by name. The question mark reads a place's figures and its nearest places in words;
; Enter lists those places, with how far and which way, and Backspace comes back. Control+Shift+U opens a map at the
; record's center. Control+F2 on state lists the states, to see one state's places.
;
; scripts\\makeAmericanPlaces in DbDo's development folder builds this database and writes this file.

[Database]
; A REFERENCE DATABASE: rebuilt from the Census Bureau's files, so the copy DbDo opens follows each newer build.
FollowTemplate = yes

InitialTable = places

[Table:places]

SelectFields = name, state, kind, population
OrderFields = name, state

[Table:counties]

SelectFields = name, state, population
OrderFields = state, name

[Table:states]

SelectFields = name, usps, population
OrderFields = name

[Table:zips]

SelectFields = zip, nearest_place
OrderFields = zip
""",
    "Report-Largest-Places.md": """---
table: places
filter: population >= 100000
sort: state, population DESC
group: state
description: Every place of 100,000 people or more, by state, largest first.
---
# The Largest Places, by State

Prepared {{today}} from AmericanPlaces, the Census Bureau's latest estimates.

{{#each groups}}
## {{key}}

{{#each records}}
- {{name}}, a {{kind}}: {{population}} people on {{land_sq_mi}} square miles
{{/each}}

{{count}} {{plural count "place"}} of 100,000 or more.

{{/each}}
**{{count}} {{plural count "place"}} in all.**
""",
    "Near-Seattle.sql": """-- Near-Seattle.sql -- the places nearest Seattle, with how far and which way, from the links the build worked out.
-- Change Seattle and WA to ask about another place.

SELECT n.name, n.kind, n.state, m.notes AS distance
FROM places p
JOIN maps m ON m.tbl1 = 'places' AND m.prime1 = p.prime AND m.kind = 'near' AND m.tbl2 = 'places'
JOIN places n ON n.prime = m.prime2
WHERE p.name = 'Seattle' AND p.state = 'WA'
ORDER BY m.map_id;
""",
    "Places-In-A-Box.sql": """-- Places-In-A-Box.sql -- every place within about 30 miles of a point, nearest first, with plain SQL and no extension.
-- A degree of latitude is about 69 miles everywhere; a degree of longitude is that times the cosine of the latitude,
-- about 0.67 at Seattle's 47.6 degrees north. Change the point, and the 0.67, to search around another place.

SELECT name, kind, state, population, round(latitude, 3) AS latitude, round(longitude, 3) AS longitude
FROM places
WHERE latitude BETWEEN 47.62 - 0.43 AND 47.62 + 0.43
  AND longitude BETWEEN -122.33 - 0.65 AND -122.33 + 0.65
ORDER BY (latitude - 47.62) * (latitude - 47.62) + ((longitude + 122.33) * 0.67) * ((longitude + 122.33) * 0.67);
""",
    "Zip-Lookup.sql": """-- Zip-Lookup.sql -- a ZIP code area, the place nearest its center, and how far and which way.
-- Change 98101 to look up another.

SELECT z.zip, z.nearest_place, z.land_sq_mi, z.notes
FROM zips z
WHERE z.zip = '98101';
""",
    "Big-Cities.dbdo": """; Big-Cities.dbdo -- the places of a million people or more, largest first.

table = places
where = population >= 1000000
order = population DESC
""",
}


def miles(nLat1, nLon1, nLat2, nLon2):
    """The great-circle distance in miles, by the haversine formula."""
    p1, p2 = math.radians(nLat1), math.radians(nLat2)
    dp, dl = p2 - p1, math.radians(nLon2 - nLon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * nEarthMiles * math.asin(min(1.0, math.sqrt(a)))


def direction(nLat1, nLon1, nLat2, nLon2):
    """The compass direction from the first point to the second, as one of eight words."""
    p1, p2 = math.radians(nLat1), math.radians(nLat2)
    dl = math.radians(nLon2 - nLon1)
    nBearing = math.degrees(math.atan2(math.sin(dl) * math.cos(p2), math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)))
    return ["north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"][int(((nBearing + 360) % 360 + 22.5) // 45) % 8]


def howFar(nMiles):
    """A distance as a person says it: one decimal under ten miles, whole miles after."""
    if nMiles < 0.05: return "at the same spot"
    if nMiles < 10:
        sMiles = ("%.1f" % nMiles).replace(".0", "")
        return "%s %s" % (sMiles, "mile" if sMiles == "1" else "miles")
    return "%d miles" % int(round(nMiles))


def osmUrl(nLat, nLon, iZoom):
    return "https://www.openstreetmap.org/?mlat=%.5f&mlon=%.5f#map=%d/%.5f/%.5f" % (nLat, nLon, iZoom, nLat, nLon)


def fetch(sUrl, sName, bOffline, oKb):
    """A file's bytes, from the cache if it is fresh or we are offline, else from the Census Bureau; None if not to be had."""
    sPath = os.path.join(sCache, sName)
    bFresh = os.path.isfile(sPath) and (time.time() - os.path.getmtime(sPath)) < iRefreshDays * 86400
    if os.path.isfile(sPath) and (bFresh or bOffline):
        oKb.log("CACHE %s (%d bytes)" % (sPath, os.path.getsize(sPath)))
        return open(sPath, "rb").read()
    if bOffline: return None
    for iTry in range(1, 4):
        try:
            oKb.heartbeat("Downloading %s ..." % sName, True)
            oRequest = urllib.request.Request(sUrl, headers={"User-Agent": sAgent})
            with urllib.request.urlopen(oRequest, timeout=iTimeout) as oAnswer: bData = oAnswer.read()
            os.makedirs(sCache, exist_ok=True)
            open(sPath, "wb").write(bData)
            oKb.log("GET %s -- %d bytes" % (sUrl, len(bData)))
            return bData
        except Exception as oError:
            oKb.log("GET %s -- try %d: %s" % (sUrl, iTry, oError))
            if "404" in str(oError): break
            time.sleep(3 * iTry)
    return open(sPath, "rb").read() if os.path.isfile(sPath) else None


def text(bData):
    try: return bData.decode("utf-8-sig")
    except UnicodeDecodeError: return bData.decode("latin-1")


def gazetteer(sKind, bOffline, oKb):
    """(year, rows) for a Gazetteer file -- place, counties or zcta -- each row a dict by the file's own column names."""
    for sYear in lsYears:
        bZip = fetch(sGazetteerUrl.format(y=sYear, kind=sKind), "%s_Gaz_%s_national.zip" % (sYear, sKind), bOffline, oKb)
        if not bZip: continue
        try:
            with zipfile.ZipFile(io.BytesIO(bZip)) as oZip:
                sMember = [s for s in oZip.namelist() if s.lower().endswith(".txt")][0]
                lsLines = text(oZip.read(sMember)).splitlines()
        except Exception as oError:
            oKb.log("GAZETTEER %s %s unreadable: %s" % (sYear, sKind, oError))
            continue
        # PIPES, NOT TABS (12 December 2026, the first real build): the 2025 Gazetteer files separate their columns with
        # "|", where older years used tabs, so the header read as one column and no place, county or state was kept. The
        # separator is taken from the header line, whichever it is.
        sSep = "|" if lsLines[0].count("|") > lsLines[0].count("\t") else "\t"
        lsHeader = [s.strip() for s in lsLines[0].split(sSep)]
        lRows = [dict(zip(lsHeader, [s.strip() for s in sLine.split(sSep)])) for sLine in lsLines[1:] if sLine.strip()]
        oKb.log("GAZETTEER %s %s: %d rows; columns %s" % (sYear, sKind, len(lRows), ", ".join(lsHeader)))
        return sYear, lRows
    raise ValueError("no Gazetteer %s file could be read for %s" % (sKind, ", ".join(lsYears)))


def populations(bOffline, oKb):
    """(year, {geoid: population}) for states (2 digits), counties (5) and incorporated places (7); ("", {}) if none."""
    for sYear in lsYears:
        bCsv = fetch(sPopulationUrl.format(y=sYear), "sub-est%s.csv" % sYear, bOffline, oKb)
        if not bCsv: continue
        dPop, sColumn = {}, "POPESTIMATE" + sYear
        for dRow in csv.DictReader(io.StringIO(text(bCsv))):
            if sColumn not in dRow: break
            sLevel = dRow.get("SUMLEV", "")
            try: iPop = int(dRow[sColumn])
            except (TypeError, ValueError): continue
            if sLevel == "040": dPop[dRow["STATE"]] = iPop
            elif sLevel == "050": dPop[dRow["STATE"] + dRow["COUNTY"]] = iPop
            elif sLevel == "162": dPop[dRow["STATE"] + dRow["PLACE"]] = iPop
        if dPop:
            oKb.log("POPULATION %s: %d estimates" % (sYear, len(dPop)))
            return sYear, dPop
        oKb.log("POPULATION %s: no %s column" % (sYear, sColumn))
    oKb.say("No population estimates could be read, so the population fields are blank this build.")
    return "", {}


def number(sValue):
    try: return float(sValue)
    except (TypeError, ValueError): return None


def nameAndKind(sFull):
    for sKind in lsKinds:
        if sFull.endswith(" " + sKind): return sFull[:-len(sKind) - 1].strip(), dKindWords.get(sKind, sKind)
    return sFull, "place"


class Grid:
    """Points in cells of half a degree, so the nearest ones are found without comparing every pair."""
    def __init__(self):
        self.dCells = {}

    def key(self, nLat, nLon):
        return (int(math.floor(nLat * 2)), int(math.floor(nLon * 2)))

    def add(self, oItem, nLat, nLon):
        self.dCells.setdefault(self.key(nLat, nLon), []).append((oItem, nLat, nLon))

    def nearest(self, nLat, nLon, iCount, nWithin, oSkip=None):
        """Up to iCount items within nWithin miles, nearest first, as (miles, item, lat, lon)."""
        iLat, iLon = self.key(nLat, nLon)
        iReach = max(1, int(math.ceil(nWithin / 69.0 * 2 / max(0.2, math.cos(math.radians(nLat))))))
        lFound = []
        for i in range(iLat - 1, iLat + 2):
            for j in range(iLon - iReach, iLon + iReach + 1):
                for oItem, nLat2, nLon2 in self.dCells.get((i, j), []):
                    if oItem is oSkip: continue
                    nMiles = miles(nLat, nLon, nLat2, nLon2)
                    if nMiles <= nWithin: lFound.append((nMiles, oItem, nLat2, nLon2))
        lFound.sort(key=lambda t: t[0])
        return lFound[:iCount]


def insert(oDb, sTable, dValues):
    return oDb.execute('INSERT INTO "%s" (%s) VALUES (%s) RETURNING prime' % (sTable, ", ".join('"%s"' % k for k in dValues), ", ".join("?" for k in dValues)),
                       list(dValues.values())).fetchone()[0]


def build(oKb, bOffline):
    sPlaceYear, lPlaceRows = gazetteer("place", bOffline, oKb)
    sCountyYear, lCountyRows = gazetteer("counties", bOffline, oKb)
    sZipYear, lZipRows = gazetteer("zcta", bOffline, oKb)
    sPopYear, dPop = populations(bOffline, oKb)
    oKb.lsSources = [os.path.join(sCache, s) for s in sorted(os.listdir(sCache))] if os.path.isdir(sCache) else []
    oDb = oKb.newDatabase()
    for sTable, (lsFields, lsLook, lsPrime) in dSpecs.items(): oKb.table(oDb, sTable, dIds[sTable], lsFields, lsLook, lsPrime, dTypes, ["state"] if "state" in lsFields else [])
    for sTable in ("counties", "places", "states", "zips"):
        oDb.execute('CREATE INDEX "idx_%s_latitude" ON "%s" (latitude, longitude)' % (sTable, sTable))
    sPopWhen = ("in %s by the Census Bureau's estimate" % sPopYear) if sPopYear else ""

    # Counties, and from them each state's area and middle.
    dStateSums, iCounties = {}, 0
    for dRow in lCountyRows:
        sUsps, nLat, nLon = dRow.get("USPS", ""), number(dRow.get("INTPTLAT")), number(dRow.get("INTPTLONG"))
        if sUsps not in dStates or nLat is None or nLon is None: continue
        nLand, nWater = number(dRow.get("ALAND_SQMI")) or 0.0, number(dRow.get("AWATER_SQMI")) or 0.0
        iPop = dPop.get(dRow.get("GEOID", ""))
        dSum = dStateSums.setdefault(sUsps, [0.0, 0.0, 0.0, 0.0])
        dSum[0] += nLand; dSum[1] += nWater; dSum[2] += nLat * max(nLand, 0.01); dSum[3] += nLon * max(nLand, 0.01)
        sName = dRow.get("NAME", "")
        sNotes = "%s is a county in %s%s. It covers %s square miles of land and %s of water. Its center is at %s." % (
            sName, dStates[sUsps][0], (", with %s people %s" % ("{:,}".format(iPop), sPopWhen)) if iPop is not None else "",
            "{:,.1f}".format(nLand), "{:,.1f}".format(nWater), spoken(nLat, nLon))
        insert(oDb, "counties", {"name": sName, "state": sUsps, "population": iPop, "land_sq_mi": round(nLand, 3), "water_sq_mi": round(nWater, 3),
                                 "latitude": nLat, "longitude": nLon, "geoid": dRow.get("GEOID"), "notes": sNotes,
                                 "tags": "\n".join([dStates[sUsps][0], "county"]), "url": osmUrl(nLat, nLon, 9)})
        iCounties += 1
    for sUsps, (sName, sFips) in sorted(dStates.items(), key=lambda t: t[1][0]):
        dSum = dStateSums.get(sUsps)
        if not dSum: oKb.log("STATE %s has no counties in the Gazetteer; left out" % sUsps); continue
        nLat, nLon = dSum[2] / max(dSum[0], 0.01), dSum[3] / max(dSum[0], 0.01)
        iPop = dPop.get(sFips)
        sNotes = "%s%s. It covers %s square miles of land and %s of water. Its middle, from its counties' centers, is at %s." % (
            sName, (" has %s people %s" % ("{:,}".format(iPop), sPopWhen)) if iPop is not None else " is a state or equivalent",
            "{:,.0f}".format(dSum[0]), "{:,.0f}".format(dSum[1]), spoken(nLat, nLon))
        insert(oDb, "states", {"name": sName, "usps": sUsps, "population": iPop, "land_sq_mi": round(dSum[0], 1), "water_sq_mi": round(dSum[1], 1),
                               "latitude": round(nLat, 5), "longitude": round(nLon, 5), "geoid": sFips, "notes": sNotes,
                               "tags": "state", "url": osmUrl(nLat, nLon, 6)})

    # Places, with their nearest neighbors.
    lPlaces, oGrid = [], Grid()
    for dRow in lPlaceRows:
        sUsps, nLat, nLon = dRow.get("USPS", ""), number(dRow.get("INTPTLAT")), number(dRow.get("INTPTLONG"))
        if sUsps not in dStates or nLat is None or nLon is None: continue
        sName, sKind = nameAndKind(dRow.get("NAME", ""))
        dPlace = {"name": sName, "kind": sKind, "state": sUsps, "population": dPop.get(dRow.get("GEOID", "")),
                  "land_sq_mi": round(number(dRow.get("ALAND_SQMI")) or 0.0, 3), "water_sq_mi": round(number(dRow.get("AWATER_SQMI")) or 0.0, 3),
                  "latitude": nLat, "longitude": nLon, "geoid": dRow.get("GEOID")}
        lPlaces.append(dPlace)
        oGrid.add(dPlace, nLat, nLon)
    oKb.say("Working out the nearest places to each of %s places ..." % "{:,}".format(len(lPlaces)))
    for iPlace, dPlace in enumerate(lPlaces, 1):
        dPlace["lNear"] = oGrid.nearest(dPlace["latitude"], dPlace["longitude"], iNeighbors, nNearMiles, dPlace)
        oKb.heartbeat("Nearest places: %d of %d" % (iPlace, len(lPlaces)))
    for dPlace in lPlaces:
        sState = dStates[dPlace["state"]][0]
        lsNear = ["- %s, %s, %s %s" % (d["name"], article(d["kind"]), howFar(n), direction(dPlace["latitude"], dPlace["longitude"], a, b))
                  for n, d, a, b in dPlace["lNear"]]
        sNotes = "%s is %s in %s%s. It covers %s square miles of land and %s of water. Its center is at %s.%s" % (
            dPlace["name"], article(dPlace["kind"]), sState,
            (", with %s people %s" % ("{:,}".format(dPlace["population"]), sPopWhen)) if dPlace["population"] is not None else "",
            "{:,.1f}".format(dPlace["land_sq_mi"]), "{:,.1f}".format(dPlace["water_sq_mi"]), spoken(dPlace["latitude"], dPlace["longitude"]),
            ("\n\n## Nearest places\n\n" + "\n".join(lsNear)) if lsNear else "\n\nNo other place's center is within %d miles." % int(nNearMiles))
        dValues = dict((k, dPlace[k]) for k in dSpecs["places"][0])
        dValues.update({"notes": sNotes, "tags": "\n".join([sState, dPlace["kind"]]), "url": osmUrl(dPlace["latitude"], dPlace["longitude"], 12)})
        dPlace["prime"] = insert(oDb, "places", dValues)
    iNear, iHubs = 0, 0
    for dPlace in sorted(lPlaces, key=lambda d: -(d["population"] or 0)):
        if iMaxNearLinks is not None and (iNear + len(dPlace["lNear"]) > iMaxNearLinks or not dPlace["population"]): break
        iHubs += 1
        for n, d, a, b in dPlace["lNear"]:
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES ('places', ?, 'near', 'places', ?, ?)",
                        (dPlace["prime"], d["prime"], "%s %s" % (howFar(n), direction(dPlace["latitude"], dPlace["longitude"], a, b))))
            iNear += 1
    oKb.log("MAPS near: %d links from the %d largest places of %d (budget %s links; the smallest linked has %s people)" % (
        iNear, iHubs, len(lPlaces), iMaxNearLinks, "{:,}".format(sorted(lPlaces, key=lambda d: -(d["population"] or 0))[max(iHubs - 1, 0)]["population"] or 0)))

    # ZIP code areas, each with the place nearest its center.
    oKb.say("Matching %s ZIP code areas to their nearest places ..." % "{:,}".format(len(lZipRows)))
    iZips = 0
    for iRow, dRow in enumerate(lZipRows, 1):
        nLat, nLon = number(dRow.get("INTPTLAT")), number(dRow.get("INTPTLONG"))
        sZip = dRow.get("GEOID", "")
        if nLat is None or nLon is None or not sZip: continue
        lNear = oGrid.nearest(nLat, nLon, 1, 60.0)
        dNear = lNear[0][1] if lNear else None
        sNearest = "%s, %s" % (dNear["name"], dNear["state"]) if dNear else ""
        sHow = ("%s %s of %s's center" % (howFar(lNear[0][0]), direction(lNear[0][2], lNear[0][3], nLat, nLon), dNear["name"])) if dNear else ""
        nLand, nWater = number(dRow.get("ALAND_SQMI")) or 0.0, number(dRow.get("AWATER_SQMI")) or 0.0
        sNotes = "ZIP code area %s covers %s square miles of land and %s of water. Its center is at %s.%s" % (
            sZip, "{:,.1f}".format(nLand), "{:,.1f}".format(nWater), spoken(nLat, nLon),
            (" The nearest place is %s, %s; the area's center is %s." % (dNear["name"], dStates[dNear["state"]][0], sHow)) if dNear else
            " No place's center is within 60 miles.")
        sPrime = insert(oDb, "zips", {"zip": sZip, "state": dNear["state"] if dNear else None, "nearest_place": sNearest,
                                      "land_sq_mi": round(nLand, 3), "water_sq_mi": round(nWater, 3), "latitude": nLat, "longitude": nLon,
                                      "notes": sNotes, "tags": dStates[dNear["state"]][0] if dNear else "", "url": osmUrl(nLat, nLon, 13)})
        iZips += 1
        oKb.heartbeat("ZIP code areas: %d of %d" % (iRow, len(lZipRows)))

    oKb.describe(oDb, dDescriptions)
    for sTable in ("counties", "places", "zips"):
        for iOrdinal, sUsps in enumerate(sorted(dStates), 1):
            oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeAmericanPlaces', ?, 'state', ?, ?, ?)", (sTable, sUsps, iOrdinal, dStates[sUsps][0]))
    for iOrdinal, sKind in enumerate(sorted({d["kind"] for d in lPlaces}, key=str.lower), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal) VALUES ('makeAmericanPlaces', 'places', 'kind', ?, ?)", (sKind, iOrdinal))
    for iOrdinal, sKind in enumerate(sorted(dKinds), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES ('makeAmericanPlaces', 'maps', 'kind', ?, ?, ?)", (sKind, iOrdinal, dKinds[sKind]))
    oKb.facts(oDb, {
        "license": "Public domain: works of the U.S. government, from the Census Bureau",
        "licenseUrl": "https://www.usa.gov/government-copyright",
        "notice": ("AmericanPlaces, made for Jamal Mazrui from the U.S. Census Bureau's %s Gazetteer files%s. The nearest places, their "
                   "distances and directions are worked out from the centers the Gazetteer gives.") % (sPlaceYear, (" and %s population estimates" % sPopYear) if sPopYear else ""),
        "source": "U.S. Census Bureau: Gazetteer files and population estimates",
        "sourceUrl": sGazetteerPage,
    })
    oKb.index(oDb, "places", "place_id", ["name", "state", "kind", "notes", "tags"], "bm25(10.0, 3.0, 2.0, 1.0, 2.0)",
              ["springfield", "\"puerto rico\"", "seattle"], ["name", "state"])
    oDb.commit()
    # EVERY SAVED SEARCH IS TRIED BEFORE ANY FILE IS WRITTEN (12 December 2026): the first real build wrote
    # AmericanPlaces.inix and Big-Cities.dbdo, then stopped at Near-Seattle.sql, and the build's template check failed on
    # a folder with companions and no database.
    for sName, sText in sorted(dCompanions.items()):
        if sName.endswith(".sql") and not oDb.execute("\n".join(s for s in sText.splitlines() if not s.startswith("--"))).fetchall():
            raise ValueError("the saved search %s finds nothing in the new database" % sName)
    for sName, sText in sorted(dCompanions.items()):
        io.open(os.path.join(oKb.sTemplate, sName), "wb").write(b"\xef\xbb\xbf" + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    dCounts = dict((s, oDb.execute('SELECT count(*) FROM "%s"' % s).fetchone()[0]) for s in dSpecs)
    oKb.log("COUNTS " + "; ".join("%s %d" % t for t in sorted(dCounts.items())))
    return oKb.finish(oDb, "%s, %s, %s and %s" % (kbCore.plural(dCounts["states"], "state"), kbCore.plural(dCounts["counties"], "county", "counties"),
                                                    kbCore.plural(dCounts["places"], "place"), kbCore.plural(dCounts["zips"], "ZIP code area")))


def article(sKind):
    return ("an " if sKind[:1].lower() in "aeiou" else "a ") + sKind


def spoken(nLat, nLon):
    """A point as it is read aloud: 47.6211 north, 122.3244 west."""
    return "%.4f %s, %.4f %s" % (abs(nLat), "north" if nLat >= 0 else "south", abs(nLon), "west" if nLon < 0 else "east")


def due(lsArgs, oKb):
    """Due when this script changed, the database is missing, or the cached Census files are older than 90 days."""
    if oKb.isDue(): return True
    if "--offline" in lsArgs: return False
    if not os.path.isdir(sCache): return True
    lsFiles = [os.path.join(sCache, s) for s in os.listdir(sCache)]
    return not lsFiles or any(time.time() - os.path.getmtime(s) > iRefreshDays * 86400 for s in lsFiles)


def main(lsArgs):
    lsArgs = [s.lower() for s in lsArgs]
    lsUnknown = [s for s in lsArgs if s not in ("--due", "--offline")]
    if lsUnknown:
        print("makeAmericanPlaces does not know %s. It takes --due and --offline." % ", ".join(lsUnknown))
        return 1
    oKb = kbCore.Builder("AmericanPlaces", "AmericanPlaces", __file__)
    if "--due" in lsArgs and not due(lsArgs, oKb):
        print("AmericanPlaces.db is current.")
        return 0
    oKb.startLog()
    try:
        return build(oKb, "--offline" in lsArgs)
    except Exception as oError:
        oKb.log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        oKb.say("AmericanPlaces.db was not built: %s" % oError)
        cleanFolder(oKb)
        return 1


def cleanFolder(oKb):
    """With no database built yet, the folder keeps nothing of this builder's, so the template check does not find
    companions without their database: the build goes on as if AmericanPlaces had never been tried."""
    if os.path.isfile(oKb.sTarget): return False
    for sName in dCompanions:
        sPath = os.path.join(oKb.sTemplate, sName)
        if os.path.isfile(sPath):
            os.remove(sPath)
            oKb.log("REMOVED %s, since there is no database beside it" % sPath)
    for sName in ("AmericanPlaces.db.building", "AmericanPlaces.db.building-journal"):
        try:
            if os.path.isfile(os.path.join(oKb.sTemplate, sName)): os.remove(os.path.join(oKb.sTemplate, sName))
        except OSError as oError: oKb.log("LEFT %s: %s" % (sName, oError))
    try:
        if os.path.isdir(oKb.sTemplate) and not os.listdir(oKb.sTemplate): os.rmdir(oKb.sTemplate)
    except OSError: pass
    return True


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
