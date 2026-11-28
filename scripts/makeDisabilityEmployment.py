r"""makeDisabilityEmployment.py -- builds templates\DisabilityEmployment\DisabilityEmployment.db from the Disability
Employment collection: over 400 federal publications on the employment of people with disabilities, one a record, each
with the best Markdown any of its files gives, searchable by full text.

WHY (28 November 2026, Jamal: "Give me DisabilityEmployment.db. This one should be public."). In February 2019 Jamal
gathered publications of the Departments of Education, Health and Human Services, Justice and Labor, the EEOC, the
National Council on Disability, OPM and Social Security on hiring, accommodating, advancing and keeping workers with
disabilities, and shared them as a GitHub repository, each as a Word document or PDF beside an .htm made from it. As
government works they are free to share, so the database ships with DbDo.

The work is docCollection's: every copy of a publication -- the .doc, .docx, .pdf and .htm -- is converted by the kit's
bestMarkdown, and the copy that keeps the most structure with the fewest defects gives the body. Control+Shift+U opens
the publication as published, from the public repository.

WHERE. The collection's folder: named on the command line, else the DisabilityEmployment environment variable, else
DisabilityEmployment at a drive's root -- a clone of github.com/JamalMazrui/DisabilityEmployment. With none, the
database is kept as it is, so the build goes on.

    scripts\makeDisabilityEmployment [folder] [--due]

The log goes to logs\DbDo-makeDisabilityEmployment-<stamp>.log. Exit code 0, or 1 when the database could not be built.
"""

import os, sys

sHere = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sHere)

import docCollection

dSpec = {"about": "Federal publications on the employment of people with disabilities: hiring, accommodations, rights and careers, from the Disability Employment collection.",
         "samples": ["\"reasonable accommodation\"", "\"Schedule A\"", "NEAR(disclosure interview, 10)", "autism OR autistic", "telework* OR telecommut*"]}


if __name__ == "__main__":
    sys.exit(docCollection.run("DisabilityEmployment", dSpec, sys.argv[1:], __file__))
