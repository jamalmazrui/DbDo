---
table: view_words_by_kind
description: A view as a document: words by kind.
---
{{!-- Written by scripts\templateExtras.py; delete this line to keep your own changes. --}}
# DisabilityEmployment, words by kind

Each kind of publication with how many there are and their words, most words first.

Prepared {{today}}.

{{#each records}}
## {{kind}}

- publications: {{publications}}
- words: {{words}}
- average words: {{average_words}}

{{/each}}

**{{count}} {{plural count "row"}}.**
