---
table: stations
filter: status = 'favorite'
sort: name
description: One page per favorite, with everything known.
---
# My Stations

Prepared {{today}} from RadioTrail.

{{#each records}}
## {{name}}

{{#if slogan}}
{{slogan}}

{{/if}}
{{#if genre}}
- Genre: {{genre}}
{{/if}}
{{#if city}}
- City: {{city}}
{{else if state}}
- State: {{state}}
{{/if}}
{{#if country}}
- Country: {{country}}
{{/if}}
{{#if frequency}}
- Frequency: {{frequency}}
{{/if}}
{{#if owner}}
- Owner: {{owner}}
{{/if}}
{{#if codec}}
- Sound: {{codec}}{{#if bitrate}} at {{bitrate}} kbps{{/if}}
{{/if}}
{{#if rating}}
- My rating: {{rating}}
{{/if}}
- Stream: {{stream_url}}
{{#if homepage}}
- Home page: {{homepage}}
{{/if}}
{{#if wikipedia}}
- Wikipedia: {{wikipedia}}
{{/if}}
{{#if notes}}

{{notes}}
{{/if}}

{{/each}}

{{count}} {{plural count "station"}}.
