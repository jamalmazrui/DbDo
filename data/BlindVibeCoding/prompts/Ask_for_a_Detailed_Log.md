---
title: Ask for a Detailed Log
task: Checking and debugging
platform: Any
origin: Written for this database
purpose: Have every script keep a full log of what it did, so you and the AI can find a problem without watching a screen.
adapt: Add it to any request for a script or build. Say where logs should go.
applies: Keep a detailed log, and a short console
---

Every script you write for me must keep a detailed log in a logs folder, named for the script and the date and time.

The log must record:

- The environment: the script's path, the interpreter or compiler and its version, the operating system, the current folder, and the full command line.
- Every setting the script uses, and where each came from.
- Every command it runs, with its exit code.
- Every error, with its full message and stack trace.

The console is different: keep it short and friendly, one line per step, and end with one line that says whether it worked and where the log is. Technical detail goes in the log, not on the screen.
