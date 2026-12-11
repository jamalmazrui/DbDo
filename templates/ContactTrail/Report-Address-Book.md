---
table: contacts
sort: last_name, first_name
description: Everyone, by last name, with every way to reach them.
---
# Address Book

Prepared {{today}} from ContactTrail.

{{#each records}}
## {{last_name}}, {{first_name}}{{#if middle_name}} {{middle_name}}{{/if}}

{{#if job}}
- {{job}}{{#if enterprise}}, {{enterprise}}{{/if}}
{{else if enterprise}}
- {{enterprise}}
{{/if}}
{{#if wireless_phone}}
- Mobile: {{wireless_phone}}
{{/if}}
{{#if home_phone}}
- Home: {{home_phone}}
{{/if}}
{{#if office_phone}}
- Office: {{office_phone}}
{{/if}}
{{#if personal_email}}
- Email: {{personal_email}}
{{/if}}
{{#if business_email}}
- Work email: {{business_email}}
{{/if}}
{{#if address1}}
- Address: {{address1}}{{#if city}}, {{city}}{{/if}}{{#if state}}, {{state}}{{/if}}{{#if zip}} {{zip}}{{/if}}{{#if nation}}, {{nation}}{{/if}}
{{/if}}

{{/each}}

**{{count}} {{plural count "contact"}} in this address book.**
