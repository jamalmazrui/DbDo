---
table: recipes
sort: name
description: Every recipe, by name, with its times and steps: a cookbook of your own to print or share.
---
# My Cookbook

Prepared {{today}} from RecipeTrail.

{{#each records}}
## {{name}}

{{#if summary}}
{{summary}}
{{/if}}

{{#if course}}
- Course: {{course}}
{{/if}}
{{#if cuisine}}
- Cuisine: {{cuisine}}
{{/if}}
{{#if prep_minutes}}
- Preparation: {{prep_minutes}} minutes
{{/if}}
{{#if cook_minutes}}
- Cooking: {{cook_minutes}} minutes
{{/if}}
{{#if servings}}
- Serves: {{servings}}
{{/if}}

{{#if steps}}
{{steps}}
{{/if}}

{{/each}}

**{{count}} {{plural count "recipe"}}.**
