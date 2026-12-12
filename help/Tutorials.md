# DbDo -- Tutorials

Copyright 2026 by Jamal Mazrui  
MIT License

Ten spoken walks through DbDo, each a real job done from start to finish. Most
run about four minutes; the one on analyzing a dataset runs about eight. Take
walks 0 and 1 first. After that, take whichever matches what you want to do
today: tune in a radio station, track job leads, catalog books, explore music,
search a library, or ask questions of a dataset. Each walk uses a database that
comes with DbDo, so you can follow along without risking anything of your own.

**Simulations, made with AI.** One synthetic voice does the task; a second
answers as a screen reader would. The narrator is Kokoro's Sarah, and the
screen reader is Phonon's Russell, a little faster and flatter, so you always
know which one is talking. The Credits section of DbDo.md says where the voices
come from.

The screen reader answers are written for the middle setting every reader has:
**JAWS at intermediate verbosity**, or **Narrator at its default level 3**. You
hear the name, the kind of control, its value and its state -- and, in a dialog,
the Alt key that jumps straight to it, because that letter is rarely the one you
would guess. You do not hear the beginner's help after each control, since
anybody who knows what a check box is knows that Space toggles it.

Where a walk says to read the current line, use your own say line key -- JAWS
or NVDA with Up Arrow -- rather than anything of DbDo's. It is the habit you
already have, and in this grid a line is a record.

Every key is named in full the first time it appears. If you forget one, press
Control+F1 for the Key Describer and press the key: it says the command's name
and what it does instead of running it.

## How to listen

**Help, Play Tutorials** (Alt+F12) opens the walks in the Homer Player, paused
on walk 0. Press Enter to play, and Down Arrow to move to the next walk. If the
Homer Player cannot start, Windows opens the playlist in whatever program plays
audio files on your computer.

The walks are ordinary mp3 files, one per walk, in the `tutorials` folder
beside this document, with a playlist, `Tutorials.m3u`, that names them in
order. Copy them to a phone or a player to listen anywhere. `TutorialFeed.xml`
lists them as a podcast feed.

## Contents

- [0 - Overview](#0-overview)
- [1 - User Interface](#1-user-interface)
- [2 - Install and Tune In](#2-install-and-tune-in)
- [3 - Find a Station](#3-find-a-station)
- [4 - Track Job Leads](#4-track-job-leads)
- [5 - Catalog Your Books](#5-catalog-your-books)
- [6 - Explore Music](#6-explore-music)
- [7 - Search a Library](#7-search-a-library)
- [8 - Analyze a Dataset](#8-analyze-a-dataset)
- [9 - Conclusion](#9-conclusion)
- [1. Where to Go Next](#1-where-to-go-next)

<!-- walkthrough: written by makeTutorials.py, do not edit between the markers -->

## 0 - Overview

What DbDo is, the ready-made databases and knowledge bases that come with it, how a database is shared, three keys of the screen reader's own, and the table of contents.

**Before you start:** Nothing is needed; this walk is listened to.

### Step 1

DbDo is a database program for people who listen to the screen.

### Step 2

It shows one table at a time as a list of records you move through by row and by column. Every cell can be heard, edited, searched, marked and counted from the keyboard, and the program answers questions about where you are without changing anything.

### Step 3

Think of a table as a stack of index cards. Every card is one item, a radio station, say, and every card asks the same questions: its name, its country, its stream. A record is one card, and a column is one question asked of every card.

### Step 4

A database is not always the right tool. To write about one thing, a document serves better. DbDo earns its keep when you keep many things of the same kind, each with the same questions.

### Step 5

It also comes with ready-made databases, called templates, each a complete example you can use as it is or make your own. These walks are built around them.

### Step 6

Radio comes first: RadioTrail, internet radio stations in English from around the world, each one a key press from playing.

Screen reader:

- 18660 stations from 174 countries.

### Step 7

Then JobTrail, for a job search: openings, the people at each employer, what you sent and what happened.

Screen reader:

- Jobs, contacts, actions, documents and stories, linked to one another.

### Step 8

BookTrail, a catalog of what you read and want to read, in any form.

Screen reader:

- Audio from BARD, text from Bookshare, braille and eBooks, side by side.

### Step 9

And MusicTrail, the greatest albums of ten genres and the people who made them.

Screen reader:

- 100 albums and 270 performers, each album linked to who recorded it.

### Step 10

Two knowledge bases come too, searched by whole words: TalkingBookTopics, sixty thousand books from the National Library Service, and WCAG, the web accessibility guidelines. Walk seven searches both.

### Step 11

Twenty-five more wait in DbDo's library, such as AccessICT, DescribedFilms, TechTraining, the winners of top prizes, and the convention resolutions of ACB and the NFB. Open Template Database, Control plus Shift plus O, lists them with the rest, each with a sentence on what it holds, marked not installed; choosing one downloads it and opens it.

### Step 12: Control+Shift+G

A DbDo database is one file carrying everything it needs, its views, searches, scripts, reports and even audio, so sharing a knowledge base you build is sending that file, or putting it on the web. When someone shares one, Control plus Shift plus G, Get Database, adds it to yours from its path or web address.

Screen reader:

- Get Database dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 13

Two voices take these walks. I am the host; the other voice plays the screen reader. It is a simulation, so your own reader's words may differ a little.

### Step 14: Insert+Up Arrow

You know your screen reader's own keys already, and three of them are worth remembering whenever you feel lost. Insert plus Up Arrow says the line you are on again.

Screen reader:

- ACB Media 1, The United States Of America, ACB Media, blindness, Row 2877 of 18660

Confirm the wording with a live run: buildTutorials -live.

### Step 15: Insert+Tab

Insert plus Tab says what has the focus: its name, its role, and its value or state.

Screen reader:

- Records list view, ACB Media 1, 2877 of 18660

Confirm the wording with a live run: buildTutorials -live.

### Step 16: Insert+T

Insert plus T says the title of the window.

Screen reader:

- DbDo, RadioTrail dot d b, stations

Confirm the wording with a live run: buildTutorials -live.

### Step 17

On a laptop keyboard, Caps Lock usually stands in for Insert, though in some laptop layouts the line command moves to a letter, such as Caps Lock plus L. And if speech goes by before you catch it, your reader can replay it: Insert plus X in some readers, a speech history in others.

### Step 18

DbDo has two keys of its own for the same moments. Shift plus F1 says what the thing you are on is for. Control plus slash says where you are, and pressed twice lists every key. Walk one shows them; for now, just remember they are there.

### Step 19

These walks do not read the guide to you, and they do not cover every command. Each gives you a practical route into one task, so that you feel ready to try the rest yourself. The guide, on F1, has every detail.

### Step 20

Now the table of contents. I say the number and the title; the reader says what the walk covers.

### Step 21

One, User Interface.

Screen reader:

- The window, the record list, the Say keys that ask without changing, the menus, the rules every key follows, and where help lives.

### Step 22

Two, Install and Tune In.

Screen reader:

- The installer, DbDo opening on RadioTrail, a station found by name and playing.

### Step 23

Three, Find a Station.

Screen reader:

- A station that may carry the Seahawks game: searched, filtered, narrowed, put in order and played.

### Step 24

Four, Track Job Leads.

Screen reader:

- JobTrail: a status brought up to date, a job added, notes kept, and the people linked to a job.

### Step 25

Five, Catalog Your Books.

Screen reader:

- BookTrail: what you are reading next, counts by format, and a reading log written as a document.

### Step 26

Six, Explore Music.

Screen reader:

- MusicTrail: from an album to the band that recorded it, to its members, and back.

### Step 27

Seven, Search a Library.

Screen reader:

- Sixty thousand talking books searched by whole words, the best matches first, a news article read as a web page, and a wish list of marked books.

### Step 28

Eight, Analyze a Dataset: the Titanic's passengers, the list the pandas tutorials use, filtered, averaged by group, counted, given a new column and charted.

Screen reader:

- A dataset brought in, profiled, filtered, grouped, counted, charted and handed on.

### Step 29

Nine, Conclusion.

Screen reader:

- What to carry away, the words DbDo uses, and the help built in.

### Step 30

That is the map. Take walks one and two first; then the walk for the database you want most. It is your database, so make it your own as you go.

**Something to try:** Take walks one and two, then the walk for the database you want first.

## 1 - User Interface

How DbDo is laid out and how its keys are chosen, shown in RadioTrail: rows and columns, the Say keys, the menus, the rules behind every key, and the four places help lives.

**Before you start:** DbDo is open on RadioTrail.

### Step 1

DbDo is heard before it is seen. I name each part; the reader shows it.

### Step 2: Alt+Control+D

Alt plus Control plus D, D for DbDo, opens it or brings it forward.

Screen reader:

- DbDo
- DbDo ready

### Step 3: Down Arrow

The main view is a list of records. Down Arrow moves by row, and the reader speaks the record: here, a station's name, its genres, its state and its country.

Screen reader:

- 2 of

Confirm the wording with a live run: buildTutorials -live. Hear keeps only the words that do not depend on the data (10 November 2026).

### Step 4: Right Arrow

Right Arrow moves by column within the record, saying the column's name and its value.

Screen reader:

- genre

RadioTrail shows name, genre, state, country, so Right Arrow from the name reaches the genre (heard in the live run of 28 November 2026).

### Step 5: Shift+O

Now the Say keys. Shift and a letter asks, and changes nothing. Shift plus O is Say Order: first its word, then the answer.

Screen reader:

- Order, name

Confirm the wording with a live run: buildTutorials -live.

### Step 6: Shift+H

One question a key. Shift plus C, C for Cell, says cell, then what is in the cell you are on; Shift plus H, H for Header, says header, then which column it is.

Screen reader:

- Header, genre

Since 26 November 2026 every Shift+letter says its word before its value. Shift+C's value depends on the data, so the walk presses Shift+H, whose answer does not. Confirm the wording with a live run: buildTutorials -live.

### Step 7: Shift+W

Shift plus L says the record lean, just its look: the short label DbDo gives it everywhere. Shift plus W says it whole: every field with a value, then what it is related to.

Screen reader:

- name

Added 23 November 2026, the lean and whole pair. Confirm the wording with a live run: buildTutorials -live.

### Step 8: Shift+8

Alt plus Y, Say Yield, says how many records are in view, and Alt plus Shift plus Y how many are marked; Shift plus 8 says the order and filter.

Screen reader:

- order, filter

Confirm the wording with a live run: buildTutorials -live.

### Step 9: F10

F10 opens the menu bar.

Screen reader:

- Menu bar
- File menu

### Step 10: Down Arrow

Down Arrow to the first item.

Screen reader:

- New Database

### Step 11: Escape

The item, its key, then its letter: learn a key from the menu once, then skip the menu. Escape closes the menu.

Screen reader:

- File submenu

### Step 12: Escape

Escape again leaves the menu bar.

Screen reader:

- Leaving menus

### Step 13

The rules behind every key. A letter is the first letter of a word: Control plus O opens, Alt plus O orders. Control does; Shift asks.

### Step 14: F4

Adding Shift reverses: Control plus J jumps forward, Control plus Shift plus J jumps back. Z is for sleep, so every Z key is a toggle. And each function key is a family: F2 edits, F3 searches again, F4 lists the windows open.

Screen reader:

- Current Windows dialog, RadioTrail, stations

Confirm the wording with a live run: buildTutorials -live.

### Step 15: Shift+F1

In any list, Shift plus F1 says what the item you are on is. Here, what the window's table holds, and its database.

Screen reader:

- Internet radio stations from Radio Browser and SomaFM, with your own verdicts and notes, in RadioTrail.db.

Kit 1.436.0 and later: Current Windows describes each window (10 December 2026). Confirm the wording with a live run: buildTutorials -live.

### Step 16: Escape

Escape closes it.

Back in the list, the reader says the current record again; its words depend on the data, and DbDo itself says nothing, so no Hear line (23 November 2026).

### Step 17: Control+F1

Control plus F1 is the Key Describer: each key says what it does instead of doing it.

Screen reader:

- Key Describer On

### Step 18: Control+O

Now Control plus O only describes itself.

Screen reader:

- Open Database. Control+O.

### Step 19: Control+F1

Control plus F1 again, and it is off.

Screen reader:

- No Key Describer

### Step 20: Alt+F10

When a key will not come to mind, Alt plus F10, the Alternate Menu, lists every command in one list you can search, with its key beside it.

Screen reader:

- Alternate Menu
- Commands, list box

### Step 21: Control+F

Control plus F filters the list: it asks for words.

Screen reader:

- Filter

Typing a letter in the list jumps to the next command with that first letter; Control+F is what narrows it (23 November 2026, recordWalk heard Yield with Regex after typing play).

### Step 22: Enter

I type the word play and press Enter, and the list narrows to the commands with that word.

Screen reader:

- Play Media, Control plus P

Confirm the wording with a live run: buildTutorials -live.

### Step 23: Escape

Escape closes the list without running anything. Help lives in four places, the same in every Homer program. I say which; the reader says the key. The guide.

Screen reader:

- F1

### Step 24

The changes, release by release.

Screen reader:

- Control plus Shift plus F1

### Step 25

The version.

Screen reader:

- Alt plus F1

### Step 26

Where you are, then every key, in a window you can search.

Screen reader:

- Control plus slash, pressed twice, Where Am I

### Step 27

What this walk taught. I name the command; the reader gives the key.

### Step 28

Say how many records are in view.

Screen reader:

- Alt plus Y

### Step 29

Pick a field's fixed value.

Screen reader:

- Control plus F2

### Step 30

Unmark, the reverse of Mark.

Screen reader:

- Slash

### Step 31

Every command in one list.

Screen reader:

- Alt plus F10

**Something to try:** Press Alt plus Delete in any table to hear where you are, and Alt plus F10 whenever a key will not come to mind.

## 2 - Install and Tune In

DbDo installed with what it works best with, opened from anywhere, and on its first run a station from RadioTrail found by name and playing.

**Before you start:** The DbDo setup program is downloaded.

### Step 1

One want: DbDo on this computer, and a station playing, in one sitting.

### Step 2: Enter

I open the downloaded setup program and allow it to make changes.

Screen reader:

- Setup - DbDo dialog
- Welcome to the DbDo Setup Wizard

Confirm the wording with a live run: buildTutorials -live.

### Step 3: Enter

The ordinary installer: Enter takes Next, and the defaults are right.

Screen reader:

- Select Destination Location

Confirm the wording with a live run: buildTutorials -live.

### Step 4: Tab

The last page offers what DbDo works best with, each as a box whose first word is your computer's state read for you: Install, Update or Reinstall.

Screen reader:

- Install mpv, plays a station for Play Media, checked, 1 of 4

Confirm the wording with a live run: buildTutorials -live.

### Step 5

Scripts for the screen reader you use; the mpv player, which plays a station; and, for the AI commands, Ollama and a model, downloaded once. Install and Update are marked; Reinstall is not, since what is current needs nothing.

### Step 6: Space

A planned misstep: clearing a box you need. Space clears it; Space again marks it back.

Screen reader:

- not checked

### Step 7: Space

Space.

Screen reader:

- checked

### Step 8: Alt+Control+D

Enter installs what is marked, and then the key that opens DbDo from anywhere.

Screen reader:

- DbDo
- DbDo ready

### Step 9: Alt+Delete

The first time, DbDo opens RadioTrail: internet radio stations in English, one to a row, in order by name. Alt plus Delete, Say Position, says where I am and how many.

Screen reader:

- 1 of 18660|0 percent

Confirm the wording with a live run: buildTutorials -live.

### Step 10: Control+J

A station I already know is quickest found by its name. Control plus J, Jump, asks which column and what to look for.

Screen reader:

- Jump dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 11: Enter

I leave the column as name, type A C B, and press Enter. The ten streams of the American Council of the Blind come together, and the NFB Radio Network is a jump away.

Screen reader:

- ACB Media 1, The United States Of America, ACB Media, blindness, Row 2877 of 18660

Confirm the wording with a live run: buildTutorials -live.

### Step 12: Control+I

Control plus I, Inspect Record, shows the record in a form, read only. Tab moves from field to field, and Escape closes it.

Screen reader:

- Inspect Record (record 2877 of 18660) dialog
- name, read only, ACB Media 1

Confirm the wording with a live run: buildTutorials -live.

### Step 13: Shift+Slash

Its genre, country, language, and the address it streams from. Escape. Every station also has a profile, a page made from all of this. The question mark, Say What Content, reads it aloud, a paragraph at a time; Control plus Shift plus H, Browse HTML, shows it as a web page.

Screen reader:

- ACB Media 1
- Genre: ACB Media, blindness

Confirm the wording with a live run: buildTutorials -live.

### Step 14: Control+P

Control stops the reading. Now the reason RadioTrail opens first: Control plus P, Play Media, plays the station in the Homer Player.

Screen reader:

- Homer Player, ACB Media 1

Confirm the wording with a live run: buildTutorials -live.

### Step 15: Enter

Escape closes the player. Jump again for another: Control plus J, K E X P, and Enter. Jump looks forward from where I am.

Screen reader:

- KEXP, The United States Of America, afrobeats, alternative, alternative rock, ambient, dj mixes, dj remix, djs, electronic, folk, highlife, hip hop, indie, indie rock, jazz, live sessions, local music, mrcrosby, music, punk, rock, talk, various, Row 9406 of 18660

Confirm the wording with a live run: buildTutorials -live.

### Step 16

Control plus Shift plus J jumps backward to the match before, as Shift reverses everywhere in DbDo. Another database opens with Control plus O, and a template with Control plus Shift plus O, a variation of Open.

### Step 17: Alt+F1

Two help keys belong to this walk. Alt plus F1, About, says which DbDo is installed.

Screen reader:

- About DbDo

Confirm the wording with a live run: buildTutorials -live.

### Step 18: F11

Escape, and F11 asks GitHub whether a newer version is out. If one is, Enter installs it.

Screen reader:

- Checking for a newer version

Confirm the wording with a live run: buildTutorials -live.

### Step 19

Installed, open and playing. If something was left out, run the setup again and mark its box; what is already current costs nothing.

### Step 20

What this walk taught. I name the command; the reader gives the key.

### Step 21

The key that opens DbDo.

Screen reader:

- Alt plus Control plus D

### Step 22

Find a record by one column.

Screen reader:

- Control plus J

### Step 23

Play the station.

Screen reader:

- Control plus P

**Something to try:** Find and play a station you already know, by its name.

## 3 - Find a Station

RadioTrail searched for words, filtered to the stations that mention the Seattle Seahawks, narrowed to Washington, put in order, and one played; then stations marked to keep.

**Before you start:** DbDo is open on RadioTrail.

### Step 1

One want: a station that may be carrying the Seattle Seahawks game, ready to play.

### Step 2: Alt+Control+D

Alt plus Control plus D, D for DbDo, opens it or brings it forward.

Screen reader:

- DbDo
- DbDo ready

### Step 3: Control+Home

Keywords looks from the station I am on, so Control plus Home first takes me to the top of the list.

Screen reader:

- Row 1 of 18660

Confirm the wording with a live run: buildTutorials -live.

### Step 4: Control+K

Control plus K, K for Keywords, searches every column for words: names, genres, notes, all of them.

Screen reader:

- Keywords dialog
- Keywords: edit

Confirm the wording with a live run: buildTutorials -live.

### Step 5: Enter

I type seahawks and press Enter. The cursor moves to the first station that mentions the team.

Screen reader:

- Radio Browser, 99.3 KDRM, Row 2527 of 18660

Confirm the wording with a live run: buildTutorials -live.

### Step 6: F3

F3 goes to the next match, Shift plus F3 to the one before.

Screen reader:

- Radio Browser, CISL "Sportsnet 650" Richmond, BC

Confirm the wording with a live run: buildTutorials -live.

### Step 7: Alt+K

Alt plus K reads every station Keywords finds, from the first, and leaves the cursor where it is. Control stops it. Keywords hides nothing; to see only the matches, filter.

Screen reader:

- Radio Browser, 99.3 KDRM

Confirm the wording with a live run: buildTutorials -live.

### Step 8: Control+F

A planned misstep: Control plus F is not Find here. In DbDo, F is for Filter. Control plus F shows only the records that match, beginning with a choice offered as buttons.

Screen reader:

- Filter Records dialog
- Keywords match button

Confirm the wording with a live run: buildTutorials -live.

### Step 9: Enter

Keywords match is the first button, so Enter presses it. It keeps the records Keywords finds, and its box already holds seahawks, the last keywords.

Screen reader:

- Keywords Match dialog
- Keywords to find: edit, seahawks

Confirm the wording with a live run: buildTutorials -live.

### Step 10: Enter

I press Enter.

Screen reader:

- 7 records match.

Confirm the wording with a live run: buildTutorials -live.

### Step 11: A

Seven: stations in Washington, British Columbia and Idaho. Control plus F again; with a filter in force, buttons for it come first: New filter, And condition, Or condition, Edit filter, Invert filter and Clear filter. A for And condition keeps seahawks and adds a condition.

Screen reader:

- And Condition dialog
- Keywords match button

Confirm the wording with a live run: buildTutorials -live.

### Step 12: M

And condition asks how to give the new condition, just as the first filter did. M for Main columns opens a box for each of the station's own columns.

Screen reader:

- Filter Records dialog, name: edit

Confirm the wording with a live run: buildTutorials -live.

### Step 13: Enter

I move to the state box, type Washington, and press Enter.

Screen reader:

- 5 records match.

Confirm the wording with a live run: buildTutorials -live.

### Step 14: Shift+F

Shift plus F, Say Filter, says both parts, in the words each was asked in, each in its own parentheses.

Screen reader:

- filter: (keywords seahawks) and (state contains Washington)

Confirm the wording with a live run: buildTutorials -live.

### Step 15: Alt+O

Alt plus O, O for Order, offers the same buttons as Show Columns, Alt plus S: Look columns, Prime columns, Main, Standard and All columns, Choose columns and Type columns. Prime columns, the default order, has focus.

Screen reader:

- Order Records dialog
- Prime columns button

Confirm the wording with a live run: buildTutorials -live.

### Step 16: L

L for Look columns sorts by look's columns, name first, the way stations are said. Prime columns puts back the table's own order.

Screen reader:

- Ordered by name, genre, state, country

Confirm the wording with a live run: buildTutorials -live.

### Step 17: Down Arrow

Down Arrow to the second, KIRO in Tacoma.

Screen reader:

- Radio Browser, KIRO -FM, Row 2 of 5

Confirm the wording with a live run: buildTutorials -live.

### Step 18: Down Arrow

Down Arrow again, to the third.

Screen reader:

- Radio Browser, KIRO 710 ESPN Seattle, Row 3 of 5

Confirm the wording with a live run: buildTutorials -live.

### Step 19: Control+P

The sports station. Control plus P plays it.

Screen reader:

- Homer Player, KIRO 710 ESPN Seattle

Confirm the wording with a live run: buildTutorials -live.

### Step 20: SemiColon

Escape. To keep stations, mark them. Semicolon marks the station I am on, and Slash unmarks it; FileDir uses the same keys.

Screen reader:

- Marked

Confirm the wording with a live run: buildTutorials -live.

### Step 21: Control+A

Shift plus Down Arrow marks a station and moves to the next. For a run of records, F8 starts it where I am, and Shift plus F8 completes it where I stop. Control plus A marks every record in view.

Screen reader:

- Marked 5 records

Confirm the wording with a live run: buildTutorials -live.

### Step 22: Control+P

Now the payoff. With records marked, Control plus P plays all of them, one after another, as a playlist.

Screen reader:

- Homer Player, 5 tracks, 99.3 KDRM

Confirm the wording with a live run: buildTutorials -live.

### Step 23: Control+Shift+F

Escape. Control plus Shift plus F clears the filter, and every station is back, the marks kept. Marks stay when DbDo closes, so a marked station is a favorite to come back to.

Screen reader:

- Filter cleared. 18660 records.

Confirm the wording with a live run: buildTutorials -live.

### Step 24

What this walk taught. I name the command; the reader gives the key.

### Step 25

Search every column.

Screen reader:

- Control plus K

### Step 26

Show only the matches.

Screen reader:

- Control plus F

### Step 27

Say the filter.

Screen reader:

- Shift plus F

### Step 28

Order by a column.

Screen reader:

- Alt plus O

### Step 29

Mark a record.

Screen reader:

- Semicolon

### Step 30

Play the marked stations.

Screen reader:

- Control plus P

**Something to try:** Filter RadioTrail for your own team or a favorite genre, then play what is left.

## 4 - Track Job Leads

JobTrail, a job search kept as linked tables: an interview's outcome recorded, a new opening added, a note kept, and from a job to the contact and documents linked to it.

**Before you start:** DbDo is open.

### Step 1

One want: a job search in one place, with nothing forgotten.

### Step 2: Alt+Control+D

Alt plus Control plus D, D for DbDo, opens it or brings it forward.

Screen reader:

- DbDo
- DbDo ready

### Step 3: Control+Shift+O

JobTrail is a template for exactly that. Its records are samples, plainly named as samples, to show the shape before your own go in. Control plus Shift plus O, Open Template Database, lists the templates.

Screen reader:

- Template Databases dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 4: Enter

I choose JobTrail and press Enter. It opens on actions, newest first, so the last thing done is the first thing heard.

Screen reader:

- 2026-09-24, Follow up on the Accessibility Analyst interview, awaiting reply, Row 1 of 7

Confirm the wording with a live run: buildTutorials -live.

### Step 5: Control+T

Control plus T, T for Table, Open Table, lists its tables: jobs, contacts, actions, documents and stories. I choose jobs, and it opens in a window of its own.

Screen reader:

- Open Table dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 6: Enter

Enter.

Screen reader:

- jobs, 4 records, no filter, sorted by employer, title

Confirm the wording with a live run: buildTutorials -live.

### Step 7: Right Arrow

Four openings, each at a different stage. I move to the status column of the Accessibility Analyst job.

Screen reader:

- status, interviewing

Confirm the wording with a live run: buildTutorials -live.

### Step 8: Control+F2

Status has fixed values, so Control plus F2, Pick Value, offers them and nothing is mistyped.

Screen reader:

- status: list box, interviewing, 3 of 7

Confirm the wording with a live run: buildTutorials -live.

### Step 9: Enter

Down Arrow twice to offer, and Enter. F2 would edit the cell as free text instead, as F2 renames a file in Windows.

Screen reader:

- status, offer

Confirm the wording with a live run: buildTutorials -live.

### Step 10: Control+N

Control plus N, N for New, adds a record, and focus goes to its first field.

Screen reader:

- New record

Confirm the wording with a live run: buildTutorials -live.

### Step 11: Shift+A

I fill employer, title and status with F2. Shift plus A, Say Added, says when it was added.

Screen reader:

- added: today at 3:40 PM

Confirm the wording with a live run: buildTutorials -live.

### Step 12: Control+D

A planned misstep: Control plus D deletes a record, D for Delete, and asks first. Escape answers no.

Screen reader:

- Delete this record? No button

Confirm the wording with a live run: buildTutorials -live.

### Step 13: Alt+Shift+N

Escape keeps it. Notes hold what does not fit a column. Alt plus Shift plus N, Edit Notes, opens them in a box of their own.

Screen reader:

- Notes: edit, multiline

Confirm the wording with a live run: buildTutorials -live.

### Step 14: Shift+N

I type a line about the opening, and Control plus Enter keeps it. Shift plus N says it back.

Screen reader:

- Heard about it from a former colleague; apply by Friday.

Confirm the wording with a live run: buildTutorials -live.

### Step 15

Tags work the same way: Alt plus Shift plus T to edit, Shift plus T to hear, single words such as remote, to filter by later. Alt plus Shift plus U edits the posting's web address.

### Step 16: Shift+W

Now the links. Up Arrow to the Accessibility Analyst job. Shift plus W, Say Whole Record, ends with what it leads to, changing nothing.

Screen reader:

- contacts 1, docs 2

Confirm the wording with a live run: buildTutorials -live.

### Step 17: Enter

Enter goes into the related records.

Screen reader:

- contacts: 1 related record

Confirm the wording with a live run: buildTutorials -live.

### Step 18: Down Arrow

The hiring manager, linked as the contact for this job.

Screen reader:

- Pat, Rivera, Example Widgets Company (sample employer)

Confirm the wording with a live run: buildTutorials -live.

### Step 19: Backspace

Backspace comes back up a level, as in FileDir.

Screen reader:

- jobs, Example Widgets Company (sample employer), Accessibility Analyst

Confirm the wording with a live run: buildTutorials -live.

### Step 20: Alt+V

JobTrail also keeps its own questions as scripts. Alt plus V, Invoke Script, lists them; Today shows the actions due, oldest first.

Screen reader:

- Invoke Script dialog, Today

Confirm the wording with a live run: buildTutorials -live.

### Step 21

Escape, for now. When the samples have shown the shape, delete them and add your own.

### Step 22

What this walk taught. I name the command; the reader gives the key.

### Step 23

Pick a fixed value.

Screen reader:

- Control plus F2

### Step 24

Add a record.

Screen reader:

- Control plus N

### Step 25

Say what a record leads to.

Screen reader:

- Shift plus W

### Step 26

Go into the related records.

Screen reader:

- Enter

**Something to try:** Replace one sample job with a real lead of your own.

## 5 - Catalog Your Books

BookTrail, a catalog of books in every form: the next book to read, a count of how books came, a reading log written as a document, and how bookFido fills it from your own libraries.

**Before you start:** DbDo is open.

### Step 1

One want: what to read next, and a record of what I have read, in every form books come in.

### Step 2: Alt+Control+D

Alt plus Control plus D, D for DbDo, opens it or brings it forward.

Screen reader:

- DbDo
- DbDo ready

### Step 3: Control+Shift+O

BookTrail is the template for it.

Screen reader:

- Template Databases dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 4: Enter

I choose BookTrail and press Enter. Each book is heard author first, then series, volume and title, the order it is sorted in, so a series reads in order.

Screen reader:

- Austen, Jane, Pride and Prejudice, library, Row 1 of 6

Confirm the wording with a live run: buildTutorials -live.

### Step 5: Down Arrow

Six sample books: audio from BARD, text from Bookshare, braille, an eBook, and a commercial audiobook. Down Arrow twice.

Screen reader:

- Doyle, Arthur Conan, Sherlock Holmes, 1, A Study in Scarlet, BARD (NLS), Row 3 of 6

Confirm the wording with a live run: buildTutorials -live.

### Step 6: Control+I

Control plus I, Inspect Record, shows every field that has a value in a form, read only; empty ones are left out, and Tab moves from one to the next.

Screen reader:

- Inspect Record (record 3 of 6) dialog
- title, read only, A Study in Scarlet

Confirm the wording with a live run: buildTutorials -live.

### Step 7: Alt+V

Status, format, series, and when it was read. Escape. What to read next is a saved script. Alt plus V, Invoke Script, lists the scripts beside this database.

Screen reader:

- Invoke Script dialog, Reading-By-Year, 1 of 2

Confirm the wording with a live run: buildTutorials -live.

### Step 8: Enter

Down Arrow to Reading List, and Enter. Books in progress come first, then what I want to read, each series in order.

Screen reader:

- Doyle, Arthur Conan, Sherlock Holmes, 3, The Adventures of Sherlock Holmes, Bookshare, Row 1 of 2

Confirm the wording with a live run: buildTutorials -live.

### Step 9: Shift+F

The third Holmes book, in text from Bookshare, then Frankenstein in braille. Shift plus F, Say Filter, confirms the filter the script made.

Screen reader:

- Filter

Confirm the wording with a live run: buildTutorials -live.

### Step 10: Alt+Shift+S

Control plus Shift plus F clears it. Now counts. I move to the format column, and Alt plus Shift plus S, Generate Statistics, asks what to report on.

Screen reader:

- Generate Statistics

### Step 11: UpArrow

Which columns starts on the shown ones. Up Arrow chooses the current column, format.

Screen reader:

- Current column, format

### Step 12: Alt+K

Alt plus K, the kind.

Screen reader:

- Kind

### Step 13: F

F for Frequency.

Screen reader:

- Frequency

### Step 14: Control+Enter

Control plus Enter counts each format.

Screen reader:

- Frequency: format
- audio (BARD), 2
- audio (commercial), 1
- braille, 1

Confirm the wording with a live run: buildTutorials -live.

### Step 15: Alt+Shift+R

The count of each value; for a number column, the sum, average, least and most too. Escape. Alt plus Shift plus R, Run Report, writes a saved report as a document.

Screen reader:

- Run Report dialog, reading log

Confirm the wording with a live run: buildTutorials -live.

### Step 16: Enter

Enter. The reading log, every book finished, newest first, opens to keep or share.

Screen reader:

- Reading Log, heading level 1

Confirm the wording with a live run: buildTutorials -live.

### Step 17

A planned misstep: expecting the report to follow a filter. A report reads the table its definition names, not the records in view. To share only some, filter them and use Export Data, Control plus Shift plus X.

### Step 18: Control+Shift+X

Control plus Shift plus X writes the records in view as a spreadsheet, CSV, JSON or another format.

Screen reader:

- Export Data dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 19

Escape, for now. Typing a whole library in is not the plan. bookFido, a companion Homer program, catalogs the books in your libraries into BookTrail, and once your own books are in, these six samples are removed.

### Step 20

Each book you add takes the same fields, so a reading log, a count by format, or the next in a series comes from the same few keys.

### Step 21

What this walk taught. I name the command; the reader gives the key.

### Step 22

Show a record whole.

Screen reader:

- Alt plus I

### Step 23

Run a saved script.

Screen reader:

- Alt plus V

### Step 24

Report on the grid.

Screen reader:

- Alt plus Shift plus S

### Step 25

Run a report.

Screen reader:

- Alt plus Shift plus R

### Step 26

Export the records in view.

Screen reader:

- Control plus Shift plus X

**Something to try:** Add a book you are reading now, with its format and status.

## 6 - Explore Music

MusicTrail, the greatest albums of ten genres: from an album to the band that recorded it, on to the band's members, and back; an album's article opened; a genre heard in rank order; and the albums counted by decade in a view.

**Before you start:** DbDo is open.

### Step 1

One want: from an album I know, to the people who made it.

### Step 2: Alt+Control+D

Alt plus Control plus D, D for DbDo, opens it or brings it forward.

Screen reader:

- DbDo
- DbDo ready

### Step 3: Control+Shift+O

MusicTrail holds a hundred albums, ten for each of ten genres, and the performers who recorded them.

Screen reader:

- Template Databases dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 4: Enter

I choose MusicTrail and press Enter. Albums are in the books' own order: by genre, and within each genre by rank, so the top blues album comes first, and each album is heard genre and rank first.

Screen reader:

- Blues, 1, Born Under a Bad Sign, Albert King, Row 1 of 100

Confirm the wording with a live run: buildTutorials -live.

### Step 5: Control+J

Control plus J, Jump, finds an album by name. I type A Night at the Opera and press Enter.

Screen reader:

- Hard Rock, 9, A Night at the Opera, Queen, Row 39 of 100

Confirm the wording with a live run: buildTutorials -live.

### Step 6: Shift+W

Shift plus W, Say Whole Record, ends with what this album leads to, changing nothing.

Screen reader:

- performers 1

Confirm the wording with a live run: buildTutorials -live.

### Step 7: Enter

Records here are linked through a table of links, called maps, each with a kind: this album was recorded by one performer. Enter goes in.

Screen reader:

- performers: 1 related record
- Queen

Confirm the wording with a live run: buildTutorials -live.

### Step 8: Shift+W

Queen. Shift plus W again.

Screen reader:

- albums 1, performers 2

Confirm the wording with a live run: buildTutorials -live.

### Step 9: Enter

The album I came from, and two performers: members of the band. Enter, and I choose performers.

Screen reader:

- performers: 2 related records
- Freddie Mercury

Confirm the wording with a live run: buildTutorials -live.

### Step 10: Down Arrow

Down Arrow.

Screen reader:

- John Deacon, Row 2 of 2

Confirm the wording with a live run: buildTutorials -live.

### Step 11: Backspace

Two levels deep. Backspace comes back one, as in FileDir.

Screen reader:

- performers, Queen

Confirm the wording with a live run: buildTutorials -live.

### Step 12: Alt+Backspace

A planned misstep: deep, and not sure how far. Alt plus Backspace returns to the table I started in, from any depth.

Screen reader:

- albums, A Night at the Opera, Row 39 of 100

Confirm the wording with a live run: buildTutorials -live.

### Step 13: Shift+P

What ties one record to another is its prime, a key DbDo builds from the record itself. Shift plus P, Say Prime, says it.

Screen reader:

- A Night at the Opera|Queen

Confirm the wording with a live run: buildTutorials -live.

### Step 14: Shift+U

Every album carries the address of its article. Control plus Shift plus U, Open url, opens it in the browser; Shift plus U says it.

Screen reader:

- https colon slash slash en dot wikipedia dot org slash wiki slash A Night at the Opera Queen album

Confirm the wording with a live run: buildTutorials -live.

### Step 15: Enter

Now a whole genre, in rank. Control plus F, then F for Fields, and I type Vocal Jazz in the genre box.

Screen reader:

- Filter applied. 10 records match.

Confirm the wording with a live run: buildTutorials -live.

### Step 16: Control+Home

Control plus Home goes to the first row. They are already in rank order, since MusicTrail sorts by genre, then rank.

Screen reader:

- Vocal Jazz, 1, Ella Fitzgerald Sings the Cole Porter Song Book, Ella Fitzgerald, Row 1 of 10

Confirm the wording with a live run: buildTutorials -live.

### Step 17: Control+T

Ranked first. Every table can have a window of its own: Control plus T, Open Table, opens performers beside the albums.

Screen reader:

- Open Table dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 18: Shift+F4

Enter. Shift plus F4 says the windows open, and Control plus Tab moves between them; Control plus F4 closes this one.

Screen reader:

- 2 windows: albums, performers

Confirm the wording with a live run: buildTutorials -live.

### Step 19: Control+Shift+T

Control plus F4 closes performers. A database can also sum itself up in views: tables it works out each time it opens. Control plus Shift plus T, Open View, lists MusicTrail's, each with what it shows.

Screen reader:

- Open View dialog
- albums by decade

Confirm the wording with a live run: buildTutorials -live.

### Step 20: Enter

Enter. Each decade, with how many of the albums came out in it. A view only reads, so nothing in it can be changed by mistake; Control plus F4 closes it.

Screen reader:

- 1950, 5, Row 1 of 8

Confirm the wording with a live run: buildTutorials -live.

### Step 21

What this walk taught. I name the command; the reader gives the key.

### Step 22

Say what a record leads to.

Screen reader:

- Shift plus W

### Step 23

Go into the related records.

Screen reader:

- Enter

### Step 24

Come back a level.

Screen reader:

- Backspace

### Step 25

Return to the start.

Screen reader:

- Alt plus Backspace

### Step 26

Open the record's web address.

Screen reader:

- Control plus Shift plus U

### Step 27

Open a view that sums a database up.

Screen reader:

- Control plus Shift plus T

**Something to try:** Pick a genre you love, and follow one album to everyone who made it.

## 7 - Search a Library

TalkingBookTopics, sixty thousand books the National Library Service announced, searched by whole words: a phrase, two words at once, a word left out, a word's start; a saved search that puts the best matches first; one of the magazine's own news articles read as a web page; and books marked and written up as a wish list; and the same search in WCAG, the web accessibility guidelines.

**Before you start:** DbDo is open.

### Step 1

One want: a few good books on a subject I care about, from a library of sixty thousand, and a list of them to keep.

### Step 2: Control+Shift+O

Control plus Shift plus O, Open Template Database, lists the templates.

Screen reader:

- Open Template Database dialog
- BookTrail

Confirm the wording with a live run: buildTutorials -live.

### Step 3: Enter

I choose TalkingBookTopics: every book the National Library Service announced in its magazine since 1997, with its author, narrator and description. Enter.

Screen reader:

- A Is for Alibi, Sue Grafton, Row 1 of 60159

Confirm the wording with a live run: buildTutorials -live.

### Step 4: Control+F

Keywords, Control plus K, finds letters anywhere, so art also finds start and party. In a library this size, whole words serve better. Control plus F, Filter Records.

Screen reader:

- Filter Records dialog
- Keywords match button

Confirm the wording with a live run: buildTutorials -live.

### Step 5: F

A table with a full-text index offers Full-text match, the second button. F for Full-text.

Screen reader:

- Full-Text Match dialog
- Words to find: edit

Confirm the wording with a live run: buildTutorials -live.

### Step 6: Enter

Two words typed together are a phrase. I type civil war and press Enter.

Screen reader:

- 623 records match.

Confirm the wording with a live run: buildTutorials -live.

### Step 7: Down Arrow

Only books that say civil war, not every book with civil in one place and war in another. Down Arrow.

Screen reader:

- Abraham Lincoln and the Civil War, Row 2 of 623

Confirm the wording with a live run: buildTutorials -live.

### Step 8: Control+F

The same marks as Keywords work here: an ampersand means both, a bar means either, an exclamation point leaves a word out, and a star ends a word's start. Control plus F, and N for New filter.

Screen reader:

- Filter Records dialog
- New filter button

Confirm the wording with a live run: buildTutorials -live.

### Step 9: N

N, then F for Full-text.

Screen reader:

- Full-Text Match dialog
- Words to find: edit, civil war

Confirm the wording with a live run: buildTutorials -live.

### Step 10: Enter

I type mystery, ampersand, scotland, ampersand, exclamation point, violence: mysteries set in Scotland, leaving out the violent ones. Enter.

Screen reader:

- 24 records match.

Confirm the wording with a live run: buildTutorials -live.

### Step 11

A planned misstep: a search for scot, hoping for Scotland. Full-text match finds whole words, so scot finds only scot. Scot with a star finds Scotland and Scottish.

### Step 12: Alt+V

Control plus Shift plus F clears the filter. A saved search can rank its matches, best first. Alt plus V, Invoke Script.

Screen reader:

- Invoke Script dialog
- Blindness

Confirm the wording with a live run: buildTutorials -live.

### Step 13: Enter

Guide Dogs finds guide within three words of dog, in any order. I choose it and press Enter.

Screen reader:

- Love on a Leash, Row 1 of 41

Confirm the wording with a live run: buildTutorials -live.

### Step 14: Right Arrow

A word in a title counts most, then the author, then the description, so books most about guide dogs come first. Right Arrow to the passage.

Screen reader:

- passage, a blind woman and her guide dog travel

Confirm the wording with a live run: buildTutorials -live.

### Step 15: Control+T

Escape. The magazine also printed its own news, In Brief. Control plus T, Open Table, and I choose updates.

Screen reader:

- Open Table dialog
- authors

Confirm the wording with a live run: buildTutorials -live.

### Step 16: Enter

U for updates, and Enter. Each row is one article, newest first.

Screen reader:

- Talking Book Topics now on BARD, Row 1 of 612

Confirm the wording with a live run: buildTutorials -live.

### Step 17: Control+Shift+H

An article is written in Markdown, with headings, lists and links. Control plus Shift plus H, Browse HTML, shows it as a web page.

Screen reader:

- Talking Book Topics now on BARD, web page

Confirm the wording with a live run: buildTutorials -live.

### Step 18: SemiColon

The browser's keys read it, H for the next heading; Alt plus F4 comes back. Now a list to keep: on books, Semicolon marks a book I want.

Screen reader:

- Marked

Confirm the wording with a live run: buildTutorials -live.

### Step 19: Alt+Shift+R

Marks stay, so a list grows over days. Alt plus Shift plus R, Run Report, and I choose Wish List.

Screen reader:

- Run Report dialog
- Wish List

Confirm the wording with a live run: buildTutorials -live.

### Step 20: Enter

Enter. Every marked book, with its author, narrator, book number, length and description, and a link to download it from BARD.

Screen reader:

- Wish List, web page

Confirm the wording with a live run: buildTutorials -live.

### Step 21: Control+Shift+O

Escape. The same search works in every knowledge base, those in the library too. Control plus Shift plus O, and I choose WCAG, the web accessibility guidelines.

Screen reader:

- Open Template Database dialog
- WCAG

Confirm the wording with a live run: buildTutorials -live.

### Step 22: Enter

Enter. Each row is one success criterion, in the guidelines' own order: its number, its name and its level.

Screen reader:

- 1.1.1, Non-text Content, A, Row 1 of 86

Confirm the wording with a live run: buildTutorials -live.

### Step 23: Control+F

Control plus F, then F for Full-text match, and I type keyboard trap, in quotes so the two words stay together.

Screen reader:

- Filter Records dialog
- Full-text match

Confirm the wording with a live run: buildTutorials -live.

### Step 24: Enter

Enter. One criterion of the eighty-six, and Control plus Shift plus H would show what the W3C says about it.

Screen reader:

- 1 record matches.
- 2.1.2, No Keyboard Trap, A

Confirm the wording with a live run: buildTutorials -live.

### Step 25

What this walk taught. I name the command; the reader gives the key.

### Step 26

Open a database DbDo ships.

Screen reader:

- Control plus Shift plus O

### Step 27

Keep the records whose words match.

Screen reader:

- Control plus F, then F

### Step 28

Run a saved search, best first.

Screen reader:

- Alt plus V

### Step 29

Show a Markdown field as a web page.

Screen reader:

- Control plus Shift plus H

### Step 30

Mark a record.

Screen reader:

- Semicolon

### Step 31

Write the marked records up.

Screen reader:

- Alt plus Shift plus R

**Something to try:** Find three books on a subject you love, mark them, and run the Wish List.

## 8 - Analyze a Dataset

The passengers of the Titanic, the dataset the pandas tutorials teach with, brought in from a CSV file and asked the same questions: what each column holds, who was older than 35, the average age of men and women, and a chart of ages to hand on.

**Before you start:** DbDo is open, and installed in the usual place, with its data folder.

### Step 1

One want: to learn what a dataset says, the way data scientists do with pandas, without writing a program. DbDo comes with the list they learn on: 891 passengers of the Titanic, with their class, sex, age, fare and whether they survived.

### Step 2: Alt+Control+D

Alt plus Control plus D, D for DbDo, opens it or brings it forward.

Screen reader:

- DbDo

Confirm the wording with a live run: buildTutorials -live.

### Step 3: Control+Shift+I

Control plus Shift plus I, Import, builds a DbDo database from another file: a spreadsheet, an Access file, or, as here, a CSV file of comma-separated values.

Screen reader:

- Import into a new DbDo database

Confirm the wording with a live run: buildTutorials -live.

### Step 4: Enter

I type where the passenger list is, in DbDo's own folder, and press Enter.

Screen reader:

- Imported titanic.csv into a new DbDo database

Confirm the wording with a live run: buildTutorials -live.

### Step 5: Alt+Delete

A column that holds only numbers comes in as numbers, so age compares and sorts as a number, and a blank age stays blank rather than counting as zero. Alt plus Delete, Say Position.

Screen reader:

- 1 of 891|0 percent

Confirm the wording with a live run: buildTutorials -live.

### Step 6: Alt+Shift+S

Before any question, a profile: what each column holds. Alt plus Shift plus S, Generate Statistics. Its kind starts on Profile.

Screen reader:

- Generate Statistics

Confirm the wording with a live run: buildTutorials -live.

### Step 7: Control+Enter

Control plus Enter. One line a column: its kind, how full, what matters. Age is known for 714 of the 891, from under 1 to 80; 342 survived.

Screen reader:

- Profile of 891 records

Confirm the wording with a live run: buildTutorials -live.

### Step 8: Escape

Escape. Now the passengers older than 35. Control plus F, Filter Records, and M for Main columns, a box for each column of the passengers.

Escape closes the report; nothing new is said until the next key.

### Step 9: Control+F

Control plus F, then M.

Screen reader:

- Filter Records dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 10: M

M opens the boxes.

Screen reader:

- edit

Confirm the wording with a live run: buildTutorials -live.

### Step 11: Alt+A

Alt plus A goes to the age box. I type greater than 35, and press Enter.

Screen reader:

- age

Confirm the wording with a live run: buildTutorials -live.

### Step 12: Enter

Enter applies it.

Screen reader:

- 217 records match.

Confirm the wording with a live run: buildTutorials -live.

### Step 13: Alt+S

217, as pandas finds. Only the names and ages, please: Alt plus S, Show Columns, and T for Type columns.

Screen reader:

- Show Columns dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 14: T

T for Type columns.

Screen reader:

- Comma-separated list of column names

Confirm the wording with a live run: buildTutorials -live.

### Step 15: Enter

I type name, comma, age, and press Enter.

Screen reader:

- 2 columns: name, age

Confirm the wording with a live run: buildTutorials -live.

### Step 16: Control+Shift+F

Alt plus O, Order Records, would put them oldest first. Control plus Shift plus F, Clear Filter, brings back all 891.

Screen reader:

- 891

Confirm the wording with a live run: buildTutorials -live.

### Step 17: Alt+Shift+S

Now averages by group. Alt plus Shift plus S, then Alt plus K for the kind, and G for Group.

Screen reader:

- Generate Statistics

Confirm the wording with a live run: buildTutorials -live.

### Step 18: Alt+K

Alt plus K.

Screen reader:

- Kind

Confirm the wording with a live run: buildTutorials -live.

### Step 19: G

G, Group.

Screen reader:

- Group

Confirm the wording with a live run: buildTutorials -live.

### Step 20: Control+Enter

Control plus Enter. It asks which column to group by.

Screen reader:

- Group by which column?

Confirm the wording with a live run: buildTutorials -live.

### Step 21: Enter

I type s e, for sex, and press Enter. Average which number column?

Screen reader:

- Total and average which number column?

Confirm the wording with a live run: buildTutorials -live.

### Step 22: Enter

I type a g, for age, and Enter.

Screen reader:

- In short, male has the highest average age, 30.7266

Confirm the wording with a live run: buildTutorials -live.

### Step 23: Escape

Men averaged 30.7 years and women 27.9; averaging survived instead, 74 percent of women lived and 19 percent of men. Escape. The same dialog makes cross-tabs and counts. Now a chart for a sighted colleague: Alt plus Shift plus G, Generate Graphics, Alt plus K, and H for Histogram.

Escape closes the report; nothing new is said until the next key.

### Step 24: Alt+Shift+G

Alt plus Shift plus G.

Screen reader:

- Generate Graphics

Confirm the wording with a live run: buildTutorials -live.

### Step 25: Alt+K

Alt plus K.

Screen reader:

- Kind

Confirm the wording with a live run: buildTutorials -live.

### Step 26: H

H, Histogram.

Screen reader:

- Histogram

Confirm the wording with a live run: buildTutorials -live.

### Step 27: Control+Enter

Control plus Enter asks which number column; a g for age, and Enter. DbDo draws the chart and opens a web page that says it in words, bar by bar, with the numbers as a table.

Screen reader:

- Histogram

Confirm the wording with a live run: buildTutorials -live.

### Step 28: Control+Shift+X

Escape. To hand the data itself on, Control plus Shift plus X, Export Data, writes what the grid shows to a file: Excel, CSV, Markdown, a web page and more.

Screen reader:

- Export Data

Confirm the wording with a live run: buildTutorials -live.

### Step 29

What this walk taught. I name the command; the reader gives the key.

### Step 30

Bring in a file.

Screen reader:

- Import: Control plus Shift plus I

### Step 31

Keep only some records.

Screen reader:

- Filter Records: Control plus F

### Step 32

Choose the columns, and their order.

Screen reader:

- Show Columns: Alt plus S
- Order Records: Alt plus O

### Step 33

Report on the grid: a profile, groups, a cross-tab, counts.

Screen reader:

- Generate Statistics: Alt plus Shift plus S

### Step 34

Chart it for others.

Screen reader:

- Generate Graphics: Alt plus Shift plus G

### Step 35

Hand it on.

Screen reader:

- Export Data: Control plus Shift plus X

**Something to try:** Bring in a CSV file of your own -- readings from an experiment, a budget, a fitness log -- and ask it the average of one number for each value of another.

## 9 - Conclusion

What to carry away, the words DbDo uses, and the help built in.

**Before you start:** Nothing is needed; this walk is listened to.

### Step 1

To finish: what to carry away, the words DbDo uses, and where to get help. First, the summary. A table is a list you move through by row and column, and every question about where you are is a Shift key that changes nothing.

### Step 2

Keys follow words, so a key can be guessed. I name a word; the reader gives the key.

Screen reader:

- Open: Control plus O
- Order: Alt plus O
- Filter: Control plus F
- Play: Control plus P

### Step 3

Records lead to others.

Screen reader:

- Say Whole Record, ending with what it leads to: Shift plus W
- Into the related records: Enter
- Back: Backspace

### Step 4

The templates are a start, not a museum. Make them yours; when DbDo improves one, Help, Update from Template keeps your copy current.

Screen reader:

- RadioTrail, to listen
- JobTrail, to search for work
- BookTrail, to read
- MusicTrail, to explore
- TalkingBookTopics, to search

### Step 5

When a template improves, Update from Template offers two buttons; Merge, the first, adds what is new and keeps all of yours. And when someone shares a DbDo database, Get Database brings it in from its path or web address.

Screen reader:

- Update from Template: Alt plus H, then U
- Get Database: Control plus Shift plus G

### Step 6: Control+Shift+O

One more, for anyone who builds programs with an AI assistant: BlindVibeCoding, in DbDo's library. Control plus Shift plus O lists it with the rest.

Screen reader:

- Open Template Database dialog

Confirm the wording with a live run: buildTutorials -live.

### Step 7: Control+F

Control plus F narrows the list; I type vibe and press Enter.

Screen reader:

- BlindVibeCoding, not installed, recommended, 409 KB: A toolbox for building apps with AI by ear

Confirm the wording with a live run: buildTutorials -live.

### Step 8: Shift+F1

Shift plus F1 says what the line does not: the kind of database, its license, and what choosing it would download.

Screen reader:

- Knowledge base, shared under CC BY-SA 4.0. From Jamal Mazrui's Blind Vibe Coding collection. Choosing it downloads 409 KB from DbDo's library and opens it.

The hint comes from the library's list (10 December 2026). Confirm the wording with a live run: buildTutorials -live.

### Step 9: Escape

Escape, for now. Opened, it starts on its workflows, from a first app in a chat window to a long project, and Enter on one goes to the prompts to paste, the project files and the skills its steps use.

Escape closes the list and returns to the window; DbDo says nothing new, so no Hear line.

### Step 10

Now the words, in alphabetical order. I say the term; the reader says what it means.

### Step 11

filter.

Screen reader:

- A condition that hides the records not matching it, until it is cleared.

### Step 12

full-text search.

Screen reader:

- A search of whole words through an index, across every record at once: a phrase, either word, a word left out, the best matches first.

### Step 13

link.

Screen reader:

- A row in the maps table that ties one record to another, with a kind, such as recorded or member of.

### Step 14

mark.

Screen reader:

- A flag on a record, for a later command to act on; Semicolon sets it, and Slash clears it.

### Step 15

order.

Screen reader:

- The sort of the list, by a column, ascending or reversed.

### Step 16

pick list.

Screen reader:

- A field's fixed values, offered by Control plus F2, so nothing is mistyped.

### Step 17

prime.

Screen reader:

- The key DbDo builds from a record itself, by which links and merges find it.

### Step 18

query.

Screen reader:

- A question in SQL, answered as a table.

### Step 19

record.

Screen reader:

- One row: one station, one job, one book.

### Step 20

related records.

Screen reader:

- The records a record leads to, through a link or a shared key.

### Step 21

report.

Screen reader:

- A saved layout that writes records as a document.

### Step 22

Say key.

Screen reader:

- Shift and a letter: it asks and changes nothing.

### Step 23

script.

Screen reader:

- A saved question beside a database, run with Alt plus V.

### Step 24

SQLite.

Screen reader:

- The database format DbDo opens: one file, with its tables inside.

### Step 25

template database.

Screen reader:

- A ready-made database that comes with DbDo, opened with Control plus Shift plus O; you work in your own copy of it.

### Step 26

view.

Screen reader:

- A table the database works out each time it opens, counting and ranking its records, opened with Control plus Shift plus T.

### Step 27: Control+F1

Last, help: built in, and the same in every Homer program. With the Key Describer on, Control plus F1, each help key says what it does instead of doing it.

Screen reader:

- Key Describer On

### Step 28: F1

The guide.

Screen reader:

- Documentation|F1|Open the DbDo guide.

The Key Describer speaks the command, its key and what it does, and runs nothing (10 December 2026). Confirm the wording with a live run: buildTutorials -live.

### Step 29: Alt+Shift+F1

The quick start.

Screen reader:

- ReadMe|Alt plus Shift plus F1|Open the quick start.

The Key Describer speaks the command, its key and what it does, and runs nothing (10 December 2026). Confirm the wording with a live run: buildTutorials -live.

### Step 30: Control+Shift+F1

What changed, newest first.

Screen reader:

- History of Changes|Control plus Shift plus F1|Open the history of DbDo's changes, newest first.

The Key Describer speaks the command, its key and what it does, and runs nothing (10 December 2026). Confirm the wording with a live run: buildTutorials -live.

### Step 31: Alt+F1

The version.

Screen reader:

- About|Alt plus F1|Say DbDo's version and release date.

The Key Describer speaks the command, its key and what it does, and runs nothing (10 December 2026). Confirm the wording with a live run: buildTutorials -live.

### Step 32: Shift+F1

What the control or the item with focus is.

Screen reader:

- What This Does|Shift plus F1|Say what the control with focus does, or what the item you are on in a list is.

The Key Describer speaks the command, its key and what it does, and runs nothing (10 December 2026). Confirm the wording with a live run: buildTutorials -live.

### Step 33: Control+Slash

Where you are; pressed twice, every key, in a window you can search.

Screen reader:

- Where Am I|Control plus slash|Say where you are, what has focus and its keys.

The Key Describer speaks the command, its key and what it does, and runs nothing (10 December 2026). Confirm the wording with a live run: buildTutorials -live.

### Step 34: Alt+F12

These walks.

Screen reader:

- Play Tutorials|Alt plus F12|Play the spoken tutorials.

The Key Describer speaks the command, its key and what it does, and runs nothing (10 December 2026). Confirm the wording with a live run: buildTutorials -live.

### Step 35: Shift+F10

Commands that have no key, each with a letter.

Screen reader:

- Context Menu|Shift plus F10|Pick from a menu of the commands that have no key.

The Key Describer speaks the command, its key and what it does, and runs nothing (10 December 2026). Confirm the wording with a live run: buildTutorials -live.

### Step 36: Control+F1

Control plus F1 again, and keys act again. The commands with no key, such as Hotkeys, the tutorials' text and this version's announcement, are on the Help menu and in Alt plus F10.

Screen reader:

- No Key Describer

### Step 37

DbDo dot md, the guide, explains every command and the ideas behind it; Hotkeys dot md lists every key three ways; and the DbDo page on GitHub, at github dot com slash JamalMazrui slash DbDo, has the newest version.

**Something to try:** Open the template nearest your own life, and make it yours.

<!-- walkthrough ends -->

## 1. Where to Go Next

The walks above cover the day-to-day. When you want more:

- **The guide.** F1 inside DbDo opens `DbDo.md`, which explains every command
  and the ideas behind it.
- **Every key.** Control+Slash pressed twice lists every command with its key.
  Control+F1 tells you what one key does without running it.
- **The alternate menu.** Alt+F10 lists every command in one window you can
  filter by typing, the fastest way to find a command whose name you half
  remember.
- **The databases.** DbDo comes with ready-made databases and knowledge bases.
  Each is a different shape of database to practice on, and the one nearest
  your own life is the one to make yours.
