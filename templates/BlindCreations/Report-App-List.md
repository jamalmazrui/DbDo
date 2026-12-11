---
table: apps
filter: marked = 1
sort: name
description: The apps you have marked, with where to get each: a list to try or to share.
---
# Apps to Try

Prepared {{today}} from BlindCreations.

{{#each records}}
## {{name}}

{{#if by}}
- By: {{by}}
{{/if}}
{{#if category}}
- Kind: {{category}}
{{/if}}
{{#if platform}}
- Runs on: {{platform}}
{{/if}}
{{#if summary}}
- About: {{summary}}
{{/if}}
{{#if url}}
- Address: {{url}}
{{/if}}

{{/each}}

**{{count}} {{plural count "app"}} to try.**
