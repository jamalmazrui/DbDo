---
table: actions
filter: done = 0
sort: action_date
---
# Follow-Up Schedule

What is still to do, soonest first.

{{#each records}}
- **{{action_date}}** {{summary}}{{#if person}} -- {{person}}{{/if}}

{{/each}}

{{count}} {{plural count "item"}} outstanding.
