---
table: books
filter: marked = 1 OR status IN ('want to read', 'reading')
sort: genre, title
group: genre
description: The books you marked or want to read, by genre, with what each is about and where to find it.
---
# My Reading List

Prepared {{today}} from BestBooks2026.

{{#each groups}}
## {{key}}

{{#each records}}
### {{title}}{{#if subtitle}}: {{subtitle}}{{/if}}, by {{author}}

{{#if summary}}{{summary}}{{else}}{{topic}}.{{/if}}{{#if translation}} Translated {{translation}}.{{/if}}

- Kindle: {{url}}
- Audiobook: {{audio_search}}

{{/each}}
{{count}} {{plural count "book"}} in this genre.

{{/each}}
**{{count}} {{plural count "book"}} in all.**
