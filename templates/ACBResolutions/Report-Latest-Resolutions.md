---
table: resolutions
filter: year = (SELECT max(year) FROM resolutions)
sort: sequence
description: The latest convention's resolutions, in full.
---
# ACB Resolutions of the Latest Convention

{{#each records}}
## Resolution {{number}}: {{title}}

- Status: {{status}}
- Topics: {{topics}}

{{body}}

{{/each}}

**{{count}} {{plural count "resolution"}}.**
