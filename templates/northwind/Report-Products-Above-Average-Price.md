---
table: view_products_above_average_price
description: A view as a document: products above average price.
---
{{!-- Written by scripts\templateExtras.py; delete this line to keep your own changes. --}}
# northwind, products above average price

The products priced above the average, most expensive first.

Prepared {{today}}.

{{#each records}}
## {{product}}

- unit price: {{unit_price}}

{{/each}}

**{{count}} {{plural count "row"}}.**
