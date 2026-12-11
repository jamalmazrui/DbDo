---
table: wins
sort: year DESC, prize, name
description: Every win, newest first.
---
# Sports Awards, newest first

{{#each records}}
## {{name}}

{{prize}}, {{year}}

{{credits}}

{{/each}}

**{{count}} {{plural count "win"}}.**
