r"""makeAliMazrui.py -- builds templates\AliMazrui\AliMazrui.db from the Ali Mazrui Sharable Collection: writings by
and about Ali Al'Amin Mazrui (1933-2014), political scientist, one a record, each with the best Markdown any of its
files gives, searchable by full text, sorted by kind and linked to the subjects they treat.

WHY (3 December 2026, Jamal: "Create AliMazrui.db, containing a knowledge base of material by and about Ali Mazrui (my
father). Find the best Markdown, use FTS, etc."). Jamal shares his father's writings as the GitHub repository
JamalMazrui/AliMazrui, under CC BY-ND 4.0: essays and lectures on Africa, Islam, culture and politics; the thirty or so
annual family newsletters written from Ann Arbor and Binghamton from 1979 to 2010; the newsletters of the Institute of
Global Cultural Studies and of AMCHES; a few personal poems; and biographies, tributes, bibliographies and studies by
others. Each is kept as a PDF, with an .htm and a .txt made from it. docCollection does the work: every copy of a
document goes to the kit's bestMarkdown, and the copy that keeps the most structure with the fewest defects gives the
body. CC BY-ND allows exactly this: a change of format is not an adaptation, and the license travels in the facts.

    pubs    one row a document: title, kind, headings, words, body (Markdown), plain_text, tags (the leaders and thinkers
            its text names, one a line), url (the PDF in the public repository)
    topics  one row a subject, such as the triple heritage, Islam or Pan-Africanism, linked by maps to the documents
            about it (its title says so) and those that name it often

THE KIND is read from the title only, never guessed from the text: family newsletter ("Newsletter 07, Eve of 1985"),
center newsletter (IGCS and AMCHES), poem, life and legacy (a title naming him or his family, a biography, tribute,
résumé or bibliography), and essay for the rest. Life and legacy is about its subject, not its author, since several such
documents are his own.

WHERE. The collection's folder: named on the command line, else the AliMazrui environment variable, else AliMazrui at a
drive's root -- a clone of github.com/JamalMazrui/AliMazrui. With none, the build clones it once into data\AliMazrui,
and later builds pull what is new; --offline never clones, and keeps the database as it is.

    scripts\makeAliMazrui [folder] [--due] [--offline]

The log goes to logs\DbDo-makeAliMazrui-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import os, re, sys

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import docCollection

# The kinds a document may be, by its title; the first rule that fits wins.
lKinds = [("family newsletter", r"(?i)^newsletter \d|newsletters$"),
          ("center newsletter", r"(?i)^(IGCS News|AMCHES)"),
          ("poem", r"(?i)^poem\b"),
          ("life and legacy", r"(?i)mazrui|^bio(graphy)?\b|\bbiography\b|tribute|curriculum vitae|resume|obituary|^a great man|"
                              r"^the ancestors|in pursuit of personal excellence")]

# (name, category, title rule, terms). A title that matches the rule makes the document about the topic; a document
# that names one of the terms three times or more mentions it. Categories, alphabetical: idea, life, place, religion, society.
lTopics = [
    ("Africa's universities and scholars", "society", r"universit|education|academy|scholar|intellectual|curriculum", ["university", "universities", "intellectuals", "higher education"]),
    ("Colonialism and its legacy", "idea", r"colonial|imperialism|independence|re-naming", ["colonialism", "colonial rule", "imperialism", "decolonization"]),
    ("Culture and civilization", "idea", r"cultur|civiliz|beauty|floral|muse of", ["culture", "civilization", "civilisation"]),
    ("Democracy and protest", "society", r"democra|uprising|awakening|unrest|arab spring", ["democracy", "democratization", "pro-democracy"]),
    ("Family and personal life", "life", r"^newsletter \d|family|ancestors|re-incarnation|dynasty|self-portrait|jubilee", ["my family", "our family", "grandchildren", "birthday"]),
    ("Globalization", "idea", r"globali|glocali|global university", ["globalization", "globalisation", "globalizing"]),
    ("Islam and Muslims", "religion", r"islam|muslim|shari|ummah|boko|rumi|iiit", ["Islam", "Muslim", "Muslims", "Islamic"]),
    ("Justice and the law", "society", r"\blaw\b|judiciary|justice|nuremberg|shari", ["rule of law", "judiciary", "justice", "constitution"]),
    ("Kenya and East Africa", "place", r"kenya|mombasa|swahili|uswahili|east africa", ["Kenya", "Mombasa", "Swahili", "Kiswahili", "East Africa"]),
    ("Language", "society", r"language|uswahili|swahili|what's in a name|african names", ["language", "languages", "English language", "Swahili"]),
    ("Nigeria", "place", r"nigeria|okigbo|things fall apart", ["Nigeria", "Nigerian"]),
    ("Pan-Africanism", "idea", r"pan-african|nkrumah|\boau\b|global africa", ["Pan-Africanism", "Pan-African", "Nkrumah", "African Union", "Organization of African Unity"]),
    ("Peace and war", "society", r"peace|\bwar\b|peacekeeping|guantanamo", ["peace", "war", "peacekeeping", "violence"]),
    ("Petroleum and power", "society", r"petroleum|\boil\b", ["petroleum", "oil"]),
    ("Race, slavery and emancipation", "society", r"racism|slave|emancipation|black experience|reparation|abolition", ["racism", "slavery", "slave trade", "reparations", "emancipation"]),
    ("The Arab world", "place", r"\barab", ["Arab", "Arabs", "Arabic"]),
    ("The triple heritage", "idea", r"triple heritage", ["triple heritage", "The Africans"]),
    ("The United States", "place", r"united states|america|obama|monroe", ["United States", "America", "American"]),
    ("Uganda", "place", r"uganda|obote", ["Uganda", "Makerere", "Obote", "Idi Amin"]),
]

# The leaders and thinkers a text may name, and the tag each gives; a document gets the tag when its text names them.
dPeople = {"Achebe": "Chinua Achebe", "Idi Amin": "Idi Amin", "Barkan": "Joel Barkan", "Ibn Khaldun": "Ibn Khaldun",
           "Huntington": "Samuel Huntington", "Kenyatta": "Jomo Kenyatta", "Mandela": "Nelson Mandela", "Nkrumah": "Kwame Nkrumah",
           "Nyerere": "Julius Nyerere", "Obama": "Barack Obama", "Obote": "Milton Obote", "Okigbo": "Christopher Okigbo",
           "Walter Rodney": "Walter Rodney", "Senghor": "Leopold Senghor", "Soyinka": "Wole Soyinka", "Gandhi": "Mahatma Gandhi"}


def kindOf(sTitle, sText):
    """What sort of document it is, from its title alone."""
    for sKind, sRule in lKinds:
        if re.search(sRule, sTitle or ""): return sKind
    return "essay"


dSpec = {"about": ("Writings by and about Ali Al'Amin Mazrui (1933-2014), political scientist: his essays and lectures on Africa, Islam, "
                   "culture and politics, his annual family newsletters, his centers' newsletters, a few poems, and biographies and "
                   "tributes by others, from the Ali Mazrui Sharable Collection shared by his son, Jamal Mazrui. Start in pubs."),
         "samples": ["\"triple heritage\"", "Nkrumah", "NEAR(Islam Africa, 10)", "Binghamton", "\"counter-penetration\""],
         "fnKind": kindOf, "fnFirst": lambda sTitle: 0 if re.match(r"(?i)newsletter \d", sTitle or "") else 1, "lTopics": lTopics, "dTags": dPeople,
         "dFacts": {"license": "CC BY-ND 4.0", "licenseUrl": "https://creativecommons.org/licenses/by-nd/4.0/",
                    "notice": ("The Ali Mazrui Sharable Collection, distributed by his son, Jamal Mazrui, under CC BY-ND 4.0. Each document "
                               "is converted to Markdown for reading by ear or by touch, a change of format only; its PDF in the repository "
                               "is the document as published."),
                    "source": "The Ali Mazrui Sharable Collection, by Jamal Mazrui", "sourceUrl": "https://github.com/JamalMazrui/AliMazrui"},
         "sTagsSentence": "The leaders and thinkers the document's text names, one a line.",
         "dDescriptions": {
             ("pubs", "kind"): "What sort of document it is: essay, family newsletter, center newsletter, poem, or life and legacy (on him and his family, by him or by others). Control+F2 lists them.",
             ("pubs", "url"): "The document as published, a PDF, from the public AliMazrui repository on GitHub."}}


def sourceArgs(lsArgs):
    """The arguments for docCollection: as given, or, when no clone of the collection is named or found, a shallow clone
    made into data\\AliMazrui, since a build fetches what it needs (Jamal's rule of 10 September 2026)."""
    import string, subprocess
    bOffline = "--offline" in [s.lower() for s in lsArgs]
    if [s for s in lsArgs if not s.startswith("--")]: return lsArgs
    lsPlaces = ([os.environ["AliMazrui"]] if os.environ.get("AliMazrui") else []) + [d + ":\\AliMazrui" for d in string.ascii_uppercase]
    if any(os.path.isdir(s) and docCollection.sourceFiles(s) for s in lsPlaces): return lsArgs
    sClone = os.path.join(docCollection.kbCore.sProject, "data", "AliMazrui")
    if not docCollection.sourceFiles(sClone) and not bOffline:
        print("AliMazrui: cloning github.com/JamalMazrui/AliMazrui into %s, once, about 150 MB." % sClone)
        try:
            oRun = subprocess.run(["git", "clone", "--depth", "1", "https://github.com/JamalMazrui/AliMazrui.git", sClone], capture_output=True, text=True, timeout=1800)
            print("AliMazrui: git clone exit code %d%s" % (oRun.returncode, (": " + oRun.stderr.strip()[-300:]) if oRun.returncode else ""))
        except Exception as oError:
            print("AliMazrui: git clone could not run: %s" % oError)
    elif docCollection.sourceFiles(sClone) and not bOffline and "--due" in [s.lower() for s in lsArgs]:
        try: subprocess.run(["git", "-C", sClone, "pull", "--ff-only", "--quiet"], capture_output=True, timeout=600)
        except Exception: pass
    return lsArgs + [sClone] if docCollection.sourceFiles(sClone) else lsArgs


if __name__ == "__main__":
    sys.exit(docCollection.run("AliMazrui", dSpec, [s for s in sourceArgs(sys.argv[1:]) if s.lower() != "--offline"], __file__, "writings"))
