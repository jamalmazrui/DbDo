---
table: lessons
filter: marked = 1
sort: category, title
description: The lessons you have marked, as a list to practice from.
---
# Practice List

Prepared {{today}} from BlindSkills.

{{#each records}}
## {{title}}

- Skill: {{skill}}
{{#if source}}
- From: {{source}}
{{/if}}
{{#if presenter}}
- Presenter: {{presenter}}
{{/if}}
{{#if minutes}}
- Length: {{minutes}} minutes
{{/if}}
{{#if summary}}
- About: {{summary}}
{{/if}}
- Address: {{url}}
{{#if transcript_url}}
- Transcript: {{transcript_url}}
{{/if}}

{{/each}}

**{{count}} {{plural count "lesson"}} to practice.**
