---
table: resources
filter: marked = 1
sort: topic, title
description: The sources you have marked, with what to try.
---
# My Marked Sources

{{#each records}}
## {{title}}

- By: {{creator}}, {{publisher}}
- Try: {{exercise}}
- [Open it]({{url}})

{{/each}}

**{{count}} {{plural count "source"}}.**
