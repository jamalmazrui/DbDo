---
table: songs
filter: marked = 1
sort: title
description: The songs you have marked, with who wrote and sang them.
---
# My Marked Beatles Songs

{{#each records}}
## {{title}}

{{#if writer}}
- Written by: {{writer}}
{{/if}}
{{#if lead_vocal}}
- Lead vocal: {{lead_vocal}}
{{/if}}
{{#if stream_url}}
- [Listen]({{stream_url}})
{{/if}}
- [Source]({{url}})

{{/each}}

**{{count}} {{plural count "song"}}.**
