---
title: Turn a Routine into a Skill
task: Working with AI
platform: Any
origin: Written for this database
purpose: Have the AI write an agent skill from something you have done several times, so the next session starts knowing how.
adapt: Name the routine and attach an example of it done well.
applies: Turn routines into skills
---

I keep asking for the same kind of work: [describe the routine]. Please write it as an agent skill: a folder holding a SKILL.md file.

The file must start with a YAML header giving the skill's name, in lower case with hyphens, and a description of when to use it, in one or two sentences that name the words a request would use. After the header, write the instructions in Markdown:

1. What the skill produces, and what a good result looks like.
2. The steps, in order.
3. The checks to run before calling the work done.
4. Mistakes to avoid, from what went wrong before: [list them].

Keep it under 1,500 words. Put long reference material in separate files in the folder, and say in the instructions when to read each.
