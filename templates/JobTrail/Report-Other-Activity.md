---
table: actions
filter: counts = 0
sort: action_date
description: Everything else that happened: preparation, workshops, inquiries that did not become applications.
---
# Other Job Search Activity

These are not employer contacts under the rules, and are recorded so the week
reads honestly.

{{#each records}}
- **{{action_date}}** {{summary}} ({{kind}}, {{method}}){{#if place}} at {{place}}{{/if}}

{{/each}}

{{count}} {{plural count "activity" "activities"}}.
