---
table: view_criteria_by_version_and_level
description: A view as a document: criteria by version and level.
---
{{!-- Written by scripts\templateExtras.py; delete this line to keep your own changes. --}}
# WCAG, criteria by version and level

Each WCAG version with how many success criteria it added at each level.

Prepared {{today}}.

{{#each records}}
## {{version}}

- level a: {{level_a}}
- level aa: {{level_aa}}
- level aaa: {{level_aaa}}
- criteria: {{criteria}}

{{/each}}

**{{count}} {{plural count "row"}}.**
