r"""makeAccessICT.py -- builds DbDo's AccessICT template: Jamal Mazrui's Access ICT collection of free guidance on accessible
information and communication technology, one publication a record, searched by full text and sorted into topics.

WHY (29 November 2026, Jamal: "also create public AccessICT.db with fts"). Access ICT, his GitHub repository of more than
300 free documents -- guides, checklists, toolkits, standards, playbooks and help compendia, each kept as published
(.docx, .epub, .xlsx or .pdf) and as an .htm made from it -- covers web, document, mobile and desktop accessibility,
assistive technology, captions and audio description, laws and procurement, education, meetings and more. As a database,
every publication can be found by any word, filtered by kind, and listed by topic. It ships with DbDo, as
DisabilityEmployment does: the documents are free guidance, each linked to its public copy.

THE WORK IS docCollection's, as for DisabilityEmployment: every copy of a publication goes through the
kit's bestMarkdown and the best Markdown is kept; repeats are kept once; publications sharing half their text are linked.
This script gives the collection's description, sample searches, kinds and topics:

    kind     from the title: checklist, compendium, guide, handbook, letter, playbook, report, standard, template, toolkit,
             or publication when the title names none of those.
    topics   the 17 subject areas the collection's ReadMe lists, made into 30 topics in six categories, each linked to the
             publications its title names (about) and to those that use its terms three or more times (mentions).

WHERE. The AccessICT folder: named on the command line, the AccessICT environment variable, or AccessICT at a drive's root
(a clone of the repository). With none, the database is kept as it is.

    scripts\makeAccessICT [folder] [--due]

Log: logs\DbDo-makeAccessICT-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import os, re, sys

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import docCollection

# KINDS, first match wins, from the title. "Guide" is checked late, since many titles are "Checklist ... Guide" or
# "Toolkit ... Guide", where the first word says more.
lKinds = [("compendium", r"(?i)\bcompendium\b"),
          ("letter", r"(?i)\bdear colleague\b|\bfact ?sheet\b"),
          ("checklist", r"(?i)\bchecklist|\bcheck\b|test cases|criteria\b|\bmanual checks\b"),
          ("playbook", r"(?i)\bplaybook\b|\bworkbook\b"),
          ("template", r"(?i)\btemplate\b|\bform\b(?!s)|\bVPAT\b"),
          ("toolkit", r"(?i)\btoolkit\b|\btool kit\b"),
          ("standard", r"(?i)\bstandards?\b|\bregulations?\b|\bEN 301 549\b|\bconvention on\b|\bprotocol\b|\bguidelines\b"),
          ("report", r"(?i)\breport\b|\bstate of\b|\bproceedings\b|\bindex\b"),
          ("handbook", r"(?i)\bhandbook\b|\bmanual\b"),
          ("guide", r"(?i)\bguide\b|\bguidance\b|\bhow to\b|\bintroduction\b|\btutorial\b|\bbest practices\b")]


def kindOf(sTitle, sText):
    for sKind, sRule in lKinds:
        if re.search(sRule, sTitle or ""): return sKind
    return "publication"


# TOPICS: (name, category, title rule, terms). The ReadMe's areas, split where one area holds two different needs (its
# "videos, text captions, and audio descriptions" is three topics here, since a describer and a captioner look apart).
lTopics = [
    ("AI and emerging technology", "technology", r"chatgpt|claude|gemini|emerging tech|internet of things|\bAI\b|artificial intelligence|extended reality", ["artificial intelligence", "machine learning", "virtual reality", "augmented reality"]),
    ("App help", "technology", r"compendium|tutorial|user guide|setup guide|quick sheet|what'?s new|complete guide|getting the most|using nvda|mastering", ["keyboard shortcut", "settings menu"]),
    ("Assistive technology", "technology", r"assistive tech|accessible computer|built-in accessibility|ipad and accessibility|microsoft accessibility|access technology|older adults|seniors|tools for mathematics", ["assistive technology", "screen magnifier", "magnification"]),
    ("Audio description", "documents and media", r"audio description|describ(ing|ers?)|image description|complex images", ["audio description", "described video", "alt text", "alternative text"]),
    ("Blindness and low vision", "disabilities", r"blind|vision|low vision|tactile|braille|clear print|large print|nonvisual", ["blind", "low vision", "braille", "visually impaired"]),
    ("Built environment and travel", "people and places", r"built environment|facilities|signage|transportation|travel|disaster|emergency", ["built environment", "transportation", "wayfinding", "emergency"]),
    ("Captions and subtitles", "documents and media", r"caption|subtitl", ["caption", "subtitle", "transcript"]),
    ("Cognitive and learning disabilities", "disabilities", r"cognitive|learning disabilit|IDD|easy read|ADHD", ["cognitive", "learning disability", "intellectual disability", "dyslexia"]),
    ("Data, charts and math", "documents and media", r"chart|data visuali|mathemat|physics|STEM|latex|brailler|analytical", ["data visualization", "chart", "MathML", "equation"]),
    ("Deaf and hard of hearing", "disabilities", r"deaf|hearing", ["deaf", "hard of hearing", "sign language"]),
    ("Desktop software", "development", r"software|windows applications|UWP|vscode|dragon|desktop", ["desktop application", "Windows application", "keyboard focus"]),
    ("Disability etiquette and language", "people and places", r"etiquette|interacting with people|report about people|customer service|social and medical models|face of disability|disabled in britain", ["etiquette", "person-first", "people with disabilities"]),
    ("Education", "people and places", r"educat|learning|teaching|student|school|syllabus|course|curricul|UDL|assessment|instructional|faculty|higher ed|academic|itunes u", ["student", "faculty", "classroom", "universal design for learning"]),
    ("Gaming", "technology", r"gam(er|ing)", ["game", "gaming", "player"]),
    ("Justice and rights", "law and management", r"prison|bars|incarcerat|correctional|restraint|seclusion|rights|surrogate consent", ["civil rights", "discrimination", "Section 504"]),
    ("Laws and standards", "law and management", r"section 508|\b508\b|\bADA\b|AODA|EN 301 549|european accessibility act|convention on the rights|rights laws|section 504|regulation|\bstandards?\b", ["Section 508", "ADA", "EN 301 549", "AODA", "European Accessibility Act"]),
    ("Libraries, museums and the arts", "people and places", r"librar|museum|works of art|performing arts|publishing|ebook|print design|graphic design|metadata", ["library", "museum", "EPUB", "publisher"]),
    ("Management and policy", "law and management", r"maturity|polic(y|ies)|strategic|business|hiring|interview questions|executive guide|equality index|state of (digital )?accessibility|SOAR|service catalog|marketing|playbook for digital inclusion|digital inclusion", ["maturity model", "accessibility policy", "governance", "accessibility program"]),
    ("Meetings and events", "people and places", r"meeting|event|conference|presentation and poster|trainings?\b", ["meeting", "event", "conference", "webinar"]),
    ("Mobile apps", "development", r"\biOS\b|android|mobile|ipad|iphone|echo|alexa", ["iOS", "Android", "mobile app", "touch screen"]),
    ("Office documents", "documents and media", r"\bword\b|powerpoint|excel|office|onenote|spreadsheet|documents?\b|syllabus|forms in", ["Microsoft Word", "PowerPoint", "Excel", "accessibility checker"]),
    ("PDF", "documents and media", r"\bPDF|matterhorn|acrobat|PAC\b", ["PDF", "tagged PDF", "PDF/UA"]),
    ("Plain language", "documents and media", r"plain language|plain english|easy read|clear print|read aloud", ["plain language", "reading level"]),
    ("Procurement", "law and management", r"procur|VPAT|HECVAT|vendor|contract language|conformance to ICT", ["procurement", "VPAT", "ACR", "vendor"]),
    ("Screen readers", "technology", r"screen reader|NVDA|JAWS|narrator|voiceover|braille_display|braille display|using nvda", ["screen reader", "JAWS", "NVDA", "VoiceOver", "Narrator"]),
    ("Social media and video", "documents and media", r"social media|video|youtube|multimedia|audio guidelines|marketing", ["social media", "video", "YouTube"]),
    ("Switch and voice control", "technology", r"switch|voice control|dragon|dictation", ["switch access", "switch control", "voice control", "speech recognition"]),
    ("Testing and auditing", "development", r"test|audit|checklist|trusted tester|evaluation|heuristic|conformance|manual checks|insights|checker|usability scale|UTAP", ["accessibility testing", "audit", "Trusted Tester", "automated testing"]),
    ("Universal design", "development", r"universal design|universally designed|inclusive design|inclusive toolkit|universal instructional", ["universal design", "inclusive design"]),
    ("Web design and development", "development", r"\bweb\b|website|HTML|ARIA|pattern|\bSPA\b|single page|navigation menus|web maps|WCAG|online design|accessibility tree|style guide|developers", ["WCAG", "ARIA", "HTML", "website", "web page"]),
]

dSpec = {"about": "Free guidance on accessible information and communication technology (ICT), from Jamal Mazrui's Access ICT collection: guides, checklists, toolkits, standards and playbooks on web, document, mobile and desktop accessibility, assistive technology, media, law, procurement and education, linked to the topics they cover.",
         "samples": ["\"screen reader\"", "VPAT OR \"accessibility conformance report\"", "NEAR(alt text, 5)", "caption* AND \"audio description\"", "\"Section 508\""],
         "fnKind": kindOf, "lTopics": lTopics,
         "dDescriptions": {
             ("pubs", "kind"): "What sort of publication it is, from its title: checklist, compendium, guide, handbook, letter, playbook, report, standard, template, toolkit, or publication when the title names none of those.",
             ("pubs", "tags"): "The agencies and bodies the publication's text names, by their short names, one a line.",
             ("topics", "category"): "Which of six groups the topic is in: development, disabilities, documents and media, law and management, people and places, or technology."}}


if __name__ == "__main__":
    sys.exit(docCollection.run("AccessICT", dSpec, sys.argv[1:], __file__))
