---
table: speeches
sort: date
description: Every speech, oldest first, with what it did and the limits of that claim.
---
# Speech Impact

{{#each records}}
## {{title}} -- {{speaker}}, {{date}}

{{impact_type}}: {{evidence_grade}}

{{impact}}

{{qualification}}

{{/each}}

**{{count}} {{plural count "speech" "speeches"}}.**
