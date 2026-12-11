---
table: lessons
sort: category, title
group: category
description: Every lesson, grouped by skill group, as a handbook to read through or print.
---
# Blind Skills Handbook

Prepared {{today}} from BlindSkills.

{{#each groups}}
## {{key}}

{{#each records}}
### {{title}}

{{#if summary}}
{{summary}}
{{/if}}

- Skill: {{skill}}
{{#if source}}
- From: {{source}}
{{/if}}
- Address: {{url}}

{{/each}}
{{count}} {{plural count "lesson"}} in this group.

{{/each}}
