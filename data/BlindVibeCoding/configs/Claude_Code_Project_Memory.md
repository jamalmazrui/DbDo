---
title: Claude Code Project Memory
file_name: CLAUDE.md
kind: Agent instructions
tool: Claude Code
purpose: Point Claude Code at the shared AGENTS.md instructions, so one file serves every agent, and add what is specific to Claude.
applies: Ask for a plan before code
---

# Project memory for Claude Code

@AGENTS.md

## Claude Code specifics

- Before a long task, give a numbered one-line plan, and a one-line note as each part finishes; do not work silently for minutes.
- Use the project's skills in .claude/skills when a task matches one.
- Keep replies free of tables and decorative symbols; my screen reader reads every character.
