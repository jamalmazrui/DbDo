r"""makeOpenGov.py -- builds DbDo's OpenGov template: public documents on open, digital and accountable government, from
Jamal Mazrui's opengov_doc collection, one publication a record, searched by full text and sorted into topics.

WHY (14 December 2026, Jamal: "These are similar files for the opengov_doc subdirectory. I want you to consider which
each one belongs in an fts db"). His C:\docs\opengov_doc folder holds about 2,070 works with text, gathered over his years
in federal service: OMB circulars and memoranda, GAO reports, NIST and NITRD papers, GSA's HowTo.gov and DigitalGov
University guides and webinar transcripts, FCC and NTIA broadband papers, Election Assistance Commission guidance, Open
Government Partnership reports on dozens of countries, and more. Each was judged for whether its full text may be shared
in a public database, as LifeSkills' readings were that day; data\OpenGov\Selection.tsv names those
that qualify, each with its publisher and why, and notes\OpenGov\OpenGovReview.md, on this disk only, gives the verdict on
every work.

CURRENT MATERIAL ONLY (15 December 2026, Jamal: "I want the OpenGov knowledge base to only include docs that are
currently relevant and useful. It is not meant as a historical collection. It should not include clearly dated or
transitory material."). Of the 887 shareable works, 128 stay: laws and circulars still in force, lasting guides such as
GAO's design and assessment guides, plain language and usability materials, and recent broadband and digital inclusion
work. Superseded versions, reports on a past period, talks, webinars, country progress reports, and papers about the
platforms and programs of their day come out. Nine current federal works were added, for 137 in all.

    qualify      US federal government works (public domain); works whose text carries an open license (Creative
                 Commons, the Open Government Licence, a free software license), such as the UNDP-APDIP e-Primers, FLOSS Manuals books
                 and World Bank reports; Open Government Partnership reports and Benton Institute reports, public material
                 from nonprofits, shared under Jamal's standing authorization of 29 November 2026.
    left out     company white papers and marketing guides; works marked all rights reserved; other copyrighted works;
                 forms, templates, agendas and other working papers; error pages and blank covers; and works kept only
                 as a .txt, which keeps no headings or lists.

THE WORK IS docCollection's, as for AccessICT: every copy of a publication goes through the kit's bestMarkdown and the
best Markdown is kept; repeats are kept once; publications sharing half their text are linked. This script gives the
collection's description, sample searches, kinds, topics and the publishers its tags name, and limits the folder's files
to those Selection.tsv names.

WHERE. The folder: named on the command line, in the OpenGov environment variable, or C:\docs\opengov_doc. With none, the
database is kept as it is.

    scripts\makeOpenGov [folder] [--due]

Log: logs\DbDo-makeOpenGov-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import io, os, re, sys, traceback

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import docCollection
import kbCore

sName = "OpenGov"
sDefaultFolder = r"C:\docs\opengov_doc"
sSelection = os.path.join(kbCore.sProject, "data", "OpenGov", "Selection.tsv")

lKinds = [("law", r"(?i)\bact of\b|\bpublic law\b|\bPLAW\b|\bPUBLAW\b|\bUSCODE\b|\bBILLS\b|\bexecutive order\b|\bEO \d"),
          ("circular", r"(?i)\bcircular\b|\bA-\d{2,3}\b"),
          ("memorandum", r"(?i)\bmemo(randum|randa)?\b|\bM-\d\d-\d+|\bm-?\d\d-\d+"),
          ("transcript", r"(?i)transcript"),
          ("presentation", r"(?i)\bslides?\b|\bppt\b|\bpptx\b|presentation|webinar|\bignite\b|16x 9"),
          ("country report", r"(?i)\bIRM\b|\bEOTR\b|OGP EVEN|OGP ODD|progress report|end-of-term|public comment"),
          ("strategy", r"(?i)strateg|action plan|roadmap|road map|\bplan\b|blueprint|agenda for"),
          ("guide", r"(?i)\bguide|guidance|handbook|manual|playbook|toolkit|how to|primer|best practices|guidelines"),
          ("fact sheet", r"(?i)fact ?sheet|\bFAQs?\b|frequently asked"),
          ("report", r"(?i)report|study|survey|review|evaluation|analysis|white ?paper|findings|assessment")]


def kindOf(sTitle, sText):
    for sKind, sRule in lKinds:
        if re.search(sRule, sTitle or ""): return sKind
    return "publication"


lTopics = [
    ("Accessibility", "people", r"508|accessib|disabilit|window-?eyes|audio description", ["Section 508", "accessibility", "people with disabilities", "screen reader"]),
    ("Broadband and digital inclusion", "technology", r"broadband|digital (inclusion|divide|equity)|lifeline|e-rate|fiber|gigabit|connectivity|rural|BEAD|NTIA", ["broadband", "digital divide", "digital inclusion", "Lifeline"]),
    ("Budget and finance", "management", r"budget|financ|appropriation|account|audit|circular a-(11|123|129|136)|fiscal|receivable|user fees|cost", ["appropriations", "financial statements", "budget"]),
    ("Citizen engagement", "openness", r"engag|participat|dialogue|citizen|crowdsourc|public comment|outreach", ["public participation", "citizen engagement", "crowdsourcing"]),
    ("Cloud computing", "technology", r"cloud|fedramp|saas|data center", ["cloud computing", "FedRAMP", "data center"]),
    ("Customer service", "management", r"customer|contact center|top tasks|service level|experience", ["customer service", "customer experience", "contact center"]),
    ("Cybersecurity and privacy", "technology", r"cyber|secur|privacy|identity|FISMA|PIV|NSTIC|theft", ["cybersecurity", "privacy", "FISMA", "identity theft"]),
    ("Data and open data", "openness", r"\bdata\b|data\.gov|big data|metadata|statistic|analytics", ["open data", "Data.gov", "big data", "metadata"]),
    ("Digital government", "technology", r"e-?gov|digital (government|services|strategy)|web|website|mobile|howto\.gov|usa\.gov", ["e-government", "digital government", "website", "mobile"]),
    ("Elections and voting", "openness", r"elect|vot|poll worker|HAVA|EAC\b", ["election", "voting system", "poll worker", "Help America Vote Act"]),
    ("Information and records", "management", r"records|FOIA|freedom of information|archiv|information management|paperwork|digital preservation", ["Freedom of Information Act", "records management", "Paperwork Reduction Act"]),
    ("Innovation, prizes and challenges", "openness", r"prize|challenge|innovat|competes|hackathon|citizen science", ["prize competition", "Challenge.gov", "innovation", "citizen science"]),
    ("IT management", "management", r"\bIT\b|information technology|clinger|CIO|enterprise architecture|\bFEA\b|agile|shared services|acquisition|capital", ["Clinger-Cohen", "enterprise architecture", "chief information officer", "agile"]),
    ("Open government", "openness", r"open gov|OGP|IRM|transparen|accountab|national action plan|open government partnership", ["Open Government Partnership", "transparency", "accountability", "national action plan"]),
    ("Open source and open content", "technology", r"open source|FOSS|FLOSS|free software|open content|creative commons|copyright|licens", ["open source", "free software", "Creative Commons", "copyright"]),
    ("Plain language", "people", r"plain (language|writing)|writing|style guide|everyday words", ["plain language", "Plain Writing Act", "style guide"]),
    ("Procurement", "management", r"procure|acquisition|contract|purchas|A-76|statement of work|FAR\b", ["procurement", "acquisition", "contracting"]),
    ("Regulation and policy", "management", r"regulat|rulemak|flexibility act|A-4\b|EO 12866|policy", ["regulation", "rulemaking", "Regulatory Flexibility Act", "cost-benefit"]),
    ("Research and development", "technology", r"NITRD|research and development|\bR ?& ?D\b|R and D|science and technology|OSTP|PCAST|cyber-physical|high-confidence", ["research and development", "NITRD", "PCAST", "OSTP"]),
    ("Social media", "technology", r"social media|twitter|facebook|blog|wiki|youtube|flickr|tumblr|pinterest|foursquare|video", ["social media", "Twitter", "Facebook", "blog"]),
    ("Telework", "people", r"telework|remote", ["telework", "remote work"]),
    ("Usability and user experience", "people", r"usab|user (experience|centered|interface)|ux\b|test plan|wireframe|information architecture|persona", ["usability testing", "user experience", "information architecture"]),
    ("Workforce", "people", r"workforce|hiring|recruit|retention|talent|employee|human capital|position description|federal employees", ["federal workforce", "hiring", "human capital"]),
]

dTags = {"Office of Management and Budget": "OMB", "Government Accountability Office": "GAO", "General Accounting Office": "GAO",
         "National Institute of Standards and Technology": "NIST", "Networking and Information Technology Research and Development": "NITRD",
         "Office of Science and Technology Policy": "OSTP", "General Services Administration": "GSA", "Office of Personnel Management": "OPM",
         "Merit Systems Protection Board": "MSPB", "Election Assistance Commission": "EAC", "Federal Communications Commission": "FCC",
         "National Telecommunications and Information Administration": "NTIA", "Congressional Research Service": "CRS",
         "Environmental Protection Agency": "EPA", "Department of Veterans Affairs": "VA", "Department of Agriculture": "USDA",
         "National Archives and Records Administration": "National Archives", "Department of Homeland Security": "DHS",
         "Department of Health and Human Services": "HHS", "Department of Education": "Education", "Department of Justice": "Justice",
         "Department of Defense": "Defense", "National Science Foundation": "NSF", "National Aeronautics and Space Administration": "NASA",
         "Small Business Administration": "SBA", "Open Government Partnership": "OGP", "Independent Reporting Mechanism": "OGP",
         "World Bank": "World Bank", "United Nations": "United Nations", "Asia-Pacific Development Information Programme": "UNDP-APDIP",
         "FLOSS Manuals": "FLOSS Manuals", "Benton Institute": "Benton", "Benton Foundation": "Benton", "Organisation for Economic": "OECD",
         "Commonwealth of Australia": "Australian Government", "Crown copyright": "UK Government"}

dSpec = {"about": "Current public documents on open, digital and accountable government: laws and circulars in force, such as the Freedom of Information Act and OMB's M-23-22 on a digital-first public experience; lasting guides from GAO, NIST, the National Archives and others; plain language and usability materials; Open Government Partnership guidance; and recent broadband and digital inclusion work. Each is a US government work, openly licensed, or nonprofit public material.",
         "samples": ["\"open data\"", "\"plain language\" OR \"plain writing\"", "NEAR(prize challenge, 5)", "\"Freedom of Information\" OR FOIA", "\"Section 508\""],
         "fnKind": kindOf, "lTopics": lTopics, "dTags": dTags,
         "sTagsSentence": "The agencies and bodies the publication's text names, by their short names, one a line.",
         "dDescriptions": {
             ("pubs", "kind"): "What sort of publication it is, from its title: circular, country report, fact sheet, guide, law, memorandum, presentation, report, strategy, transcript, or publication when the title names none of those.",
             ("topics", "category"): "Which of five groups the topic is in: management, openness, people, technology."},
         "dFacts": {"license": "Public domain US government works, openly licensed works, and nonprofit public material, each under its own terms",
                    "notice": "OpenGov holds current public documents from the opengov_doc collection: US federal government works, which are in the public domain in the United States; works whose own text gives an open license, which applies to each; and public reports of the Open Government Partnership and the Benton Institute, shared for their public purpose. Company papers, works marked all rights reserved, and dated or transitory material are left out.",
                    "source": "Jamal Mazrui's opengov_doc collection", "sourceUrl": "https://github.com/JamalMazrui/DbDo"}}


def stemKey(sName):
    """A file's name without its extensions or a download's -001, so every copy of one work matches its listed file."""
    sStem = os.path.splitext(sName)[0] if not sName.lower().endswith(".txt") else sName[:-4]
    sStem = re.sub(r"\.(docx?|pdf|pub|indd|qxd|qxp|fm|eps|tex|wpd|psf|docm|pptx?|tif|d|indb|book|dvi|p65|key|xlsx?)$", "", sStem, flags=re.I)
    sStem = re.sub(r"(?i)[ -]?(001|002|003|01)$", "", sStem)
    sStem = re.sub(r"(?i) (doc|docx|pdf|tex|indd)$", "", sStem)
    return re.sub(r"[^a-z0-9]", "", sStem.lower())


def selection():
    """{key: row} from data\\OpenGov\\Selection.tsv."""
    dOut = {}
    with io.open(sSelection, encoding="utf-8-sig") as oFile:
        lsLines = oFile.read().splitlines()
    for sLine in lsLines[1:]:
        lsParts = sLine.split("|")
        if len(lsParts) >= 4: dOut[lsParts[0]] = {"file": lsParts[1], "publisher": lsParts[2], "rights": lsParts[3]}
    return dOut


def folderOf(lsArgs):
    for sPlace in [s for s in lsArgs if not s.startswith("--")] + [os.environ.get(sName, ""), sDefaultFolder]:
        if sPlace and os.path.isdir(sPlace): return os.path.abspath(sPlace)
    return ""


def main(lsArgs):
    bDue = "--due" in [s.lower() for s in lsArgs]
    oKb = kbCore.Builder(sName, sName, __file__)
    sFolder = folderOf(lsArgs)
    if not sFolder:
        print("OpenGov: no opengov_doc folder was found (named on the command line, in the OpenGov environment variable, or %s), so OpenGov.db was kept as it is." % sDefaultFolder)
        return 0
    dPick = selection()
    lsAll = docCollection.sourceFiles(sFolder)
    oKb.lsSources = [s for s in lsAll if stemKey(os.path.basename(s)) in dPick] + [sSelection]
    if bDue and not oKb.isDue(docCollection.kitModules() + [os.path.abspath(docCollection.__file__)]): return 0
    oKb.lsSources = oKb.lsSources[:-1]
    oKb.startLog()
    setFound = {stemKey(os.path.basename(s)) for s in oKb.lsSources}
    lsMissing = sorted(d["file"] for k, d in dPick.items() if k not in setFound)
    oKb.log("settings: due=%s; folder %s; %s in the folder, %s chosen by Selection.tsv for %s; %s listed but not found%s" % (
        bDue, sFolder, kbCore.plural(len(lsAll), "readable file"), kbCore.plural(len(oKb.lsSources), "file"), kbCore.plural(len(dPick), "work"),
        kbCore.plural(len(lsMissing), "work"), (": " + "; ".join(lsMissing[:40])) if lsMissing else ""))
    if lsMissing: oKb.say("OpenGov: %s in Selection.tsv not found in %s; the log names them." % (kbCore.plural(len(lsMissing), "work is", "works are"), sFolder))
    if not oKb.lsSources:
        oKb.say("OpenGov: none of the chosen files is in %s, so OpenGov.db was kept as it is." % sFolder)
        return 0
    try:
        return docCollection.build(oKb, dSpec)
    except Exception:
        oKb.log("ERROR " + traceback.format_exc())
        oKb.say("OpenGov.db could not be built; the log says why: %s" % oKb.sLogPath)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
