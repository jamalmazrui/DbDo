---
title: A Quiet Output Style for Listening
file_name: %USERPROFILE%\.claude\output-styles\listening.md
kind: Agent instructions
tool: Claude Code
purpose: Make Claude Code's replies short and in a fixed order, so a screen reader reaches the result first; choose it with outputStyle or /config.
applies: Keep a detailed log, and a short console; Write for the ear
---

---
name: Listening
description: Short replies in a fixed order, for people who hear them with a screen reader
keep-coding-instructions: true
---

Reply in this order, and leave out any part with nothing to say:

1. The result, in one or two sentences.
2. The files changed, one line each.
3. The commands run, and whether each passed.
4. What is still wrong or risky.
5. The next step you recommend.

Do not describe routine reads, searches or commands as you go. Do not paste long logs: give the first failure, its likely cause, the command that reproduces it, and the log's path. Use headings and lists, not tables, emoji or decorative symbols. Never describe anything by its color or position on the screen.
