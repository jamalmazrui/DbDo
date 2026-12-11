---
table: jobs
sort: employer
---
# Application History

{{#each records}}
## {{employer}} -- {{title}}

- Status: {{status}}
{{#if reference}}
- Reference: {{reference}}
{{/if}}
{{#if applied_date}}
- Applied: {{applied_date}}
{{/if}}
{{#if hiring_path}}
- Hiring path: {{hiring_path}}
{{/if}}
{{#if ats}}
- Application system: {{ats}}
{{/if}}
{{#if employer_contact}}
- Employer contact: {{employer_contact}}
{{/if}}
{{#if location}}
- Location: {{location}}
{{/if}}
{{#if pay}}
- Pay: {{pay}}
{{/if}}

{{/each}}
