# Guidelines for blind vibe coding

Each guideline is a level 2 heading followed by its fields. The first twelve come from the nonvisual development
checklist of the Blind Vibe Coding directory; the rest from the working rules of the Homer Development Kit.

## Start with one small problem
- area: Planning
- source: Blind Vibe Coding checklist
- guidance: Pick one small, low-risk problem. Write down who will use the app, what goes in, what comes out, and how you will know it works.
- why: A small first app teaches the whole cycle of asking, building, checking and fixing, and a mistake costs little.

## Put accessibility in the first request
- area: Prompting
- source: Blind Vibe Coding checklist
- guidance: Ask from the start for real labels, full keyboard use, sensible focus, and clear spoken status and error messages. Prefer standard controls; for a Python window, ask for wxPython rather than tkinter.
- why: An AI builds what it is asked for. Accessibility added later means rework, and some designs cannot be fixed without starting over.

## Ask for a plan before code
- area: Planning
- source: Blind Vibe Coding checklist
- guidance: Ask the AI for a plan first, listing the files and commands it intends to use, and answer its questions before it starts.
- why: A plan is short enough to check by ear. Code written on a wrong guess is long, and hard to review without sight.

## Choose a tool you can operate
- area: Tools
- source: Blind Vibe Coding checklist
- guidance: Check that you can read the whole answer, hear when work is done, answer permission prompts, and review changed files with your screen reader.
- why: A tool good at writing code is no help if you cannot hear its answers or approve its steps.

## Work in small steps you can undo
- area: Building
- source: Blind Vibe Coding checklist
- guidance: Keep a history you can roll back, such as Git, and commit each working step, so you can always return to a known good version.
- why: An AI can break working code while fixing something else. A saved good version turns a bad change into a small setback.

## Read code by structure
- area: Checking
- source: Blind Vibe Coding checklist
- guidance: Use outlines, symbol search, small files and clear names, rather than reading generated code only line by line.
- why: Listening is linear. Structure lets you jump to the part that matters instead of hearing every line.

## Check without sight
- area: Checking
- source: Blind Vibe Coding checklist
- guidance: Run the program and use tests, logs, exit codes, error messages, linters and accessibility scanners. Then walk through every task with your screen reader and keyboard.
- why: Sighted developers often check by looking. Gathering evidence is the nonvisual way, and it is simply good engineering.

## Give the AI evidence when something fails
- area: Checking
- source: Blind Vibe Coding checklist
- guidance: Give the exact error text, the steps to reproduce it, and the log. Have command-line tools print a short console message and keep the details in a log file.
- why: An AI guesses when it lacks facts. Exact words and a log let it find the real cause on the first try.

## Protect yourself
- area: Safety
- source: Blind Vibe Coding checklist
- guidance: Never paste passwords, keys or private data into an AI service. Read commands before you approve them. Avoid projects that handle money, medical decisions or credentials until you have experience.
- why: An AI can send data where you did not mean it to go, and a command can delete or change more than it seems.

## Know what each claim rests on
- area: Checking
- source: Blind Vibe Coding checklist
- guidance: Ask whether a claim rests on the AI's explanation, a passing test, an automated scan, or real use. Only real use proves the app works for people.
- why: An AI can say code works when it does not. Knowing the kind of evidence tells you how much to trust the claim.

## Check the platform's own rules
- area: Building
- source: Blind Vibe Coding checklist
- guidance: Learn the packaging and review requirements of your platform: NVDA add-ons, JAWS scripts, Mac automation, browser extensions, mobile apps and Alexa add-ons each have their own.
- why: An app that works on your computer can still be refused by a store or break a screen reader for others.

## Write a guide and find a tester
- area: Documenting
- source: Blind Vibe Coding checklist
- guidance: Write a short, screen reader friendly guide covering installation, keyboard commands and known limits, and have someone else try the app before you share it widely.
- why: You know your app too well to notice what confuses a newcomer.

## Let one AI audit another
- area: Working with AI
- source: Homer Development Kit
- guidance: Ask a second AI to evaluate, learn from and extend the first one's work, with tests and screen reader checks as the measure, until neither finds more to change.
- why: Each assistant has blind spots of its own. A second reviewer catches errors the first one repeats with confidence.

## Answer the questions before they are asked
- area: Prompting
- source: Homer Development Kit
- guidance: When an AI asks clarifying questions, keep your answers. Next time, put them in the prompt as questions and answers, so the work starts right.
- why: A round of questions costs a turn. Answered questions in the prompt carry your decisions to any AI, in any chat.

## Ask for whole files, not edit steps
- area: Working with AI
- source: Homer Development Kit
- guidance: Ask for complete replacement files, delivered together, rather than instructions to find and change lines by hand.
- why: Finding a line by ear is slow, and one slip breaks the program. A whole file is easy to drop in place and to roll back.

## Let the build do the chores
- area: Building
- source: Homer Development Kit
- guidance: Have the build script fetch what it needs, delete retired files, and make other fixes to the machine, each with a log line, so the same few commands always work.
- why: Every manual step is a chance to miss something, and the steps are lost by the next time they are needed.

## Keep a detailed log, and a short console
- area: Building
- source: Homer Development Kit
- guidance: Every script logs its environment, settings, each command with its exit code, and every error. The console gives one friendly line a step and says where the log is.
- why: A full log lets you and the AI diagnose a problem after the fact, while a quiet console is easy to follow by ear.

## Prefer a build error to a broken app
- area: Building
- source: Homer Development Kit
- guidance: Implement each feature fully and let the build fail loudly when something is wrong, rather than shipping a feature that does not work as advertised.
- why: A build error is found and fixed by you; a broken feature is found by your users.

## Learn by automated test cycles
- area: Checking
- source: Homer Development Kit
- guidance: When unsure whether something works, have the build try it with a guarded test and log the result, then improve the next cycle from the log, rather than checking by hand.
- why: Automated cycles repeat the check every build, and they save your time for the tests only a person can do.

## Decide the reversible choices
- area: Working with AI
- source: Homer Development Kit
- guidance: Let the AI weigh the options and make choices that are easy to undo, explain each hard choice in a line, and keep a way back. Try the result, then adjust.
- why: Many choices are hard to judge in the abstract and easy to judge once tried. Waiting for a ruling stalls the work.

## Share what other apps can use
- area: Building
- source: Homer Development Kit
- guidance: Build a capability that several apps need once, in a shared kit or library, and have each app get it from there.
- why: One shared version behaves the same everywhere, and a fix in one place fixes every app.

## Write for the ear
- area: Documenting
- source: Homer Development Kit
- guidance: Write help and guides at about a ninth grade reading level, in plain language, with headings and lists rather than tables, and link text that says where it goes.
- why: Plain, well-structured text is faster to hear and to navigate, without giving up technical accuracy.

## Link only what you have checked
- area: Documenting
- source: Homer Development Kit
- guidance: Include a web address only after opening it and confirming it says what you claim. Otherwise name the resource without a link.
- why: AIs invent plausible addresses. A broken or wrong link costs a reader more than no link.

## Move long work with a brief
- area: Working with AI
- source: Homer Development Kit
- guidance: Before a long chat runs out of room, have the AI write a transition brief of history, decisions, learnings and next steps, and give it to the new chat.
- why: A new chat starts knowing nothing. A brief carries the hard-won lessons forward.

## Turn routines into skills
- area: Working with AI
- source: Homer Development Kit
- guidance: When you ask for the same kind of work again and again, have the AI write it as an agent skill, and add the lessons of each mistake.
- why: A skill loads only when a task needs it, so a session starts knowing how without a long prompt.

## Review in a fresh session
- area: Working with AI
- source: BITS Development list
- guidance: Have a new session, with none of the building session's history, review the finished work, and test it yourself before you merge it.
- why: The session that wrote the code shares its own assumptions; a fresh one reads the code as it is.

## Keep session briefings
- area: Working with AI
- source: BITS Development list
- guidance: Keep a briefings folder in the project. Start each session by having the AI read the latest briefing, and end it by having the AI write what happened since.
- why: A briefing keeps a session's start short and cheap, and leaves a searchable record of each session.

## Bring users in early
- area: Planning
- source: BITS Development list
- guidance: Show a plan or an early build to a few of the people who will use the app, before the design is settled, not only after it ships.
- why: Users who do not code still know what they need, and a change is cheapest while the design is open.

## Turn on the agent's screen reader mode
- area: Tools
- source: Homer Development Kit
- guidance: Use the screen reader mode your coding agent offers, such as Claude Code's axScreenReader setting, and turn down motion and chatter.
- why: Plain, labeled lines and numbered menus are far faster to follow by ear than redrawn boxes and spinners.
