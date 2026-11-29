r"""makeDisabilityEmployment.py -- builds templates\DisabilityEmployment\DisabilityEmployment.db from the Disability
Employment collection: federal and federally funded publications on the employment of people with disabilities, one a
record, each with the best Markdown any of its files gives, searchable by full text, and linked to the conditions they
are about.

WHY (28 November 2026, Jamal: "Give me DisabilityEmployment.db. This one should be public."). In February 2019 Jamal
gathered publications of the Departments of Education, Health and Human Services, Justice and Labor, the EEOC, the
National Council on Disability, OPM and Social Security on hiring, accommodating, advancing and keeping workers with
disabilities, and shared them as a GitHub repository, each as a Word document or PDF beside an .htm made from it. As
government works they are free to share, so the database ships with DbDo.

The work is docCollection's: every copy of a publication -- the .doc, .docx, .pdf and .htm -- is converted by the kit's
bestMarkdown, and the copy that keeps the most structure with the fewest defects gives the body. Control+Shift+U opens
the publication as published, from the public repository.

CONDITIONS AND KINDS (29 November 2026, Jamal: "Figure out how to best combine this content with existing content in
DisabilityEmployment.db. Create or merge tables as needed, avoiding redundancy, maximizing the value of the set of tables
and their relationships (via mappings)."). He added about 60 publications of the Job Accommodation Network (JAN), the
Employer Assistance and Resource Network (EARN) and others, many of them on one condition. Two things now make the
collection easier to use:

    conditions  one row a disability or condition that the collection's guides address, such as Blindness or Lupus:
                its name, its category (one of ten, such as hearing or mental health), its other names in tags, one a
                line, and how many publications are about it or mention it. url opens its guide as published.
    maps        each condition is linked to publications: about, for the guide on that condition (JAN's "Employees
                with ..." series and the like); mentions, for a publication that names the condition, or one of its other
                names, at least three times. A condition's record leads to everything written on it, and a
                publication's record to the conditions it covers.
    pubs.kind   what sort of publication each is: checklist, form, job description, publication, slides, transcript or
                worksheet, from its title and opening, so a filter on kind finds every form or every checklist.

The conditions are a fixed list here, not guessed from titles: each one's name, category and other names were chosen
to read well and to match how its guide speaks of it. A condition whose guide is not in the collection is left out, and
the log names it.

WHERE. The collection's folder: named on the command line, else the DisabilityEmployment environment variable, else
DisabilityEmployment at a drive's root -- a clone of github.com/JamalMazrui/DisabilityEmployment. With none, the
database is kept as it is, so the build goes on.

    scripts\makeDisabilityEmployment [folder] [--due]

The log goes to logs\DbDo-makeDisabilityEmployment-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import os, re, sys

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import docCollection
import kbCore

# (name, category, guide titles, other names). A guide title is matched without regard to case; the other names are
# what a publication may call the condition, for the mentions links. Categories, alphabetical: chronic health,
# cognitive, hearing, life circumstance, mental health, mobility, neurological, sensitivity, speech, vision.
lConditions = [
    ("Addison's Disease", "chronic health", ["Employees with Addison s Disease"], ["Addison's disease", "Addison disease"]),
    ("Aging", "life circumstance", ["Employees who are Aging"], ["older workers", "aging workforce"]),
    ("Albinism", "vision", ["Employees with Albinism"], ["albinism"]),
    ("Alcoholism", "mental health", ["Employees with Alcoholism"], ["alcoholism", "alcohol use disorder"]),
    ("Alzheimer's Disease", "cognitive", ["Employees with Alzheimer s Disease"], ["Alzheimer's", "Alzheimer"]),
    ("Amputation", "mobility", ["Employees with Amputation", "Employees with a Hand Amputation"], ["amputation", "amputee"]),
    ("Amyotrophic Lateral Sclerosis (ALS)", "neurological", ["Employees with Amyotrophic Lateral Sclerosis ALS Lou Gehrig s Disease"], ["amyotrophic lateral sclerosis", "ALS", "Lou Gehrig"]),
    ("Anxiety Disorder", "mental health", ["Employees with Anxiety Disorder"], ["anxiety disorder", "panic disorder"]),
    ("Arthritis", "chronic health", ["Employees with Arthritis"], ["arthritis"]),
    ("Ataxia", "neurological", ["Employees with Ataxia"], ["ataxia"]),
    ("Attention Deficit Hyperactivity Disorder (ADHD)", "cognitive", ["Employees with Attention Deficit Hyperactivity Disorder (ADHD)"], ["ADHD", "attention deficit"]),
    ("Auditory Processing Disorder", "cognitive", ["Employees with Auditory Processing Disorder"], ["auditory processing disorder"]),
    ("Autism", "cognitive", ["Employees with Autism Spectrum Disorder", "Autism at Work Playbook"], ["autism", "autistic", "Asperger"]),
    ("Back Impairments", "mobility", ["Employees with Back Impairments"], ["back impairment", "back pain"]),
    ("Bipolar Disorder", "mental health", ["Employees with Bipolar Disorder"], ["bipolar"]),
    ("Bladder Impairments", "chronic health", ["Employees with Bladder Impairments"], ["bladder", "incontinence"]),
    ("Bleeding Disorders", "chronic health", ["Employees with Bleeding Disorders"], ["bleeding disorder", "hemophilia"]),
    ("Blindness", "vision", ["Employees with Blindness"], ["blind", "blindness", "visually impaired", "visual impairment"]),
    ("Body Odor", "chronic health", ["Employees with Body Odor"], ["body odor"]),
    ("Brain Injury", "cognitive", ["Employees with Brain Injury"], ["brain injury", "TBI"]),
    ("Burn Injuries", "chronic health", ["Employees with Burn Injuries"], ["burn injuries", "burn injury"]),
    ("Cancer", "chronic health", ["Employees with Cancer"], ["cancer"]),
    ("Caregiving", "life circumstance", ["Caregivers"], ["caregiver", "caregiving"]),
    ("Cataplexy", "neurological", ["Employees with Cataplexy"], ["cataplexy", "narcolepsy"]),
    ("Cerebral Palsy", "neurological", ["Employees with Cerebral Palsy"], ["cerebral palsy"]),
    ("Charcot-Marie-Tooth Disease", "neurological", ["Employees with Charcot Marie Tooth"], ["Charcot-Marie-Tooth", "Charcot Marie Tooth"]),
    ("Chronic Fatigue Syndrome", "chronic health", ["Employees with Chronic Fatigue Syndrome"], ["chronic fatigue"]),
    ("Chronic Pain", "chronic health", ["Employees with Chronic Pain"], ["chronic pain"]),
    ("Color Blindness", "vision", ["Employees with Color Blindness"], ["color blindness", "color vision deficiency", "colorblind"]),
    ("COVID-19", "chronic health", ["Coronavirus Disease 2019 (COVID-19)", "COVID-19 and Job Applicants and Employees with Disabilities - Emerging Practices to Employ and Protect Workers"], ["COVID-19", "COVID", "coronavirus"]),
    ("Cumulative Trauma Conditions", "mobility", ["Employees with Cumulative Trauma Conditions"], ["cumulative trauma", "carpal tunnel", "repetitive stress"]),
    ("Deafness", "hearing", ["Employees with Deafness"], ["deaf", "deafness"]),
    ("Depression", "mental health", ["Employees with Depression"], ["depression"]),
    ("Diabetes", "chronic health", ["Employees with Diabetes"], ["diabetes", "diabetic"]),
    ("Drug Addiction", "mental health", ["Employees with Drug Addiction"], ["drug addiction", "substance use disorder", "opioid"]),
    ("Dystonia", "neurological", ["Employees with Dystonia"], ["dystonia"]),
    ("Eating Disorders", "mental health", ["Employees with Eating Disorders"], ["eating disorder", "anorexia", "bulimia"]),
    ("Ehlers-Danlos Syndrome", "chronic health", ["Ehlers Danlos Syndrome"], ["Ehlers-Danlos", "Ehlers Danlos"]),
    ("Electrical Sensitivity", "sensitivity", ["Employees with Electrical Sensitivity"], ["electrical sensitivity", "electromagnetic"]),
    ("Epilepsy", "neurological", ["Employees with Epilepsy Seizure Disorder"], ["epilepsy", "seizure disorder", "seizures"]),
    ("Essential Tremor", "neurological", ["Employees with Essential Tremors"], ["essential tremor"]),
    ("Executive Functioning Deficits", "cognitive", ["Employees with Executive Functioning Deficits"], ["executive function"]),
    ("Fetal Alcohol Syndrome", "cognitive", ["Employees with Fetal Alcohol Syndrome"], ["fetal alcohol"]),
    ("Fibromyalgia", "chronic health", ["Employees with Fibromyalgia"], ["fibromyalgia"]),
    ("Food Allergies", "sensitivity", ["Employees with Food Allergies"], ["food allergy", "food allergies"]),
    ("Fragrance Sensitivity", "sensitivity", ["Employees with Fragrance Sensitivity"], ["fragrance sensitivity", "fragrance-free", "fragrance free"]),
    ("Gastroesophageal Reflux Disease (GERD)", "chronic health", ["Employees with Gastroesophageal Reflux Disease"], ["GERD", "acid reflux"]),
    ("Gastrointestinal Disorders", "chronic health", ["Employees with Gastrointestinal Disorders"], ["gastrointestinal", "Crohn", "irritable bowel"]),
    ("Graves' Disease", "chronic health", ["Employees with Graves Disease"], ["Graves' disease", "Graves disease"]),
    ("Guillain-Barre Syndrome", "neurological", ["Employees with Guillain Barr Syndrome"], ["Guillain-Barre", "Guillain Barre", "Guillain Barr"]),
    ("Hearing Loss", "hearing", ["Employees with Hearing Loss"], ["hearing loss", "hard of hearing", "hearing impairment"]),
    ("Heart Conditions", "chronic health", ["Employees with Heart Conditions"], ["heart condition", "heart disease", "cardiac"]),
    ("Hepatitis", "chronic health", ["Employees with Hepatitis"], ["hepatitis"]),
    ("HIV", "chronic health", ["Employees with Human Immunodeficiency Virus (HIV)"], ["HIV", "AIDS"]),
    ("Huntington's Disease", "neurological", ["Employees with Huntington's Disease"], ["Huntington's", "Huntington disease"]),
    ("Intellectual Disability", "cognitive", ["Employees with Intellectual Impairment or Cognitive Impairment"], ["intellectual disability", "intellectual disabilities", "cognitive impairment"]),
    ("Latex Allergy", "sensitivity", ["Employees with Latex Allergy"], ["latex"]),
    ("Learning Disability", "cognitive", ["Employees with a Learning Disability", "Employees with Learning Disabilities"], ["learning disability", "learning disabilities", "dyslexia"]),
    ("Leg Impairment", "mobility", ["Employees with a Leg Impairment"], ["leg impairment"]),
    ("Little Person", "mobility", ["Employees with Little Person"], ["little person", "dwarfism", "short stature"]),
    ("Low Vision", "vision", ["Employees with Low Vision"], ["low vision"]),
    ("Lupus", "chronic health", ["Lupus"], ["lupus"]),
    ("Lyme Disease", "chronic health", ["Employees with Lyme Disease"], ["Lyme disease"]),
    ("Marfan Syndrome", "chronic health", ["Employees with Marfan Syndrome"], ["Marfan"]),
    ("Mental Health Impairments", "mental health", ["Employees with Mental Health Impairments", "Lead the Way - Merck's Inclusive Business Culture"], ["mental health", "psychiatric", "mental illness"]),
    ("Migraine Headaches", "neurological", ["Employees with Migraine Headaches"], ["migraine"]),
    ("Multiple Chemical Sensitivity", "sensitivity", ["Employees with Multiple Chemical Sensitivity"], ["multiple chemical sensitivity", "chemical sensitivity"]),
    ("Multiple Sclerosis", "neurological", ["Employees with Multiple Sclerosis", "Fact Sheet - Employment and Multiple Sclerosis"], ["multiple sclerosis"]),
    ("Muscular Dystrophy", "mobility", ["Employees with Muscular Dystrophy"], ["muscular dystrophy"]),
    ("Myasthenia Gravis", "neurological", ["Employees with Myasthenia Gravis"], ["myasthenia gravis"]),
    ("Obesity", "chronic health", ["Employees with Obesity"], ["obesity", "obese"]),
    ("Obsessive Compulsive Disorder (OCD)", "mental health", ["Obsessive Compulsive Disorder"], ["obsessive compulsive", "OCD"]),
    ("Paraplegia", "mobility", ["Employees with Paraplegia"], ["paraplegia", "spinal cord injury", "spinal cord injuries"]),
    ("Parkinson's Disease", "neurological", ["Employees with Parkinson's Disease"], ["Parkinson's", "Parkinson disease"]),
    ("Personality Disorder", "mental health", ["Employees with Personality Disorder"], ["personality disorder"]),
    ("Phobias", "mental health", ["Employees with Phobias"], ["phobia"]),
    ("Polio and Post-Polio Syndrome", "mobility", ["Employees with Poliomyelitis"], ["polio", "poliomyelitis"]),
    ("Post-Traumatic Stress Disorder (PTSD)", "mental health", ["Employees with Post Traumatic Stress Disorder (PTSD)"], ["PTSD", "post-traumatic stress", "posttraumatic stress"]),
    ("Pregnancy", "life circumstance", ["Employees who are Pregnant", "Breast Feeding"], ["pregnant", "pregnancy", "lactation", "breastfeeding"]),
    ("Quadriplegia", "mobility", ["Employees with Quadriplegia"], ["quadriplegia", "tetraplegia"]),
    ("Raynaud's Disease", "chronic health", ["Employees with Raynaud's Disease"], ["Raynaud"]),
    ("Complex Regional Pain Syndrome (CRPS)", "chronic health", ["Employees with Reflex Sympathetic Dystrophy (RSD)"], ["reflex sympathetic dystrophy", "complex regional pain", "CRPS"]),
    ("Kidney Disease", "chronic health", ["Employees with Renal Kidney Disease"], ["kidney disease", "renal", "dialysis"]),
    ("Respiratory Impairments", "chronic health", ["Employees with Respiratory Impairments"], ["respiratory", "asthma", "COPD"]),
    ("Sarcoidosis", "chronic health", ["Employees with Sarcoidosis"], ["sarcoidosis"]),
    ("Schizophrenia", "mental health", ["Employees with Schizophrenia"], ["schizophrenia"]),
    ("Seasonal Affective Disorder (SAD)", "mental health", ["Employees with Seasonal Affective Disorder (SAD)"], ["seasonal affective"]),
    ("Shingles", "chronic health", ["Employees with Shingles Herpes Zoster"], ["shingles", "herpes zoster"]),
    ("Sickle Cell Anemia", "chronic health", ["Employees with Sickle Cell Anemia"], ["sickle cell"]),
    ("Skin Disorders", "chronic health", ["Employees with Skin Disorders"], ["skin disorder", "psoriasis", "eczema"]),
    ("Sleep Disorders", "chronic health", ["Employees with Sleep Disorders"], ["sleep disorder", "sleep apnea", "insomnia"]),
    ("Speech and Language Impairment", "speech", ["Employees with Speech Language Impairment"], ["speech impairment", "language impairment", "speech disability"]),
    ("Spina Bifida", "mobility", ["Employees with Spina Bifida"], ["spina bifida"]),
    ("Stroke", "neurological", ["Employees with Limitations from a Stroke"], ["stroke"]),
    ("Stuttering", "speech", ["Employees who Stutter"], ["stutter", "stuttering"]),
    ("Thyroid Disorders", "chronic health", ["Employees with Thyroid Disorders"], ["thyroid"]),
    ("Tourette Syndrome", "neurological", ["Employees with Tourette Syndrome"], ["Tourette"]),
    ("Vertigo", "neurological", ["Employees with Vertigo"], ["vertigo", "dizziness"]),
]

iMentions = 3   # a publication mentions a condition when it names it, or one of its other names, this many times

# The kinds a publication may be, checked in order on its title, then on its opening words; the first that fits wins.
lKinds = [("transcript", r"(?i)\btranscript\b|\bmodule script\b|\bwebcast\b", r"(?i)^\W*(realtime file|rough edited copy)|\bCART\b.{0,80}captioning"),
          ("job description", r"(?i)\bjob description\b(?!s)|^job title\b", r"(?i)^\W*job title:"),
          ("form", r"(?i)\bform\b", None),
          ("worksheet", r"(?i)\bworksheet\b", None),
          ("checklist", r"(?i)\bchecklist\b", None),
          ("slides", r"(?i)\bEARN Training\b", r"(?i)^.{0,200}EARN Training Center")]


def kindOf(sTitle, sText):
    """What sort of publication it is, from its title, then its opening."""
    sOpening = (sText or "")[:400]
    for sKind, sTitleRule, sTextRule in lKinds:
        if re.search(sTitleRule, sTitle or ""): return sKind
        if sTextRule and re.search(sTextRule, sOpening): return sKind
    return "publication"


def nameRule(sName):
    """A whole-word, case-blind rule for one of a condition's names; a short name in capitals (ALS, HIV) must be in
    capitals in the text too, so "als" in another word or "aids" (helps) is not taken for it."""
    sBody = re.escape(sName).replace("\\ ", r"[\s-]+").replace("'", "['’]?")
    if sName.isupper() and len(sName) <= 5: return re.compile(r"(?<![A-Za-z])" + sBody + r"(?![A-Za-z])")
    return re.compile(r"(?i)(?<![A-Za-z])" + sBody + r"(?:s|es)?(?![A-Za-z])")


def addConditions(oKb, oDb):
    """The conditions table, and maps linking each condition to its guides (about) and to the publications that name it
    (mentions)."""
    sSource = os.path.splitext(os.path.basename(oKb.sScript))[0]
    oKb.table(oDb, "conditions", "condition_id", ["name", "category", "pubs"], ["name"], ["name"],
              {"name": "TEXTLINE", "category": "TEXTLINE", "pubs": "INTEGER"}, ["category"])
    lPubs = oDb.execute("SELECT pub_id, title, prime, plain_text, url FROM pubs").fetchall()
    dByTitle = {}
    for iId, sTitle, sPrime, _sText, sUrl in lPubs: dByTitle.setdefault(sTitle.lower(), (iId, sPrime, sUrl))
    iConditions, iAbout, iMentioned, lsMissing = 0, 0, 0, []
    for sName, sCategory, lsGuides, lsOther in lConditions:
        lGuides = [dByTitle[s.lower()] for s in lsGuides if s.lower() in dByTitle]
        if not lGuides:
            lsMissing.append(sName)
            continue
        setAbout = {t[0] for t in lGuides}
        lRules = [nameRule(s) for s in lsOther]
        lMentions = []
        for iId, sTitle, sPrime, sText, _sUrl in lPubs:
            if iId in setAbout: continue
            iCount = sum(len(oRule.findall(sTitle or "")) * 3 + len(oRule.findall(sText or "")) for oRule in lRules)
            if iCount >= iMentions: lMentions.append((iCount, sPrime))
        oDb.execute("INSERT INTO conditions (name, category, pubs, tags, url) VALUES (?, ?, ?, ?, ?)",
                    (sName, sCategory, len(lGuides) + len(lMentions), "\n".join(lsOther) or None, lGuides[0][2]))
        for _iId, sPrime, _sUrl in lGuides:
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES ('pubs', ?, 'about', 'conditions', ?)", (sPrime, sName))
        for _iCount, sPrime in sorted(lMentions, reverse=True):
            oDb.execute("INSERT OR IGNORE INTO maps (tbl1, prime1, kind, tbl2, prime2) VALUES ('pubs', ?, 'mentions', 'conditions', ?)", (sPrime, sName))
        iConditions += 1
        iAbout += len(lGuides)
        iMentioned += len(lMentions)
        oKb.log("CONDITION %s (%s): about %s; mentioned in %s" % (sName, sCategory, "; ".join(s for s in lsGuides if s.lower() in dByTitle),
                kbCore.plural(len(lMentions), "publication")))
    for sMissing in lsMissing: oKb.log("CONDITION %s: its guide is not in the collection, so it is left out" % sMissing)
    for iOrdinal, (sKind, sMeaning) in enumerate([("about", "The publication (subject) is a guide to the condition (object), such as JAN's Employees with ... series."),
                                                  ("mentions", "The publication (subject) names the condition (object), or one of its other names, at least %d times." % iMentions)], 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, 'maps', 'kind', ?, ?, ?)", (sSource, sKind, iOrdinal, sMeaning))
    for iOrdinal, sCategory in enumerate(sorted({t[1] for t in lConditions}), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, 'conditions', 'category', ?, ?, NULL)", (sSource, sCategory, iOrdinal))
    for iOrdinal, sKind in enumerate(sorted({t[0] for t in lKinds} | {"publication"}), 1):
        oDb.execute("INSERT INTO defs (src, tbl, fld, val, ordinal, descrip) VALUES (?, 'pubs', 'kind', ?, ?, NULL)", (sSource, sKind, iOrdinal))
    lKindCounts = oDb.execute("SELECT kind, count(*) FROM pubs GROUP BY kind ORDER BY count(*) DESC").fetchall()
    oKb.log("KINDS " + "; ".join("%s %d" % t for t in lKindCounts))
    oKb.log("CONDITIONS %s; %s about one, %s mentioning one; %s without a guide here"
            % (kbCore.plural(iConditions, "condition"), kbCore.plural(iAbout, "guide"), kbCore.plural(iMentioned, "mention link"), len(lsMissing)))
    oKb.say("DisabilityEmployment: %s, linked to %s." % (kbCore.plural(iConditions, "condition"), kbCore.plural(iAbout + iMentioned, "publication")))
    return iConditions


dSpec = {"about": "Publications on the employment of people with disabilities -- hiring, accommodations, rights and careers -- from the Disability Employment collection, linked to the conditions they address.",
         "samples": ["\"reasonable accommodation\"", "\"Schedule A\"", "NEAR(disclosure interview, 10)", "autism OR autistic", "telework* OR telecommut*"],
         "fnKind": kindOf, "fnExtend": addConditions,
         "dDescriptions": {
             ("pubs", "kind"): "What sort of publication it is: checklist, form, job description, publication, slides, transcript or worksheet.",
             ("conditions", ""): "The disabilities and conditions the collection's guides address, one a row; maps links each to its guides (about) and to the publications that name it (mentions).",
             ("conditions", "category"): "Which of ten groups the condition is in, such as hearing, mental health or mobility.",
             ("conditions", "name"): "The condition, as its guide names it.",
             ("conditions", "pubs"): "How many publications are about the condition or mention it.",
             ("conditions", "tags"): "Other names a publication may use for the condition, one a line; these are what the mentions links look for.",
             ("conditions", "url"): "The condition's guide as published."}}


if __name__ == "__main__":
    sys.exit(docCollection.run("DisabilityEmployment", dSpec, sys.argv[1:], __file__))
