---
table: stories
sort: name
---
# Interview Preparation

One story per question theme. Read the night before.

{{#each records}}
## {{name}}

- Challenge: {{challenge}}
- Action: {{action}}
- Result: {{result}}
- Takeaway: {{takeaway}}
{{#if tags}}
- Answers questions about: {{tags}}
{{/if}}

{{/each}}
