---
table: view_ballplayers_by_debut_decade
description: A view as a document: ballplayers by debut decade.
---
{{!-- Written by scripts\templateExtras.py; delete this line to keep your own changes. --}}
# MLB, ballplayers by debut decade

Each decade with how many players first played in it.

Prepared {{today}}.

{{#each records}}
## {{decade}}

- players: {{players}}

{{/each}}

**{{count}} {{plural count "row"}}.**
