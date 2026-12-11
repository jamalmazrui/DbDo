---
table: events
filter: event_date >= '1969-01-01' AND event_date <= '1969-01-31'
sort: event_date, title
description: The Get Back month, day by day, from the Beatles Bible's dated history.
---
# January 1969, Day by Day

{{#each records}}
## {{event_date}}: {{title}}

- Kind: {{category}}
{{#if venue}}
- Where: {{venue}}
{{/if}}
- [Source]({{url}})

{{/each}}

**{{count}} {{plural count "event"}}.**
