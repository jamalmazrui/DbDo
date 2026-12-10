---
title: GitHub Copilot Accessibility Instructions
file_name: .github/copilot-instructions.md
kind: Agent instructions
tool: GitHub Copilot
purpose: Give Copilot standing instructions to build accessible interfaces and to answer in a form a screen reader reads well.
applies: Put accessibility in the first request
---

# Instructions for Copilot in this repository

The person working here uses a screen reader. Keep answers in plain headings and lists, quote errors exactly, and prefer complete files over partial edits.

## Accessible code by default

- Use native, semantic elements and the platform's standard controls before custom ones.
- Every control has a visible or programmatic label that matches its purpose.
- Everything works from the keyboard, in a logical order, with focus that is always visible and never trapped.
- Status changes and errors are announced in words, such as through a live region on the web.
- Meaning never depends on color, shape or position alone.
- Aim at WCAG 2.2 level AA for web content.

## When you suggest a change

- Say how it affects keyboard and screen reader use.
- Add or update a test that would catch an accessibility regression where the project has tests.
