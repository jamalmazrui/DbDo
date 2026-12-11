---
table: wins
sort: year DESC, prize, name
description: Every win, newest first.
---
# Science Awards, newest first

{{#each records}}
## {{name}}

{{prize}}, {{year}}

{{credits}}

{{/each}}

**{{count}} {{plural count "win"}}.**
