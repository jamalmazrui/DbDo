---
table: stations
filter: plays <> ''
sort: cast(plays as integer) desc, last_played desc
description: The stations you actually listen to.
---
# Most Played

What RadioTrail has played, most often first. Prepared {{today}}.

{{#each records}}
- **{{name}}** -- {{plays}} {{plural plays "play"}}, last {{last_played}}{{#if slogan}}. {{slogan}}{{/if}}

{{/each}}

{{count}} {{plural count "station"}} played so far.
