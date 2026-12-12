r"""makeRecipeTrail.py -- fills templates\RecipeTrail\RecipeTrail.db with real recipes from two kitchens: the Swahili coast
of Mombasa, Kenya, and Yorkshire, England, from the Wikibooks Cookbook, shared under CC BY-SA 4.0.

WHY (11 December 2026, Jamal: "As I recall, RecipeTrail.db is essentially empty. Rather than dummy records, please
find open-source recipes for cuisine related to the subcultures of my (late) father and mother: Mombasa, Kenya and
Yorkshire, England, respectively."). RecipeTrail had twelve made-up recipes, with a line or two each. The Wikibooks
Cookbook is the open recipe collection with both kitchens in it, written by its contributors and shared under the
Creative Commons Attribution-ShareAlike licence, so DbDo may carry the recipes with credit to each page. Each recipe
keeps a link to its page, and the database's facts name the licence; the share-alike terms then cover RecipeTrail's
recipes too.

WHICH RECIPES. The curated lists below name the pages known to belong to each kitchen; a page is also found by searching
the Cookbook for Swahili, Mombasa or Yorkshire, and kept only when its own text names the kitchen. Every page must
be a whole recipe: one marked incomplete or a stub, or with no ingredients or no steps, is left out and the log says
why. A kitchen with fewer than three recipes stops the build rather than ship a thin one.

HOW A PAGE BECOMES A RECIPE. Its wikitext is read through the MediaWiki API, its Recipe summary box gives servings and
times, and its sections are found by heading: the lead gives the summary, Ingredients the ingredient lines, Procedure
(or Method, Directions, Instructions) the steps, and Notes, Tips, Variations or Serving the notes. Links become their
words, boxes and pictures go, and Pandoc turns what is left into Markdown. Each ingredient line links the recipe to an
ingredient by maps, the whole line (its amount) in the link's notes, as Shopping-List reads it; the ingredient's name is
the line without its amount, unit and preparation, and its aisle comes from a short list of words.

THE TABLES are RecipeTrail's own, unchanged: recipes, ingredients, maps; the defs keep their sentences, and the cuisine
choices gain Swahili and Yorkshire. Run Report's Cookbook, Quick-Meals and Shopping-List work as before.

CACHE AND DUE. Each page's wikitext and categories are kept in data\RecipeTrail\cache as JSON; a build asks Wikibooks
again after 30 days, or when this script changes. --offline uses the cache only.

    scripts\makeRecipeTrail [--due] [--offline]

The log goes to logs\DbDo-makeRecipeTrail-<stamp>.log. Exit code 0, or 1 when the database could not be filled.
"""

import datetime, hashlib, io, json, os, platform, re, sqlite3, subprocess, sys, time, traceback, urllib.parse, urllib.request

sHere = os.path.dirname(os.path.abspath(__file__))
sProject = os.path.dirname(sHere)
sDb = os.path.join(sProject, "templates", "RecipeTrail", "RecipeTrail.db")
sData = os.path.join(sProject, "data", "RecipeTrail")
sCache = os.path.join(sData, "cache")
sStamp = os.path.join(sData, "stamp.json")
sApi = "https://en.wikibooks.org/w/api.php"
sPageUrl = "https://en.wikibooks.org/wiki/"
sAgent = "DbDo-makeRecipeTrail/1.0 (+https://github.com/JamalMazrui/DbDo)"
iRefreshDays, iMinimumPerKitchen, iTimeout = 30, 3, 60
sLicense = "CC BY-SA 4.0"
sLicenseUrl = "https://creativecommons.org/licenses/by-sa/4.0/"

# THE KITCHENS. cuisine is the value RecipeTrail's cuisine field takes; words are what a found page's own text must name;
# pages are the curated Cookbook pages, each with its course where the page's categories would not say it.
dKitchens = {
    "Swahili": {
        "place": "the Swahili coast of Mombasa, Kenya",
        "words": ["swahili", "mombasa", "zanzibar", "lamu", "malindi"],
        "search": ["Swahili", "Mombasa"],
        "pages": {
            "Cookbook:Wali Wa Nazi": ("Side", "Coconut Rice", "Wali wa Nazi"),
            "Cookbook:Mandazi (East African Doughnuts)": ("Breakfast", "East African Doughnuts", "Mandazi"),
            "Cookbook:Kachumbari": ("Side", "Tomato and Onion Salad", "Kachumbari"),
            "Cookbook:Mishkaki (East African Meat Skewers)": ("Main", "East African Meat Skewers", "Mishkaki"),
            "Cookbook:East African Beef Pilaf": ("Main", "East African Beef Pilaf", "Pilau"),
            "Cookbook:Supu Ya Ndizi": ("Appetizer", "Banana Soup", "Supu ya Ndizi"),
            "Cookbook:Kuku Paka": ("Main", "Chicken in Coconut Curry", "Kuku Paka"),
            "Cookbook:Chapati": ("Side", "East African Flatbread", "Chapati"),
            "Cookbook:Sukuma Wiki (East African Greens)": ("Side", "East African Greens", "Sukuma Wiki"),
        },
    },
    "Yorkshire": {
        "place": "Yorkshire, England",
        "words": ["yorkshire"],
        "search": ["Yorkshire"],
        "pages": {
            "Cookbook:Yorkshire Pudding": ("Side", "Yorkshire Pudding", ""),
            "Cookbook:Yorkshire Pudding (Vegan)": ("Side", "Yorkshire Pudding, Vegan", ""),
            "Cookbook:Toad in the Hole": ("Main", "Toad in the Hole", ""),
            "Cookbook:Roast Beef": ("Main", "Roast Beef", ""),
            "Cookbook:Pease Pudding": ("Side", "Pease Pudding", ""),
        },
        # YORKSHIRE FROM A 1905 COOKERY BOOK (11 December 2026). The Wikibooks Cookbook has few Yorkshire dishes, and
        # none of its cakes: the first build found four recipes. The "Ideal" Cookery Book of 1905, in the public domain
        # and on Project Gutenberg as plain text, has Yorkshire Parkin and Yorkshire Cake, each a numbered heading,
        # its ingredients one to a line, then its method. A title already found on Wikibooks is not added twice.
        "books": [{"url": "https://www.gutenberg.org/cache/epub/69876/pg69876.txt", "page": "https://www.gutenberg.org/ebooks/69876",
                   "book": 'The "Ideal" Cookery Book (1905)', "titles": {"Yorkshire Parkin": "Dessert", "Yorkshire Cake": "Dessert",
                                                                       "Yorkshire Pudding": "Side"}}],
    },
}
# ENGLISH ONLY (11 December 2026, Jamal: "all recipes must be in the English language. It is fine to sometimes give the
# Swahili words for the curious, but no knowledge of Swahili should be needed"). Each curated page is (course, English
# name, Swahili name): the record is named in English, with the Swahili name in parentheses after it, and its notes say
# what the Swahili name means. Wikibooks' English Cookbook is written in English, so the summary, steps and ingredients
# are English; a Swahili word in them is explained by the page or by the record's name. A page the search finds is not
# added on its own, since it has no English name here: the log lists it as a candidate to add to this list.
# A curated page always belongs to its kitchen. Pages that are about an
# ingredient, not a dish (Wensleydale Cheese), have no ingredients section and are left out by the whole-recipe rule.

dCourseCategories = [
    (r"dessert|cake|pudding recipes|sweet", "Dessert"),
    (r"breakfast", "Breakfast"),
    (r"beverage|drink|tea recipes", "Beverage"),
    (r"soup|starter|appetizer|snack", "Appetizer"),
    (r"side dish|salad|bread|rice recipes", "Side"),
]

dAisles = [
    (r"\bcoconut\b", "Pantry"),
    (r"\b(flour|sugar|yeast|baking|cornflour|cornstarch|semolina|oats?)\b", "Baking"),
    (r"\b(milk|butter|cream|cheese|yogh?urt|ghee|eggs?|margarine)\b", "Dairy"),
    (r"\b(beef|lamb|mutton|goat|chicken|pork|sausages?|bacon|ham|fish|prawns?|mince|meat|drippings?|hock)\b", "Meat"),
    (r"\b(salt|pepper|cumin|coriander seed|cardamom|cinnamon|cloves|turmeric|paprika|chill?i powder|garam masala|nutmeg|"
     r"ginger powder|curry powder|thyme|rosemary|bay lea(f|ves)|masala|mustard)\b", "Spice"),
    (r"\b(onions?|garlic|ginger|tomato(es)?|chill?ies?|lemons?|limes?|coriander|cilantro|parsley|carrots?|potato(es)?|peas|"
     r"bananas?|plantains?|cabbage|spinach|peppers?|cucumbers?|avocados?|mangoes?|papaya|leaves|herbs?)\b", "Produce"),
]

lsUnits = ["ea", "g", "gram", "grams", "kg", "ml", "l", "litre", "litres", "liter", "liters", "cup", "cups", "tsp",
           "teaspoon", "teaspoons", "tbsp", "tablespoon", "tablespoons", "oz", "ounce", "ounces", "lb", "lbs", "pound",
           "pounds", "pinch", "pinches", "dash", "handful", "handfuls", "can", "cans", "tin", "tins", "packet",
           "packets", "bunch", "bunches", "clove", "cloves", "slice", "slices", "piece", "pieces", "sprig", "sprigs",
           "heaped", "level", "rounded", "ozs", "pint", "pints", "gill", "gills", "teaspoonful", "teaspoonfuls",
           "tablespoonful", "tablespoonfuls", "dessertspoonful", "breakfastcupful", "cupful", "quart", "quarts", "large", "medium", "small", "of", "about", "approximately", "x", "stick", "sticks"]

lsLog = []
sLogPath = os.path.join(sProject, "logs", "DbDo-makeRecipeTrail-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))


def log(sText):
    os.makedirs(os.path.dirname(sLogPath), exist_ok=True)
    with io.open(sLogPath, "a", encoding="utf-8") as oFile:
        oFile.write(datetime.datetime.now().isoformat(timespec="seconds") + "  " + sText + "\n")


def say(sText):
    print(sText)
    log("SAY " + sText)


def scriptHash():
    return hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:16]


def readJson(sPath, oDefault):
    try:
        return json.load(io.open(sPath, encoding="utf-8"))
    except Exception:
        return oDefault


def writeJson(sPath, oValue):
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    with io.open(sPath, "w", encoding="utf-8") as oFile: json.dump(oValue, oFile, ensure_ascii=False, indent=1)


def apiGet(dParams):
    """One MediaWiki API answer, as JSON, with a polite pause and three tries."""
    sUrl = sApi + "?" + urllib.parse.urlencode(dict(dParams, format="json", formatversion="2"))
    sReason = ""
    for iTry in range(1, 4):
        try:
            time.sleep(0.5)
            oRequest = urllib.request.Request(sUrl, headers={"User-Agent": sAgent})
            with urllib.request.urlopen(oRequest, timeout=iTimeout) as oAnswer:
                dAnswer = json.loads(oAnswer.read().decode("utf-8"))
            log("GET %s -- ok" % sUrl)
            return dAnswer
        except Exception as oError:
            sReason = str(oError)
            log("GET %s -- try %d failed: %s" % (sUrl, iTry, sReason))
            time.sleep(3 * iTry)
    raise IOError("Wikibooks did not answer: " + sReason)


def cachePath(sTitle):
    return os.path.join(sCache, re.sub(r"[^A-Za-z0-9]+", "_", sTitle).strip("_") + ".json")


def fetchPage(sTitle, bOffline, bRefresh):
    """The page's wikitext, categories, last revision and canonical title, from the cache or Wikibooks; None if missing."""
    sPath = cachePath(sTitle)
    dCached = readJson(sPath, None)
    if dCached and (bOffline or not bRefresh): return dCached
    if bOffline: return None
    dAnswer = apiGet({"action": "query", "titles": sTitle, "redirects": "1", "prop": "revisions|categories|info",
                      "rvprop": "content|timestamp|ids", "rvslots": "main", "cllimit": "max", "inprop": "url"})
    lPages = dAnswer.get("query", {}).get("pages", [])
    if not lPages or lPages[0].get("missing"):
        log("PAGE %s -- not on Wikibooks" % sTitle)
        writeJson(sPath, {"title": sTitle, "missing": True, "fetched": datetime.date.today().isoformat()})
        return readJson(sPath, None)
    dPage = lPages[0]
    dRevision = (dPage.get("revisions") or [{}])[0]
    dKept = {"title": dPage.get("title", sTitle), "url": dPage.get("fullurl") or sPageUrl + urllib.parse.quote(dPage.get("title", sTitle).replace(" ", "_")),
             "revision": dRevision.get("revid"), "timestamp": dRevision.get("timestamp"),
             "text": dRevision.get("slots", {}).get("main", {}).get("content", ""),
             "categories": [d.get("title", "") for d in dPage.get("categories", [])],
             "fetched": datetime.date.today().isoformat()}
    writeJson(sPath, dKept)
    return dKept


def searchTitles(sWord, bOffline):
    """Cookbook pages whose text has the word, by the API's search; [] offline."""
    if bOffline: return []
    lsTitles = []
    dAnswer = apiGet({"action": "query", "list": "search", "srsearch": sWord, "srnamespace": "102", "srlimit": "50"})
    for dHit in dAnswer.get("query", {}).get("search", []): lsTitles.append(dHit["title"])
    log("SEARCH %s -- %d pages: %s" % (sWord, len(lsTitles), "; ".join(lsTitles)))
    return lsTitles


def templateParams(sText, sName):
    """The parameters of the first {{<sName> ...}} box, as a dict, nested boxes and links respected."""
    oStart = re.search(r"\{\{\s*" + sName + r"\s*\|", sText, re.I)
    if not oStart: return {}
    i, iDepth, sBody = oStart.end(), 2, ""
    while i < len(sText) and iDepth > 0:
        if sText.startswith("{{", i): iDepth += 2; sBody += "{{"; i += 2; continue
        if sText.startswith("}}", i):
            iDepth -= 2
            if iDepth == 0: break
            sBody += "}}"; i += 2; continue
        sBody += sText[i]; i += 1
    dParams, sPart, iInner = {}, "", 0
    for c in sBody + "|":
        if c in "{[": iInner += 1
        elif c in "}]": iInner -= 1
        if c == "|" and iInner <= 0:
            if "=" in sPart: dParams[sPart.split("=", 1)[0].strip().lower()] = sPart.split("=", 1)[1].strip()
            sPart = ""
        else: sPart += c
    return dParams


def stripTemplates(sText):
    """Every {{...}} box removed, nested ones too."""
    sOut, i, iDepth = [], 0, 0
    while i < len(sText):
        if sText.startswith("{{", i): iDepth += 1; i += 2; continue
        if sText.startswith("}}", i) and iDepth > 0: iDepth -= 1; i += 2; continue
        if iDepth == 0: sOut.append(sText[i])
        i += 1
    return "".join(sOut)


def plainWiki(sText):
    """Wikitext with its boxes, pictures, categories and references gone and its links as their words."""
    sText = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", sText, flags=re.S | re.I)
    sText = re.sub(r"<!--.*?-->", "", sText, flags=re.S)
    sText = stripTemplates(sText)
    sText = re.sub(r"\[\[(?:File|Image|Category|w|wikipedia):[^\[\]]*(?:\[\[[^\]]*\]\][^\[\]]*)*\]\]", lambda m: "" if not m.group(0).lower().startswith(("[[w:", "[[wikipedia:")) else m.group(0), sText, flags=re.I)
    sText = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]|]+)\]\]", lambda m: re.sub(r"^(Cookbook|w|wikipedia):", "", m.group(1), flags=re.I), sText)
    sText = re.sub(r"\[https?://\S+ ([^\]]+)\]", r"\1", sText)
    sText = re.sub(r"\[https?://\S+\]", "", sText)
    sText = re.sub(r"__[A-Z]+__", "", sText)
    return sText


def toMarkdown(sWiki):
    """Wikitext to Markdown through Pandoc, with no wrapping; the plain text if Pandoc is missing."""
    sWiki = sWiki.strip()
    if not sWiki: return ""
    try:
        oDone = subprocess.run(["pandoc", "-f", "mediawiki", "-t", "gfm", "--wrap=none"], input=sWiki, capture_output=True,
                               text=True, encoding="utf-8", timeout=60)
        if oDone.returncode == 0: return oDone.stdout.strip()
        log("PANDOC exit %d: %s" % (oDone.returncode, (oDone.stderr or "").strip()[:300]))
    except Exception as oError:
        log("PANDOC not run: %s" % oError)
    return re.sub(r"'''?", "", sWiki)


def sections(sWiki):
    """(lead, [(heading, body)]) for the page's headings of levels 2 to 4. A deeper heading's section counts as part
    of the level-2 section above it: Kuku Paka's ingredients sit under "For the chicken" and "For the sauce", within
    Ingredients, and are its ingredients; the heading is passed on as "Ingredients: For the chicken"."""
    lParts = re.split(r"(?m)^(={2,4})\s*(.+?)\s*\1\s*$", sWiki)
    sLead = lParts[0]
    lSections, sParent = [], ""
    for i in range(1, len(lParts) - 2, 3):
        sHeading = plainWiki(lParts[i + 1]).strip()
        if len(lParts[i]) == 2: sParent = sHeading
        lSections.append((sHeading if len(lParts[i]) == 2 or not sParent else sParent + ": " + sHeading, lParts[i + 2]))
    return sLead, lSections


def minutes(sText):
    """Minutes in a time such as "1 hour 10 minutes" or "20–25 minutes" (the longer end); None when none is said."""
    if not sText: return None
    sText = sText.lower().replace("–", "-").replace("—", "-")
    iTotal, bFound = 0, False
    for sNumber, sUnit in re.findall(r"(\d+(?:\.\d+)?(?:\s*-\s*\d+(?:\.\d+)?)?)\s*(hours?|hrs?|h\b|minutes?|mins?|m\b)", sText):
        nValue = float(sNumber.split("-")[-1])
        iTotal += int(round(nValue * (60 if sUnit.startswith("h") else 1)))
        bFound = True
    return iTotal if bFound else None


def times(dSummary):
    """(prep, cook) minutes from the Recipe summary's time; a single total goes to cooking."""
    sTime = plainWiki(dSummary.get("time", "") or "")
    if not sTime: return None, None
    oPrep = re.search(r"prep(?:aration)?\s*:?\s*(.+?)(?=cook|bak|$)", sTime, re.I)
    oCook = re.search(r"(?:cook(?:ing)?|bak(?:e|ing))\s*:?\s*(.+)$", sTime, re.I)
    if oPrep or oCook: return (minutes(oPrep.group(1)) if oPrep else None), (minutes(oCook.group(1)) if oCook else None)
    return None, minutes(sTime)


def servings(dSummary):
    oMatch = re.search(r"\d+", plainWiki(dSummary.get("servings", "") or ""))
    return int(oMatch.group(0)) if oMatch else None


def ingredientName(sLine):
    """An ingredient's name from its line: no amount, unit, size or preparation; "" when nothing is left."""
    s = re.sub(r"[*_`]", "", sLine).strip()
    s = re.sub(r"\([^)]*\)", "", s)
    s = s.split(",")[0].split(";")[0]
    s = re.sub(r"^(juice|zest|rind) of\s+(.*)$", lambda m: m.group(2) + " " + m.group(1).lower(), s, flags=re.I)
    lsWords = s.replace("/", " / ").split()
    lsAll = list(lsWords)
    while lsWords:
        sWord = lsWords[0].lower().strip(".")
        if re.fullmatch(r"[\d¼½¾⅓⅔⅛⅜⅝⅞.,/–\-]+", sWord) or sWord in lsUnits or sWord in ("/", "a", "an", "some", "few"):
            lsWords.pop(0); continue
        break
    # A line that is only a unit word, such as "Cloves" in a pilau, is the ingredient itself (11 December 2026).
    if not lsWords and lsAll: lsWords = [lsAll[-1]]
    s = " ".join(lsWords).replace(" / ", "/").strip(" .-:")
    s = re.sub(r"\s+(to taste|for frying|for serving|for garnish|optional)$", "", s, flags=re.I).strip()
    s = re.sub(r"\b\d+\b", "", s).strip()
    s = re.sub(r"\s{2,}", " ", s)
    return s[:1].upper() + s[1:] if s else ""


def aisle(sName):
    for sPattern, sAisle in dAisles:
        if re.search(sPattern, sName, re.I): return sAisle
    return "Pantry"


def course(dPage, sCurated):
    if sCurated: return sCurated
    sCategories = " ".join(dPage.get("categories", [])).lower()
    for sPattern, sCourse in dCourseCategories:
        if re.search(sPattern, sCategories): return sCourse
    return "Main"


def recipeFrom(dPage, sCuisine, sCourse, dKitchen, sEnglish, sSwahili):
    """A recipe from a page, or (None, reason) when the page is not a whole recipe of its kitchen."""
    sWiki = dPage.get("text", "")
    if dPage.get("missing") or not sWiki: return None, "not on Wikibooks"
    # INCOMPLETE IS WEIGHED, A STUB IS NOT KEPT (11 December 2026). The first real build left out Coconut Rice and
    # Chicken in Coconut Curry, the coast's best-known dishes, because Wikibooks marks them incomplete -- a page may
    # still lack a photo, a time or a variation. A stub or a page up for deletion is still left out. A page marked
    # incomplete is kept when it has at least three ingredients and steps of some length, and its notes say Wikibooks
    # calls it incomplete, so a cook reads it with that in mind; otherwise it is left out, with the reason.
    oStub = re.search(r"\{\{\s*((?:recipe[- ]?)?stub|delete|speedy|prod)\b", sWiki, re.I)
    if oStub: return None, "marked {{%s}}" % oStub.group(1)
    oIncomplete = re.search(r"\{\{\s*(incomplete[^|}]*|cleanup[^|}]*)", sWiki, re.I)
    dSummary = templateParams(sWiki, r"recipe[ _]?summary")
    sLead, lSections = sections(sWiki)
    lsIngredients, sSteps, lsNotes = [], "", []
    for sHeading, sBody in lSections:
        sKey = sHeading.lower()
        if sKey.startswith("ingredient") or "ingredient" in sKey.split(":")[0]:
            lsIngredients += [plainWiki(m).strip() for m in re.findall(r"(?m)^[*#]+\s*(.+)$", sBody)]
        elif re.search(r"procedure|method|direction|instruction|preparation|steps", sKey):
            sSteps += ("\n" if sSteps else "") + plainWiki(sBody)
        elif re.search(r"note|tip|variation|serving|serve", sKey):
            lsNotes.append("## %s\n\n%s" % (sHeading, toMarkdown(plainWiki(sBody))))
    lsIngredients = [s for s in lsIngredients if s]
    if not lsIngredients: return None, "no ingredient lines under an Ingredients heading; its headings: " + ("; ".join(h for h, b in lSections) or "none")
    sStepsMd = toMarkdown(sSteps)
    if len(sStepsMd) < 40: return None, "no steps under a Procedure, Method or Directions heading; its headings: " + ("; ".join(h for h, b in lSections) or "none")
    if oIncomplete and (len(lsIngredients) < 3 or len(sStepsMd) < 200):
        return None, "marked {{%s}}, with %d ingredient lines and %d characters of steps" % (oIncomplete.group(1).strip(), len(lsIngredients), len(sStepsMd))
    # The lead's breadcrumb line ("| Kenyan Cuisine", what is left of the Cookbook's navigation box) is not the dish.
    sLeadPlain = "\n".join(s for s in plainWiki(sLead).splitlines() if not re.match(r"^\s*\|", s) and not (len(s.strip()) < 40 and "." not in s))
    sLeadMd = toMarkdown(sLeadPlain)
    sLeadText = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", re.sub(r"[*_]", "", sLeadMd)).strip()
    sLeadText = re.sub(r"\s+", " ", sLeadText.replace("Cookbook | Recipes | Ingredients | Equipment | Techniques | Cookbook Disambiguation Pages | Recipes", ""))
    lsSentences = re.findall(r"[^.!?]+[.!?]", sLeadText)
    sSummary = " ".join(s.strip() for s in lsSentences[:2]) if lsSentences else sLeadText[:300]
    sWhole = (sWiki + " " + " ".join(dPage.get("categories", []))).lower()
    iPrep, iCook = times(dSummary)
    sAttribution = ("From [%s](%s) in the Wikibooks Cookbook, by its contributors, shared under [%s](%s); "
                    "turned into Markdown for RecipeTrail.") % (dPage["title"].replace("Cookbook:", ""), dPage["url"], sLicense, sLicenseUrl)
    sName = sEnglish + (" (%s)" % sSwahili if sSwahili and sSwahili.lower() != sEnglish.lower() else "")
    sSwahiliNote = ("## Name\n\nIn Swahili, the language of the coast, this dish is called %s.\n\n" % sSwahili) if sSwahili and sSwahili.lower() != sEnglish.lower() else ""
    sCaution = "## A note on this recipe\n\nWikibooks marks this recipe as not yet finished, so check its amounts and times as you cook.\n\n" if oIncomplete else ""
    sNotes = sSwahiliNote + sCaution + "## Ingredients\n\n" + "\n".join("- " + s for s in lsIngredients) + "\n\n" + "\n\n".join(lsNotes) + ("\n\n" if lsNotes else "") + "## Source\n\n" + sAttribution
    dRecipe = {"name": sName, "summary": sSummary.strip(), "steps": sStepsMd,
               "course": sCourse, "cuisine": sCuisine, "prep_minutes": iPrep, "cook_minutes": iCook,
               "servings": servings(dSummary), "notes": sNotes,
               "tags": "\n".join([sCuisine, sCourse, "Wikibooks"] + (["Mombasa"] if sCuisine == "Swahili" and "mombasa" in sWhole else [])),
               "url": dPage["url"], "lsIngredients": lsIngredients}
    return dRecipe, ""


def fetchBook(dBook, bOffline, bRefresh):
    """A public-domain book's plain text, from the cache or Project Gutenberg; "" when it cannot be had."""
    sPath = os.path.join(sCache, "book-" + re.sub(r"[^A-Za-z0-9]+", "_", dBook["url"]).strip("_")[-60:] + ".txt")
    if os.path.isfile(sPath) and (bOffline or not bRefresh): return io.open(sPath, encoding="utf-8").read()
    if bOffline: return ""
    sReason = ""
    for iTry in range(1, 4):
        try:
            oRequest = urllib.request.Request(dBook["url"], headers={"User-Agent": sAgent})
            with urllib.request.urlopen(oRequest, timeout=iTimeout) as oAnswer: sText = oAnswer.read().decode("utf-8-sig", "replace")
            os.makedirs(sCache, exist_ok=True)
            with io.open(sPath, "w", encoding="utf-8") as oFile: oFile.write(sText)
            log("GET %s -- ok, %d characters" % (dBook["url"], len(sText)))
            return sText
        except Exception as oError:
            sReason = str(oError); log("GET %s -- try %d failed: %s" % (dBook["url"], iTry, sReason)); time.sleep(3 * iTry)
    return io.open(sPath, encoding="utf-8").read() if os.path.isfile(sPath) else ""


def bookRecipes(dBook, sText, sCuisine):
    """The wanted recipes of a numbered cookery book: "47. Yorkshire Pudding." on its own line, then ingredient lines,
    then the method, up to the next numbered heading. (recipes, left out)"""
    sText = sText.replace("\r\n", "\n")
    lHeadings = list(re.finditer(r"(?m)^[ \t]*(\d+)\.[ \t]+([A-Z][^\d\n]*?)\.?[ \t]*$", sText))
    dRecipes, lsLeftOut = {}, []
    for sTitle, sCourse in dBook["titles"].items():
        lFound = [o for o in lHeadings if o.group(2).strip().rstrip(".").lower() == sTitle.lower()]
        if not lFound: lsLeftOut.append("%s (no heading %r in %s)" % (sTitle, sTitle, dBook["book"])); continue
        oHeading = lFound[-1]
        iEnd = next((o.start() for o in lHeadings if o.start() > oHeading.end()), len(sText))
        sBody = sText[oHeading.end():iEnd]
        sBody = re.split(r"(?m)^[ \t]*(?:[IVX]+\.|CHAPTER|SECTION|\*\*\* END)", sBody)[0]
        lsIngredients, lsMethod = [], []
        for sLine in sBody.split("\n"):
            sTrim = sLine.strip()
            if not sTrim: continue
            # An ingredient: a short line that starts with an amount, as these books set them; two may share a line.
            if not lsMethod and len(sTrim) < 70 and re.match(r"^([\d½¼¾⅓]|a |an |half |one |two |pinch|little|some )", sTrim, re.I):
                lsIngredients += [s.strip() for s in re.split(r"(?<=\.)\s{2,}(?=[\d½¼¾])", sTrim) if s.strip()]
            else: lsMethod.append(sTrim)
        sMethod = " ".join(lsMethod)
        sMethod = re.sub(r"^(Method|Mode)\s*[.:,-]+\s*", "", sMethod, flags=re.I)
        if len(lsIngredients) < 2 or len(sMethod) < 40:
            lsLeftOut.append("%s (in %s: %d ingredient lines and %d characters of method, too few to be sure of it)" % (sTitle, dBook["book"], len(lsIngredients), len(sMethod)))
            log("BOOK %s body: %r" % (sTitle, sBody[:600])); continue
        lsSentences = [x.strip() for x in re.findall(r"[^.!?]+[.!?]", sMethod)]
        sSteps = "\n".join("%d. %s" % (i, x) for i, x in enumerate(lsSentences, 1)) if lsSentences else sMethod
        iCook = minutes(sMethod)
        sNotes = ("## Ingredients\n\n" + "\n".join("- " + x for x in lsIngredients) + "\n\n## Source\n\n" +
                  "From %s, a cookery book now in the public domain, as Project Gutenberg gives its text at [%s](%s). "
                  "Its amounts are in the pounds, ounces and pints of the time; its oven is described, not set by degrees." % (dBook["book"], dBook["page"], dBook["page"]))
        dRecipes[sTitle] = {"name": sTitle, "summary": "%s as made in 1905, from %s." % (sTitle, dBook["book"]),
                            "steps": sSteps, "course": sCourse, "cuisine": sCuisine, "prep_minutes": None, "cook_minutes": iCook,
                            "servings": None, "notes": sNotes, "tags": "\n".join([sCuisine, sCourse, "1905"]), "url": dBook["page"],
                            "lsIngredients": lsIngredients}
        log("RECIPE %s -- %s, from %s, %d ingredients, cook %s" % (sTitle, sCuisine, dBook["book"], len(lsIngredients), iCook))
    return dRecipes, lsLeftOut


def gather(bOffline, bRefresh):
    """The recipes of both kitchens, curated pages first, then found ones that name their kitchen."""
    dRecipes, lsLeftOut, setSeen = {}, [], set()
    for sCuisine, dKitchen in dKitchens.items():
        lCandidates = [(sTitle, tInfo, True) for sTitle, tInfo in dKitchen["pages"].items()]
        for sWord in dKitchen["search"]:
            try:
                for sTitle in searchTitles(sWord, bOffline):
                    if sTitle not in dKitchen["pages"]: lCandidates.append((sTitle, None, False))
            except Exception as oError:
                log("SEARCH %s failed: %s" % (sWord, oError))
        for sTitle, tInfo, bCurated in lCandidates:
            if sTitle in setSeen: continue
            setSeen.add(sTitle)
            try:
                dPage = fetchPage(sTitle, bOffline, bRefresh)
            except Exception as oError:
                lsLeftOut.append("%s (%s)" % (sTitle, oError)); continue
            if dPage is None: lsLeftOut.append("%s (not in the cache, and offline)" % sTitle); continue
            if not bCurated:
                if any(w in (dPage.get("text", "") or "").lower() for w in dKitchen["words"]):
                    log("CANDIDATE %s -- names %s; add it to dKitchens with its English name to include it" % (sTitle, dKitchen["place"]))
                else: log("SKIP %s -- found by search but does not name %s" % (sTitle, dKitchen["place"]))
                continue
            sCourse, sEnglish, sSwahili = tInfo
            dRecipe, sWhy = recipeFrom(dPage, sCuisine, course(dPage, sCourse), dKitchen, sEnglish, sSwahili)
            if dRecipe is None:
                lsLeftOut.append("%s (%s)" % (sTitle, sWhy)); log("LEFT OUT %s -- %s" % (sTitle, sWhy)); continue
            if dRecipe["name"].lower() in (s.lower() for s in dRecipes): continue
            dRecipes[dRecipe["name"]] = dRecipe
            log("RECIPE %s -- %s, %s, %d ingredients, prep %s, cook %s, serves %s" % (dRecipe["name"], sCuisine, dRecipe["course"],
                len(dRecipe["lsIngredients"]), dRecipe["prep_minutes"], dRecipe["cook_minutes"], dRecipe["servings"]))
        for dBook in dKitchen.get("books", []):
            sText = fetchBook(dBook, bOffline, bRefresh)
            if not sText: lsLeftOut.append("%s (the book could not be read)" % dBook["book"]); continue
            dFound, lsMissed = bookRecipes(dBook, sText, sCuisine)
            lsLeftOut += lsMissed
            for sName, dRecipe in dFound.items():
                if sName.lower() in (s.lower() for s in dRecipes): log("BOOK %s -- already found on Wikibooks, kept once" % sName); continue
                dRecipes[sName] = dRecipe
    return dRecipes, lsLeftOut


def fill(dRecipes):
    """RecipeTrail's recipes, ingredients and their links replaced by dRecipes; its defs and companions kept."""
    oDb = sqlite3.connect(sDb)
    oDb.execute("PRAGMA foreign_keys = OFF")
    oDb.execute("DELETE FROM maps WHERE tbl1 = 'recipes' AND kind = 'uses'")
    oDb.execute("DELETE FROM recipes")
    oDb.execute("DELETE FROM ingredients")
    dIngredients = {}
    for sName in sorted(dRecipes, key=str.lower):
        d = dRecipes[sName]
        sPrime = oDb.execute("INSERT INTO recipes (name, summary, steps, course, cuisine, prep_minutes, cook_minutes, servings, notes, tags, url) "
                             "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING prime",
                             (d["name"], d["summary"], d["steps"], d["course"], d["cuisine"], d["prep_minutes"], d["cook_minutes"],
                              d["servings"], d["notes"], d["tags"], d["url"])).fetchone()[0]
        setLinked = set()
        for sLine in d["lsIngredients"]:
            sIngredient = ingredientName(sLine)
            if not sIngredient: log("INGREDIENT none in %r (%s)" % (sLine, d["name"])); continue
            sKey = sIngredient.lower()
            if sKey not in dIngredients:
                dIngredients[sKey] = oDb.execute("INSERT INTO ingredients (name, category) VALUES (?, ?) RETURNING prime",
                                                 (sIngredient, aisle(sIngredient))).fetchone()[0]
            if sKey in setLinked: continue
            setLinked.add(sKey)
            oDb.execute("INSERT INTO maps (tbl1, prime1, kind, tbl2, prime2, notes) VALUES ('recipes', ?, 'uses', 'ingredients', ?, ?)",
                        (sPrime, dIngredients[sKey], sLine))
            log("INGREDIENT %r -> %s (%s)" % (sLine, sIngredient, aisle(sIngredient)))
    # The cuisine choices: the kitchens here, then the ones a person may add, alphabetical.
    lsCuisines = sorted(set(dKitchens) | {r[0] for r in oDb.execute("SELECT val FROM defs WHERE tbl = 'recipes' AND fld = 'cuisine' AND val IS NOT NULL")}, key=str.lower)
    oDb.execute("DELETE FROM defs WHERE tbl = 'recipes' AND fld = 'cuisine' AND val IS NOT NULL")
    for iOrdinal, sCuisine in enumerate(lsCuisines, 1):
        oDb.execute("INSERT INTO defs (tbl, fld, val, ordinal, descrip, src) VALUES ('recipes', 'cuisine', ?, ?, ?, 'makeRecipeTrail')",
                    (sCuisine, iOrdinal, ("The cooking of %s." % dKitchens[sCuisine]["place"]) if sCuisine in dKitchens else sCuisine))
    # The database's sentence and its facts (license and source), which the library reads.
    oDb.execute("DELETE FROM defs WHERE tbl IS NULL AND fld IS NULL AND val IS NULL")
    oDb.execute("DELETE FROM defs WHERE (tbl IS NULL OR tbl = '') AND src = 'facts'")
    oDb.execute("INSERT INTO defs (tbl, fld, val, descrip, src) VALUES (NULL, NULL, NULL, ?, 'makeRecipeTrail')",
                ("Recipes of the Swahili coast of Mombasa, Kenya, and of Yorkshire, England, from the Wikibooks Cookbook, with "
                 "their ingredients and amounts; mark the ones you mean to cook and Shopping-List says what to buy. Add your own beside them.",))
    for sName, sValue in (("license", sLicense + " for the recipes from the Wikibooks Cookbook; public domain for those from the 1905 cookery book; DbDo's MIT License for the rest"),
                          ("licenseUrl", sLicenseUrl),
                          ("notice", "Most recipes come from the Wikibooks Cookbook, written by its contributors and shared under CC BY-SA 4.0; "
                                     "a few Yorkshire ones come from The \"Ideal\" Cookery Book of 1905, in the public domain, through Project Gutenberg. "
                                     "Each recipe's notes name and link its source. Changes: turned into Markdown, and ingredients split into their own table."),
                          ("source", "The Wikibooks Cookbook, and The \"Ideal\" Cookery Book (1905) through Project Gutenberg"), ("sourceUrl", "https://en.wikibooks.org/wiki/Cookbook:Table_of_Contents")):
        oDb.execute("INSERT INTO defs (tbl, fld, val, src) VALUES (NULL, ?, ?, 'facts')", (sName, sValue))
    # TWO MARKED, so Shopping-List has rows on the shipped data (checkTemplates runs every saved search and expects rows):
    # one dish from each kitchen, the first by name, as if someone planned a meal from each.
    for sCuisine in dKitchens:
        oDb.execute("UPDATE recipes SET marked = 1 WHERE prime = (SELECT prime FROM recipes WHERE cuisine = ? ORDER BY name COLLATE NOCASE LIMIT 1)", (sCuisine,))
    oDb.commit()
    # Each saved search packed with the database is run once here and its rows logged, so a search the new recipes leave
    # empty (Quick-Meals, if no recipe takes half an hour or less) is named in this log before checkTemplates fails on it.
    for sFile, sSql in oDb.execute("SELECT name, content FROM files WHERE name LIKE '%.sql'").fetchall():
        try:
            iRows = len(oDb.execute(sSql).fetchall())
            log("SEARCH FILE %s -- %d %s" % (sFile, iRows, "row" if iRows == 1 else "rows"))
            if iRows == 0: say("RecipeTrail: %s finds nothing in the new recipes; checkTemplates will report it." % sFile)
        except Exception as oError:
            log("SEARCH FILE %s -- could not run here: %s" % (sFile, oError))
    iRecipes = oDb.execute("SELECT count(*) FROM recipes").fetchone()[0]
    iIngredients = oDb.execute("SELECT count(*) FROM ingredients").fetchone()[0]
    iLinks = oDb.execute("SELECT count(*) FROM maps WHERE kind = 'uses'").fetchone()[0]
    oDb.execute("VACUUM")
    oDb.close()
    return iRecipes, iIngredients, iLinks


def isDue(bOffline):
    dStamp = readJson(sStamp, {})
    if dStamp.get("script") != scriptHash(): return True, "the script changed"
    if not os.path.isfile(sDb): return True, "the database is missing"
    try:
        oDb = sqlite3.connect(sDb)
        iOurs = oDb.execute("SELECT count(*) FROM recipes WHERE url LIKE 'https://en.wikibooks.org/%'").fetchone()[0]
        oDb.close()
    except Exception as oError:
        return True, "the database could not be read: %s" % oError
    if iOurs == 0: return True, "it holds no Wikibooks recipes yet"
    if bOffline: return False, ""
    sLast = dStamp.get("fetched", "2000-01-01")
    if sLast < (datetime.date.today() - datetime.timedelta(days=iRefreshDays)).isoformat(): return True, "the recipes were read %s" % sLast
    return False, ""


def main(lsArgs):
    lsArgs = [s.lower() for s in lsArgs]
    lsUnknown = [s for s in lsArgs if s not in ("--due", "--offline")]
    if lsUnknown:
        print("makeRecipeTrail does not know %s. It takes --due and --offline." % ", ".join(lsUnknown))
        return 1
    bOffline = "--offline" in lsArgs
    bDue, sWhy = isDue(bOffline)
    if "--due" in lsArgs and not bDue:
        print("RecipeTrail.db is current.")
        return 0
    log("makeRecipeTrail %s, python %s, %s, cwd %s, args %s, due: %s" % (__file__, sys.version.split()[0], platform.platform(), os.getcwd(), lsArgs, sWhy or "asked"))
    try:
        dStamp = readJson(sStamp, {})
        bRefresh = not bOffline and (dStamp.get("fetched", "2000-01-01") < (datetime.date.today() - datetime.timedelta(days=iRefreshDays)).isoformat())
        say("RecipeTrail: reading recipes from the Wikibooks Cookbook%s." % (", from the cache" if not bRefresh else ""))
        dRecipes, lsLeftOut = gather(bOffline, bRefresh)
        for sCuisine in dKitchens:
            iCount = len([d for d in dRecipes.values() if d["cuisine"] == sCuisine])
            log("KITCHEN %s -- %d recipes" % (sCuisine, iCount))
            if iCount < iMinimumPerKitchen:
                raise ValueError("only %d %s %s found, fewer than %d; the database is left as it was" % (
                    iCount, sCuisine, "recipe" if iCount == 1 else "recipes", iMinimumPerKitchen))
        iRecipes, iIngredients, iLinks = fill(dRecipes)
        if lsLeftOut:
            log("LEFT OUT " + "; ".join(lsLeftOut))
            say("RecipeTrail: left out %d %s: %s." % (len(lsLeftOut), "page" if len(lsLeftOut) == 1 else "pages", "; ".join(lsLeftOut)))
        writeJson(sStamp, {"script": scriptHash(), "fetched": datetime.date.today().isoformat() if bRefresh or not dStamp.get("fetched") else dStamp["fetched"]})
        say("RecipeTrail: %d %s, %d %s, %d amounts. Log: %s" % (iRecipes, "recipe" if iRecipes == 1 else "recipes", iIngredients,
            "ingredient" if iIngredients == 1 else "ingredients", iLinks, sLogPath))
        return 0
    except Exception as oError:
        log("ERROR %s\n%s" % (oError, traceback.format_exc()))
        say("RecipeTrail.db was not filled: %s" % oError)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
