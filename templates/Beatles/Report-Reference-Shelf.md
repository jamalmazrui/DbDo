---
table: books
filter: category IN ('Book', 'Reference book')
sort: published, title
description: Books about the Beatles, oldest first.
---
# A Beatles Bookshelf

{{#each records}}
## {{title}}

{{#if author}}
- By: {{author}}
{{/if}}
{{#if published}}
- Year: {{published}}
{{/if}}
- [Catalogue record]({{url}})

{{/each}}

**{{count}} {{plural count "book"}}.**
