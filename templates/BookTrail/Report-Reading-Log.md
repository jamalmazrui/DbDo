---
table: books
filter: status = 'read'
sort: date_read DESC
description: Every book you have finished, newest first: a reading log to keep or share.
---
# Reading Log

Prepared {{today}} from BookTrail.

{{#each records}}
## {{title}}{{#if subtitle}}: {{subtitle}}{{/if}}

- {{author}}{{#if series}}, {{series}}{{#if volume}} {{volume}}{{/if}}{{/if}}
{{#if date_read}}
- Finished: {{date_read}}
{{/if}}
{{#if format}}
- Read as: {{format}}
{{/if}}
{{#if rating}}
- Your rating: {{rating}} of 5
{{/if}}
{{#if reason}}
- Why: {{reason}}
{{/if}}

{{/each}}

**{{count}} {{plural count "book"}} finished.**
