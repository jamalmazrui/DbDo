---
table: presentations
filter: marked = 1
sort: category, title
description: The presentations you have marked, as a list to work through.
---
# Listening List

Prepared {{today}} from TechTraining.

{{#each records}}
## {{title}}

{{#if year}}
- Year: {{year}}
{{/if}}
{{#if minutes}}
- Length: {{minutes}} minutes
{{/if}}
{{#if presenter}}
- Presenter: {{presenter}}
{{/if}}
- Topic: {{category}}
- From: {{source}}
{{#if summary}}
- About: {{summary}}
{{/if}}
- Address: {{url}}

{{/each}}

**{{count}} {{plural count "presentation"}} to hear.**
