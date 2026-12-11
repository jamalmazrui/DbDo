---
table: articles
filter: marked = 1
sort: published, position
description: The articles you have marked, with their words, to read straight through.
---
# Reading List

Prepared {{today}} from BrailleForum, the ACB Braille Forum archive.

{{#each records}}
## {{title}}

{{#if writer}}
- By: {{writer}}
{{/if}}
{{#if published}}
- Published: {{published}}
{{/if}}
{{#if url}}
- Source: {{url}}
{{/if}}

{{#if body}}
{{body}}
{{else}}
{{text}}
{{/if}}

{{/each}}

**{{count}} {{plural count "article"}} to read.**
