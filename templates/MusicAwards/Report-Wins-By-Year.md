---
table: wins
sort: year DESC, prize, title
description: Every win, newest first.
---
# Music Awards, newest first

{{#each records}}
## {{title}}

{{prize}}, {{year}}

{{credits}}

{{/each}}

**{{count}} {{plural count "win"}}.**
