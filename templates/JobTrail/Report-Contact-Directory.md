---
table: contacts
sort: last_name
---
# Contact Directory

{{#each records}}
## {{first_name}} {{last_name}}

- {{job}}, {{enterprise}}
{{#if role}}
- Role in this search: {{role}}
{{/if}}
{{#if wireless_phone}}
- Mobile: {{wireless_phone}}
{{/if}}
{{#if office_phone}}
- Office: {{office_phone}}
{{/if}}
{{#if business_email}}
- Email: {{business_email}}
{{/if}}
{{#if personal_email}}
- Email: {{personal_email}}
{{/if}}

{{/each}}
