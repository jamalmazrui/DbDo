---
table: albums
filter: marked = 1
sort: artist, year
description: The albums you have marked, as a list to hear.
---
# Albums to Hear

Prepared {{today}} from MusicTrail.

{{#each records}}
## {{name}}

- By: {{artist}}
{{#if year}}
- Year: {{year}}
{{/if}}
{{#if genre}}
- Genre: {{genre}}
{{/if}}
{{#if summary}}
- About: {{summary}}
{{/if}}

{{/each}}

**{{count}} {{plural count "album"}} to hear.**
