---
title: Camel Type Coding Style
file_name: CamelType.md
kind: Style guide
tool: Any AI assistant
purpose: Give an AI a coding style built for reading code by ear: type prefixes on names, one-line conditions, and sorted declarations.
applies: Read code by structure
---

# Camel Type coding style

Camel Type is a coding style by Jamal Mazrui, made for reading and writing code with a screen reader. Follow it unless a language or API requires otherwise.

## Names

- Prefix variable and argument names with their type: a array, b boolean, bin binary buffer, dt date-time, f file, h window handle, i integer, l list, n real number, s string, d dictionary, o other object, v variant of unknown type. For other objects, use the class name in lower camel case or a common abbreviation, such as pd for Pandas.
- Use lower camel case for functions, methods, properties, events and variables, as far as the language allows.
- Name a constant like a variable with c_ in front, such as c_sFormat.

## Structure

- Define functions, not subprocedures, even when the result does not matter.
- Write a simple if-then on one line, condition and consequence together.
- Prefer for-each loops over index counters where they read as well.
- Declare variables at the top of the program or function, one statement per type, names in alphabetical order, with the statements themselves in alphabetical order.
- Avoid magic numbers: pass a language's named constant, or define your own constant above the variable declarations.

## Other rules

- Prefer double quotes for strings.
- Python: one import statement for built-in modules and another for third-party modules, each in alphabetical order.
- JavaScript: one import or require statement per module, one per line, in alphabetical order.
