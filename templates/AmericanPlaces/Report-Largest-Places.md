---
table: places
filter: population >= 100000
sort: state, population DESC
group: state
description: Every place of 100,000 people or more, by state, largest first.
---
# The Largest Places, by State

Prepared {{today}} from AmericanPlaces, the Census Bureau's latest estimates.

{{#each groups}}
## {{key}}

{{#each records}}
- {{name}}, a {{kind}}: {{population}} people on {{land_sq_mi}} square miles
{{/each}}

{{count}} {{plural count "place"}} of 100,000 or more.

{{/each}}
**{{count}} {{plural count "place"}} in all.**
