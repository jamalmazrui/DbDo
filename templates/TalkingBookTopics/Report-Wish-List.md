---
table: books
filter: marked = 1
sort: title
description: The books you have marked, with what each is about and where to download it: a wish list for BARD or your library.
---
# Wish List

Prepared {{today}} from TalkingBookTopics, the books of Talking Book Topics.

{{#each records}}
## {{title}}

{{#if author}}
- By: {{author}}
{{/if}}
{{#if narrator}}
- Read by: {{narrator}}
{{/if}}
{{#if number}}
- Book number: {{number}}
{{/if}}
{{#if length}}
- Length: {{length}}
{{/if}}
{{#if issue}}
- Announced: {{issue}}
{{/if}}
{{#if url}}
- BARD: {{url}}
{{/if}}

{{#if annotation}}
{{annotation}}
{{/if}}

{{/each}}

**{{count}} {{plural count "book"}} on the list.**
