---
table: view_collections_by_terms
description: A view as a document: collections by terms.
---
{{!-- Written by scripts\templateExtras.py; delete this line to keep your own changes. --}}
# OpenKnowledge, collections by terms

Each kind of terms, from no conditions to choosing the open items, with how many collections ask it, most first.

Prepared {{today}}.

{{#each records}}
## {{terms}}

- records: {{records}}

{{/each}}

**{{count}} {{plural count "row"}}.**
