---
table: actions
filter: counts = 1
sort: action_date
description: The one somebody else reads.
---
# Work Search Record

Prepared {{today}} from JobTrail.

Countable employer contacts, oldest first.

{{#each records}}
## {{action_date}} -- {{summary}}

- Type of contact: {{kind}}
- How: {{method}}
- Result: {{outcome}}
{{#if person}}
- Person: {{person}}
{{/if}}
{{#if place}}
- Place: {{place}}
{{/if}}
{{#if detail}}
- Phone, email, website or service: {{detail}}
{{/if}}
{{#if accommodation}}
- Accommodation: {{accommodation}}
{{/if}}
{{#if evidence}}
- Evidence kept: {{evidence}}
{{/if}}

{{/each}}

**{{count}} countable employer {{plural count "contact"}} in this record.**
