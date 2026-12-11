---
table: view_sales_by_employee
description: A view as a document: sales by employee.
---
{{!-- Written by scripts\templateExtras.py; delete this line to keep your own changes. --}}
# chinook, sales by employee

Each support employee with their customers and those customers' total sales, highest first.

Prepared {{today}}.

{{#each records}}
## {{employee}}

- customers: {{customers}}
- sales: {{sales}}

{{/each}}

**{{count}} {{plural count "row"}}.**
