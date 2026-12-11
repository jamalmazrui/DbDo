---
table: films
filter: marked = 1
sort: title
description: The films you have marked, as a list to watch.
---
# Watch List

Prepared {{today}} from DescribedFilms, the Audio Description Project's directory.

{{#each records}}
## {{title}}

{{#if year}}
- Year: {{year}}
{{/if}}
{{#if rating}}
- Rating: {{rating}}
{{/if}}
{{#if genres}}
- Genres: {{genres}}
{{/if}}
{{#if services}}
- Where: {{services}}
{{/if}}
{{#if url}}
- IMDb: {{url}}
{{/if}}

{{/each}}

**{{count}} {{plural count "film"}} to watch.**
