---
title: Write a Feature Spec First
task: Planning and review
platform: Any
origin: Written for this database
purpose: Have the AI write a full specification of a large feature, with its keys, screens and tests, before any session writes code.
adapt: Describe the feature in a few paragraphs. Use a new session to build from the approved spec, and another to review the result.
applies: Ask for a plan before code; Review in a fresh session
---

I want to add a feature to my program: [describe what it should do, who will use it, how it should behave, and how I will know it works].

Before any code, write a specification as a Markdown file, for my approval:

1. Summary: the problem it solves, for whom, and what changes, in three or four sentences.
2. Today: how the program behaves now, checked against the code, naming the files you looked at.
3. Principles: three to five rules that settle tie-breakers, such as "nothing changes for people who do not turn this on."
4. The keyboard walk-through: every key, menu item and dialog, in order, with what the screen reader should say at each step.
5. Design: the files and functions to add or change, and why.
6. Tests: what will be tested automatically, and what I must test by hand with my screen reader.
7. Open questions, numbered, for me to answer.

I will answer the questions and approve it. A new session will then build from it, free to depart from it where it must, as long as each departure is written down.
