---
table: jobs
sort: status
group: status
description: The ones you read.
---
# Pipeline Summary

{{#each groups}}
## {{key}}

{{#each records}}
- {{employer}} -- {{title}}{{#if applied_date}} (applied {{applied_date}}){{/if}}

{{/each}}
{{count}} in this status.

{{/each}}
