---
table: resolutions
filter: marked = 1
sort: number
description: The resolutions you have marked, each with its short statement and link.
---
# My Marked NFB Resolutions

{{#each records}}
## Resolution {{number}}: {{title}}

{{summary}}

- [Read it at nfb.org]({{url}})

{{/each}}

**{{count}} {{plural count "resolution"}}.**
