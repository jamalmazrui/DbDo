---
title: Accessibility Statement for a Project
file_name: ACCESSIBILITY.md
kind: Project document
tool: People and agents reading the repository
purpose: State a project's accessibility goals, known gaps and testing, for visitors and for coding agents alike.
applies: Write a guide and find a tester
---

# Accessibility

## Our commitment

[Project name] aims to be fully usable with a keyboard and a screen reader. We aim for [WCAG 2.2 level AA, or the platform's guidelines], and we treat an accessibility problem as a bug.

## How it was tested

- Screen readers: [for example JAWS and NVDA on Windows 11, VoiceOver on macOS]
- Automated checks: [for example axe-core in the test suite]
- Last tested: [date]

## Known gaps

- [Describe each known problem, and any way around it.]

## Rules for contributors and coding agents

- New controls use the platform's standard widgets, with labels and keyboard access.
- A change is not done until it passes the automated checks and a short screen reader walk-through.
- Describe interface changes in words, never only in screenshots.

## Reporting a problem

[How to report: an issue template, an email address, or a discussion forum.]
