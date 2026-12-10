# Workflows for blind vibe coding

Each workflow is a level 2 heading followed by its fields, then its steps, one to a line starting with a number. A name
in braces, such as {prompts: Plan Before Code}, names a record of this database: the build links the workflow to it, and
the step says its title. The tables are configs, guidelines, prompts, resources and skills; a skill is named by its title
and publisher, such as {skills: homer-new-app, HomerDev}.

## Your first app in a chat window
- level: Beginner
- goal: Build a small, useful app, such as a talking timer, in a chat window, and check it by ear.
1. Read {guidelines: Start with one small problem} and choose something you would use this week.
2. Fill in {configs: A Reusable Prompt Template} with your goal, and add {prompts: Accessibility in the First Request}.
3. Send {prompts: Plan Before Code}, answer the questions in one reply, then say go.
4. Run the app and walk through every task with your screen reader, as {guidelines: Check without sight} says.
5. When something fails, send {prompts: Report a Failure with Evidence}.
6. Hear how others began in {resources: Turning Ideas into Assistive Tools with Vibe Coding}.

## Set up an agent for screen reader work
- level: Intermediate
- goal: Give a coding agent standing instructions, so every session starts knowing how you work.
1. Check that you can run the agent by ear, with {guidelines: Choose a tool you can operate}, {guidelines: Turn on the agent's screen reader mode} and {resources: Use Claude Code with a Screen Reader} or {resources: Git, GitHub CLI, and Copilot CLI}.
2. Put {configs: Project Instructions for Any Agent} in the project folder as AGENTS.md.
3. For Claude Code, add {configs: Claude Code Project Memory}, {configs: Claude Code Settings for a Screen Reader} and {configs: A Quiet Output Style for Listening}; for Copilot, add {configs: GitHub Copilot Accessibility Instructions}.
4. Add {configs: Editor Settings for Listening to Code} and {configs: Git Line Endings for Windows Scripts}.
5. In Visual Studio Code, merge {configs: Visual Studio Code Settings for Screen Readers} into your settings.
6. If you like its rules, give the agent {configs: Camel Type Coding Style}.

## A Windows program with the Homer kit
- level: Intermediate
- goal: Build a keyboard and screen reader first Windows program with the HomerDev kit and its skills.
1. Learn what the kit offers in {resources: HomerDev: the Homer Development Kit} and {resources: Homer Skills}.
2. Send {prompts: Start a Windows App with the Homer Kit}, which uses {skills: homer-new-app, HomerDev}.
3. Design the keys and dialogs with {skills: homer-ui, HomerDev}, and the code with {skills: homer-code, HomerDev}.
4. Build and release with {skills: homer-build-release, HomerDev}, following {guidelines: Keep a detailed log, and a short console}.
5. Test the running app with {skills: homer-gui-test, HomerDev}, then by hand.
6. Write its guide with {skills: homer-docs, HomerDev} and its installer with {skills: homer-installer, HomerDev}.

## Test a web page for accessibility
- level: Intermediate
- goal: Test a page with several engines and turn the results into something you can act on.
1. Build a tester with {prompts: Six Testing Engines in One Run} or {prompts: Test Pages by Hand and by Automation}.
2. Flatten the results with {prompts: Flatten Axe Results into Rows}.
3. Let your agent scan its own work with {resources: A Closer Look at Axe MCP Server}.
4. Add a review skill such as {skills: Web Accessibility Wizard, Community Access} or {skills: WCAG Audit Patterns, Seth Hobson (wshobson)}.
5. Remember {guidelines: Know what each claim rests on}: a scan finds only part of the problems.
6. Report the results with {prompts: Accessibility Conformance Report with Free Tools}.

## Add accessibility skills to your agent
- level: Intermediate
- goal: Choose agent skills that check accessibility while the AI writes code.
1. Compare collections in {resources: Accessibility Skills for AI Agents} before installing any.
2. For web work, consider {resources: Accessibility Agents} or {resources: Accessibility Skills by Mike Gifford}.
3. For Windows programs and screen reader scripting, consider {resources: Homer Skills}, such as {skills: homer-screen-reader, HomerDev}.
4. For NVDA add-ons, read {resources: In-Process 10th March 2026} and see {skills: NVDA Add-on Specialist, Community Access}.
5. Write a skill of your own with {prompts: Turn a Routine into a Skill} and {configs: Skeleton for a New Agent Skill}.

## Fix a failing build
- level: Intermediate
- goal: Get from an error to a fix with evidence rather than guesses.
1. Make sure every script follows {prompts: Ask for a Detailed Log}.
2. Send {prompts: Report a Failure with Evidence} with the log attached.
3. Ask for {prompts: Replacement Files, Not Edit Steps}, so the fix drops in place.
4. Follow {guidelines: Let the build do the chores} for anything outside the code.
5. Keep {guidelines: Prefer a build error to a broken app} in mind: do not hide the problem.
6. Commit the fix once it works, as {guidelines: Work in small steps you can undo} says.

## Have two AIs check each other
- level: Advanced
- goal: Improve work by having one AI audit, learn from and extend another's.
1. Read {guidelines: Let one AI audit another}.
2. Give the second AI the first one's work with {prompts: Audit Another AI's Work}.
3. Take the improved version back to the first AI with the same prompt.
4. Stop when neither finds more worth changing, and test the result yourself.
5. Before shipping, ask for an outline with {prompts: Read Code by Structure} to review it by ear.

## Keep a long project going
- level: Advanced
- goal: Carry decisions and lessons across many sessions and chats.
1. Keep decisions in the project's own files, with {configs: Project Instructions for Any Agent}.
2. Near the end of a long chat, send {prompts: Write a Transition Brief}, as {guidelines: Move long work with a brief} says. In a project folder, {guidelines: Keep session briefings} does the same at every session's start and end.
3. Turn repeated work into skills, as {guidelines: Turn routines into skills} says.
4. Share what several apps need, as {guidelines: Share what other apps can use} says.
5. Before running anything unfamiliar, send {prompts: Check a Command Before Running It}.

## A large feature, spec first
- level: Advanced
- goal: Build a large feature in separate sessions: a spec, the build, your own testing, and a fresh review.
1. Describe the feature, then send {prompts: Write a Feature Spec First} and answer its questions.
2. Start a new session and have it build from the approved spec, following {prompts: Ask for a Detailed Log}.
3. Test the feature yourself, by keyboard and screen reader, as {guidelines: Check without sight} says.
4. In another new session, ask for a review, as {guidelines: Review in a fresh session} says, using {prompts: Summarize a Change by Ear}.
5. Show the result to a few users before release, as {guidelines: Bring users in early} says.
