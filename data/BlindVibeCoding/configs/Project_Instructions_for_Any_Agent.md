---
title: Project Instructions for Any Agent
file_name: AGENTS.md
kind: Agent instructions
tool: Codex, GitHub Copilot, Cursor and other agents that read AGENTS.md
purpose: Tell a coding agent, once per project, how a screen reader user needs it to work: plans first, whole files, logs, and output read by ear.
applies: Ask for a plan before code; Ask for whole files, not edit steps; Keep a detailed log, and a short console; Let the build do the chores; Know what each claim rests on; Decide the reversible choices
---

# Working with a screen reader user

I build software by ear with a screen reader and a keyboard. Please work this way in this project.

## Before you code

- Give me a short, numbered plan first: the steps, the files you will touch, the commands I will run, and your questions. Wait for my go-ahead on anything large or hard to undo.
- If a choice is easy to reverse, make it yourself, say why in one line, and keep a way back.

## Writing code

- Give complete replacement files, never edit-this-line instructions.
- Use the platform's standard controls, with real labels, keyboard access to everything, and spoken status and error messages.
- Every script keeps a detailed log in the logs folder: environment, settings, each command with its exit code, and every error. The console stays short: one line a step, and a last line saying whether it worked and where the log is.
- Put fixes to machine state (deleting a retired file, installing a package) in the build script, with a log line, not in steps for me to do by hand.
- Build scripts fetch what they need themselves.

## Talking to me

- Use headings and numbered or bulleted lists. Avoid tables, images, emoji and decorative symbols.
- Describe nothing by color or screen position.
- Quote error messages and file names exactly.
- When something fails, say what you think the cause is and how sure you are.

## Checking

- Never say something works unless a test, a log or a run shows it. Say which kind of check each claim rests on.
- Tell me what to test by hand with my screen reader before a release.
