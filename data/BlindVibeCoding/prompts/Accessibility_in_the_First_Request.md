---
title: Accessibility in the First Request
task: Interfaces
platform: Any
origin: Written for this database
purpose: Put accessibility into the first request, so the AI builds it in rather than adding it later.
adapt: Name the kind of program and the platform. Keep the list of requirements; add your own.
applies: Put accessibility in the first request
---

Build [describe the program] for [Windows, the web, Mac, iPhone, Android]. It must work fully with a keyboard and a screen reader from the start:

- Use the platform's standard controls, not custom-drawn ones. For a Python window, use wxPython rather than tkinter.
- Give every control a real label, and an access key from the first letter of its label where the platform allows.
- Put focus somewhere sensible when each window opens, and return it where it was when a dialog closes.
- Say status and errors in words the screen reader announces: what happened, and what to do next.
- Make every action reachable from the keyboard, with keys listed in the help.
- Never rely on color, position or sound alone to carry meaning.

When you finish, list how you met each point, and what I should test by hand with my screen reader.
