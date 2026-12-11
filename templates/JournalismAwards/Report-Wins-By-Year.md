---
table: wins
sort: year DESC, prize, name
description: Every win, newest first.
---
# Journalism Awards, newest first

{{#each records}}
## {{name}}

{{prize}}, {{year}}

{{credits}}

{{/each}}

**{{count}} {{plural count "win"}}.**
