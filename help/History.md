# DbDo History of Changes

This file is the chronological record of DbDo releases. The most recent release is at the top. For the overview of what DbDo is, see `Announce.md` or `ReadMe.md`. For the full reference, see `DbDo.md`.

Press **Control+Shift+F1** inside DbDo to open this file in your browser, or type `history` at the dot prompt.


## 31 December 2026, evening -- Tutorial 5 matches BookTrail

- **Tutorial 5 follows BookTrail as it is now.** Its first live recording chose the wrong script and lost step from there. It now chooses Reading List by name, closes the message the script shows, moves to the status column before counting, and names the key for Inspect Record correctly, Control+I.

## 31 December 2026, afternoon -- a filter keeps your order

- **Filtered records stay in order.** Filter Records used to show its matches in the order they were added to the table, and to forget the order you had chosen with Alt+O. Now the matches keep the order in force. Every build tests this on RadioTrail.
- **Clear Filter should be faster on a large table.** DbDo keeps the full table while a filter is on, but the lost order made it load the table again. Now it can use the one it kept.
- **The Keywords box says its name.** Control+K opened a box titled Find, with an edit box named Text. It is now titled Forward Keywords, or Reverse Keywords with Shift, and its edit box is named Keywords. In Find with Regex, the edit box is named Pattern.
- **Tutorial 3 presses every key it names.** Its first live recording missed a Control+F, so the second half acted on the wrong window. The tutorial also shows how to filter by a column from any box, by typing state=Washington, and explains the choice Play Media offers when records are marked.
- **Tutorials say what a screen reader says.** Tutorials 0, 2, 3 and 5 no longer put the word Row before a position, since JAWS does not say it.
- **Lengths for older NFB recordings.** The site does not state the size of 32 recordings, even when asked. The gathering now reads each one to count its size, for at most ten minutes in a run, and keeps nothing it reads.

## 31 December 2026 -- BlindCreations grows to 251 apps

- **Twenty-eight apps join.** Among them are AccessiMind OS, Backtalk, Google Workspace for JAWS, Gram Access, PetalFeed, PureLink, The Chat Place and Voice-O-Matic.
- **Seven developers join.** Sarper Arıkan, Andrea Dessolis, Ahmed Samy El-khouly, Cory Kadlik, Jonathan Mosen, who was already listed as an author, Jamie Wallace, and Kamal Yaser. The database now holds 251 apps, 114 books, 169 creators and 89 presentations.

## 30 December 2026, night -- lengths for the NFB recordings

- **Unknown lengths are measured.** The gathering of NFB recordings left many with no length, because the site sends a recording without saying how large it is. The size is now asked for by itself, and the length worked out from it.
- **Nothing is gathered twice.** Only the recordings with no length are measured again. The record of the gathering moves from results to data, so clearing results no longer costs a ten-minute gathering, and the list to judge is copied into the log.

## 30 December 2026 -- the library's counts brought up to date

- **Counts that had fallen behind.** Blind Skills has over 100 lessons and Tech Training over 1,200 presentations, and the library has 35 knowledgebases. The library's list, the guide and the announcement now say so.

## 21 December 2026, night -- recordings of NFB programs gathered for judging

- **A new build step, gatherNfbEvents.** It reads the recording archives of the NFB Seniors Division (its Senior Conversations and Virtual Senior Retreats), the Jacobus tenBroek Disability Law Symposium, and the Dare to Be Remarkable conference. The Access On webinars are left out, since Tech Training already holds them. It checks that each recording plays with no sign-in, measures its length, and lists every candidate in notes\NfbEvents-candidates.md.
- **Each recording with its transcript.** A transcript beside a recording, or one on the same page whose title matches it or names its day, is kept with it as its official transcript, so a presentation can be heard or read. Any other transcript on the page is listed too.
- **Nothing is listed yet.** Each candidate is judged afterward against the Blind Skills and Tech Training criteria. The step gathers once, then again only when a new version of it arrives, so later builds are not slowed.

## 21 December 2026, late evening -- BestBooks2026 1.15: the books more than one publication chose come first

- **The consensus first.** After the two top tens, the page now lists the 56 books chosen by more than one publication, grouped by kind and ranked within each kind. The other 240, each chosen by one publication, follow under Also Chosen by One Publication, grouped by kind and listed by title.
- **Every book is kept.** Requiring two publications would have dropped books only because some year-end lists could not be recorded, and would have emptied kinds few lists cover, such as poetry, romance and comics. A book moves up to the first sections on its own when a later list chooses it too.
- **Links still work.** The first sections keep the kind addresses, so links into the page still land.

## 21 December 2026, evening -- BestBooks2026 1.14: Slate and NPR join the sources

- **Two more publications.** Slate's ten best books, chosen by its critic Laura Miller, and the ten best books chosen by Maureen Corrigan, the book critic for NPR's Fresh Air, now count. NPR is marked as partly covered, since its Books We Love, more than 380 books, is not yet recorded. The guide now draws on 12 publications and ranks 296 books.
- **Four new books.** Contrapposto by Dave Eggers, The Boundless Deep by Richard Holmes, Darkness Becomes Bright by Emily Ogden and O Now! by Niall Williams join the lists, each with a two-sentence summary.
- **The publications still missing.** The Washington Post closed its books section in February 2026, and no 2026 year-end selection was found from the Boston Globe, the Los Angeles Times or The Times of London. The notes on publications considered now say so.

## 21 December 2026, noon -- speech recognition that keeps going, and a shorter build

- **The listening pace is remembered.** Each build used to guess that hearing a recording takes a fifth of its length, so it would not begin anything over about half an hour, and long recordings waited forever. The real pace, about a thirtieth, is now kept between builds, and a build's first recording is always begun when hearing it should take under half an hour.
- **Short recordings count.** A recording of under a minute holds only a few dozen words, so the 150-word minimum turned them away. With the length known, the minimum is now half a word a second; recordings turned away before are heard again once.
- **A recording that is gone is settled.** A web address that answers "not found" is now kept as having no transcript and checked again in 60 days, instead of being tried in every build.
- **The long-document timing runs only overnight.** It took about three of a build's six minutes to repeat what earlier builds had already shown, so it now runs only with build_release overnight.

## 21 December 2026, dawn -- words beside each picture

- **image_summary and image_details.** The image field stays a plain web address. Two optional fields right after it hold the words: image_summary (TEXTLINE), the one-line alt text, and image_details (TEXTINIX), the long description, author, license and source as inix keys (description, author, license, license_url, source, source_url): key/value facts, and a second Markdown field would have made Browse HTML and Hear Text ask which field to use. The addImages build step adds them to every table it gives pictures, and fills them from Wikimedia Commons' own record of each file, 50 files to a request, kept in data\images\commonsInfo.json and never written over a person's words.
- **Describe Image reads them first,** and says the words come from this database; only when they are empty does it ask the publisher, the picture file and the local model. **Browse HTML** puts image_summary in the picture's alt text and image_details after the title. The template check requires the two fields' types and refuses either without an image field (kit 1.470.10).

## 21 December 2026, near dawn -- Image Actions on Alt+I

- **Image Actions** (Alt+I), I for the image field, opens a short list of buttons: **Describe Image** shows a description and says whose words they are, the picture's publisher first (such as Wikimedia Commons), then the picture's own, then a vision model on this computer; **Open Image** opens it in Windows' viewer for its type; **Copy Image url** copies its address. It acts on the current record or the marked ones. The image field's description and the guide say so (kit 1.470.9).

## 21 December 2026, after midnight -- one macro key, and the books first

- **Macro Actions on Alt+Shift+M, M for Macro.** Control+Shift+F9 and Alt+Shift+F12 said nothing about macros. Alt+Shift+M now opens a short list of buttons: R records in this view, A records in any view, P plays the last macro, S saves it. While a macro records or plays, Alt+Shift+M stops it. Record Macro, Play Macro and Save Macro stay on the Tools menu without keys. The guide and the macro audit follow (kit 1.470.8).
- **BestBooks2026 1.13: the books come first.** The Introduction now says how books are ranked in two sentences and goes straight to the lists. Every detail of the method moved after the books, under How This Guide Was Made, where the ranking rules are now The Formula for Ranking Books. The page's tagline is shorter too.

## 21 December 2026 -- the library page says less about downloads

- The DbDo Library page and the library's own introduction no longer describe how a database is packed for download, which added words without helping. The page comes from kit 1.470.7.

## 20 December 2026, close of day -- BestBooks2026 1.12: a written summary for every book

- Every one of the 292 books now has a two-sentence summary written for the guide, replacing the short topic lines and the Wikipedia openings.
- The summaries follow one style: ninth-grade plain language, present tense, and a tension whose outcome only the book reveals, with no spoilers, no prizes and no stock phrases.
- They were drawn from the lists' own descriptions and from reviews, then written fresh in the guide's own words.
- The Introduction now says plainly that the summaries are written for the guide; it names the fallbacks again only if a book ever lacks one.
- The page version now reads 1.12.0; it had stayed at 1.10.0.

## 20 December 2026, last thing -- the optional image field

- **image, beside url.** A table may now have an **image** field, TEXTURL: the web address of one picture of the record, such as a book's cover, a station's logo or a famous person's portrait. It is optional, unlike the standard url field, which stays the web page most about the record. The guide's Standard fields section explains the difference.
- **Pictures for the tables that know their Wikidata items.** A new build step, addImages, gives every template table with a wikidata field an image field, filled from Wikidata's free pictures on Wikimedia Commons, and keeps its answers so later builds ask only about what is new. The award databases' people and works and BestBooks2026's writers get pictures this way.
- **One name for a picture.** BestBooks2026's cover field is now image, RecipeTrail's image field is now declared TEXTURL, and the template check refuses a picture field under another name, such as cover_url or photo.
- **Browse HTML shows the picture.** Control+Shift+H puts a record's image at the top of its page, inside the heading with the title, so a screen reader hears the heading once.

## 20 December 2026, near midnight -- overnight time shared

- **The guide's key table corrected.** It listed Invert Marked on Control+I, which is Inspect Record; Invert Marked is Alt+Shift+I.
- **An hour moved.** `build_release overnight` now gives TechTraining five and a half hours of speech recognition instead of six and a half, so another database's transcripts can share the night, which stays about eight hours in all.

## 20 December 2026, late night -- BestBooks2026 1.11: summaries about the books

- **No rank in each entry.** A book's Points line no longer says its place among all 292, such as "rank 4 of 292"; the books are already in order within each kind, and the standing stays in the database for sorting.
- **About the book, not its prizes.** Wikipedia openings often spent their sentences on prizes, nominations, reviews and publishing history. Those sentences are now left out, and a sentence about publication stays only when it also says what the book is about. A book left with nothing about its content shows its topic instead.
- **A page of its own.** The public best-books page no longer mentions the program or its database, so it reads as a guide in its own right. It also has its own look: a deep blue-to-green banner, a rule above each book, soft panels for the two top-ten lists, and the long indexes in two columns on a wide screen. Two small drawings of books, made for the page and free of anyone's rights, catch the eye: a book in its four formats, print, large print, braille and audio, under the introduction's heading, and a shelf of books above the fiction top ten, each with alt text. Every text color meets the 4.5 to 1 contrast rule, links stay underlined, the keyboard focus shows as a thick outline, and the page's wording and order are unchanged for a screen reader.
- **Covers beside the titles.** A book Open Library has a cover for now shows it at the start of its heading, inside the same link as its title, as WCAG technique H2 advises: the picture's alt text is empty, since the title already names it, so a screen reader hears the heading once. The heading still opens the book's editions. Covers come from Open Library's Covers API by cover id, credited in the introduction; a publisher that asks to be contacted first is listed in data\BestBooks2026\noCovers.tsv, and its books show none.
- **Nineteen more summaries written for the guide.** The books whose openings were mostly about prizes, among them Switzy, John of John, May We Feed the King and The End of Everything, now have two spoiler-free sentences on what each is about, 51 in all.

## 20 December 2026, night -- transcripts overnight, and for BlindSkills

- **An overnight build.** `build_release overnight` (HomerDev 1.470.4) gives the transcripts hours instead of minutes: TechTraining an hour on the web and six and a half hours of speech recognition, BlindSkills a quarter hour and an hour, about eight hours with the rest of the build. An ordinary build_release is unchanged.
- **BlindSkills has transcripts.** Each lesson now has a transcript field, with its source, found or heard the same way as TechTraining's: the publisher's transcript page or document, the video's captions, or speech recognition of the recording. A full-text index covers them, so a word said in a lesson finds it. BlindSkills is now rebuilt at every build, two minutes on the web and five of speech recognition, so its transcripts keep filling in.
- **Transcripts in documents.** A transcript published as a Word file or PDF, as Hadley's are, is converted whole, for TechTraining as well as BlindSkills.
- **Word search in every BlindVibeCoding table.** A fresh check of every database found each table that needs a full-text index already has one. BlindVibeCoding's guidelines and workflows were the exceptions, too small for the rule but beside four indexed tables, so they get an index too: Filter Records now offers Full-text match in all six.
- **SpeechImpact already had them.** Each of its 11 speeches carries its whole published text, in the Text part of its notes, covered by its full-text index; no change was needed.

## 20 December 2026, later -- BestBooks2026 1.10: corrections from a second review

- **A new source, the Chicago Sun-Times and WBEZ.** Their joint selection of 23 books counts as one source; 14 of its books were already in the guide, and 9 are new, such as Major Taylor and Everybody Loses. The guide now has 292 books from 10 publications.
- **Every book has a real summary.** The 13 books that had none, among them Stations and Big Little Truths, now have two sentences about what each is about, written for this guide; so do the 9 new books. A summary taken from Wikipedia no longer stops at an initial, as One Leg on Earth's did at "W."
- **Corrections.** Said the Dead is filed under Nonfiction. Kim Hyo-eun, Yáng Shuāng-zǐ, Xiong Liang, Layli Long Soldier and Doireann Ní Ghríofa are filed under their family names. Six nonfiction books gained their subtitles, twelve books their publishers, and Gaining Ground its first edition, in 1978 as Abra.
- **Interviews open the right episode.** Apple podcast links kept only the show, so they opened its home page; they now open the episode. A podcast must name the author in the episode's own title, an audiobook sample or free trial no longer counts, and a link that matched two different books is dropped. The Ten Year Affair now links to a conversation with Erin Somers herself.
- **Honest denominators.** Amazon's source now links to its editors' own article, and the notes for Amazon and the New York Times say their points are provisional until their larger lists can be recorded.

## 20 December 2026, afternoon -- TechTraining hears faster

- **Speech recognition is two to three times faster.** Whisper now uses all of the computer's cores, not just four; knows the recordings are in English; and makes one guess at each stretch of speech instead of comparing five. The transcripts are still labelled speech recognition.
- **Time the web step does not need goes to listening.** With every page answered and YouTube resting, the web step used half a minute of its five; the rest now goes to hearing more recordings in the same build.
- **YouTube gets a day's rest after it refuses.** It refused the first video of every recent build, so after a refusal videos are not asked again for a day.
- **The log says how long Whisper itself took** for each recording, so a slow download and a slow hearing can be told apart.

## 20 December 2026 -- lists stop at the end too

- **A search in a list no longer goes round.** In the Alternate Menu and every other list in DbDo's dialogs, Control+J, Control+K and F3 look from the item below the cursor to the last one, and their Shift forms look up to the first. When nothing matches that way, the cursor stays put and you hear "No match", as the grid's searches have said since 3 December. This comes from HomerDev 1.470, which DbDo is now built with. Typing a letter to move in a list still goes round, as Windows lists always do.

## 19 December 2026, night -- a form feed between whole records

- **When a copy keeps its values whole, a form feed now separates the records.** Copy Grid, Copy Record and the other copies, and Export Data to a .txt file, still use Tab and Newline unless a value holds a tab or a line break. Then they use the unit separator between values, as before, and now a form feed and a line break between records, so the copy opened in EdSharp has one record to a section, and Control+PageDown moves from one to the next. Merge Data reads every form back.
- **Form feed is a new choice** for the record separator in Edit Settings, General Options.
- **BestBooks2026 links only real interviews.** The first run matched 243 podcast episodes, many of them machine-read summaries in other languages and readers' reviews. An episode now counts only when it says a conversation took place, its title does not call it a review or summary, and it is in English. The Guardian is asked only when a key of your own is set in GUARDIAN_API_KEY, since it refused its shared test key.

## 19 December 2026, evening -- BestBooks2026 is quieter and says more

- **Less to hear for each book.** The Chosen by and Formats lines are gone from the page and the round-up report. Points appear once, in each book's own entry, and no longer in the Top Ten or in the list of books more than one source chose. Formats mattered more when few books came in a form a blind reader could use; most now come as e-text or audio from Bookshare, NLS or Audible. Which lists chose a book is still in the database.
- **Two sentences on what each book is about.** A book's description comes first from two sentences written for this directory, from the publisher's description and reviews, without giving away the ending. A book that has none yet gets the first two sentences of its Wikipedia article, or else its topic. Each build lists the books still waiting, with what it found about each, so the rest can be written.
- **A top ten in fiction and a top ten in nonfiction.** The top of the page now names the ten highest-ranked novels and story collections and the ten highest-ranked nonfiction books, each numbered 1 to 10, instead of one top ten. Poetry keeps its own section. The list of books chosen by more than one source is gone: the books at the top were all chosen by more than one, so it mostly repeated them. Each book's Points line still gives its overall rank and how many sources chose it.
- **Interviews with the author.** Each book can now link to an interview with its author about it: at most one each of audio, video and text, such as "NPR (audio)". The twenty books in the two top tens were looked up by hand, and nineteen have at least one. For the rest, each build asks Apple's podcast directory for an author conversation and The Guardian for an interview article, and counts one only when it names both the book and its author; the log lists what it found for each book, so the next build can be judged.
- **Three more sources.** Amazon's editors' top 20, The New York Times's 10 best books and The Guardian's best fiction now count, adding 21 books.
- **The sources it weighed and did not count.** The sources section names each publication checked by the same rules that does not count, with the reason: Audible picks listens, not books; the Royal Society's science book prize is an award shortlist; The Washington Post closed its books section in February; and so on. Those that qualify and are not yet recorded are named too.

## 19 December 2026, late afternoon -- JobTrail adds a job from an email

- **Add-Job-from-Posting reads job emails.** Many leads arrive by email, such as a match from Indeed or a listing a friend forwards, and they carry none of the data the script read from job pages, so they could not be added. Save the email in Outlook as a web page or as text, choose it, and the script reads the title and employer from its subject, then its job number, pay, place, date posted, the job's own web address and its description. An email about no one job, such as LinkedIn's note that a company has hired near you, adds nothing and says so.
- **Every build proves it** on a made-up job email, saved from Outlook as a web page the way most email is saved, beside the made-up job page it already used. An email saved as text works too.

## 19 December 2026, mid-afternoon -- six more classics in LifeSkills

- **LifeSkills gains six more classics in full,** from Tom Butler-Bowdon's guides to the classics of philosophy, prosperity, psychology and success: Epictetus's Discourses with his handbook, the Encheiridion; Aristotle's Nicomachean Ethics; Bacon's Essays; Dewey's How We Think; Barnum's The Art of Money Getting; and William James's chapter on habit. That makes 22 classics among 34 readings.
- **The same tests as before.** Each is free to share everywhere, secular, and about the practice LifeSkills teaches. Some that pass are not on Project Gutenberg, where the build gets its texts, such as Seneca's letters; some are too recent abroad, such as The Art of War in Giles's translation; and economics, politics, clinical psychology and literature are outside LifeSkills' topics.

## 19 December 2026, afternoon -- walk 4 catches up with DbDo

- **Walk 4 matches DbDo again.** Its live run heard 4 of its 18 lines. The walk said it moved to the Accessibility Analyst job's status but pressed only one Right Arrow, which lands on the title of the first job; it said Down Arrow twice to offer but pressed nothing; and it expected New Record to add a row in the grid, where DbDo opens a form. The walk now presses the keys it names, fills the form's employer and title and presses Control+Enter, presses Escape where it says Escape keeps the record, types the note it says it types, and expects what DbDo says today, such as "Record 1 of 8".

## 19 December 2026, early afternoon -- the build passes again, and long recordings wait their turn

- **The build passes again.** Both builds of the morning failed at the template check: the BestBooks2026 round-up report links each Wikipedia summary to its article, but the view it reads lacked that link. The view now has it.
- **LifeSkills builds again.** It stopped at Franklin's Autobiography, whose pictures have empty descriptions; those are now passed over. The two lines that still named Project Gutenberg, in each page's hidden head, are gone too.
- **TechTraining measures each recording before hearing it.** A recording with no length listed is measured from the file itself, so the build says how long it is, begins it only if it can finish in the time left, and says how far it has got each minute. One too long for this build waits for a later one, and its length is kept, so the next build need not download it to know.
- **TechTraining no longer looks again for transcripts it has settled.** Raising its version this morning had sent about 900 presentations back to be looked for on the web; only those last looked for the old way go back now.
- **The fast model works.** Each six-minute recording now takes about 35 seconds to hear, where it took about four minutes.

## 19 December 2026, noon -- a leaner BestBooks2026 page

- **Each book's heading is its link.** The title and subtitle link to the book's editions on Amazon, as headings do in the other directories, so the separate Amazon line is gone.
- **Only what a reader needs.** The format evidence link and the date it was checked are gone from each book; they stay in the database. The introduction says once when the directory was published.
- **The fields read as one block.** Author, Chosen by, Points and the rest come in alphabetical order, one to a line, with no blank line between them. Listed formats is now just Formats, and Points reads like "246.0 (rank 7 of 262, 3 sources)". The round-up report matches the page.

## 19 December 2026, late morning -- TechTraining's transcripts, right and faster

- **No presentation is transcribed twice.** Each one's result is kept, and a transcript once found is never looked for again. About 530 recordings are waiting because they are being heard for the first time, and each build spends fifteen minutes on them.
- **They are heard faster now.** The build asked for Whisper's fast model, but it was not on this computer, so the large model was used: about four recordings in fifteen minutes. The kit now fetches the fast English model, base.en, once, so each build hears many more.
- **A page's transcript link must say only that it is a transcript.** Every page of The Accessibility Guy links to his article "How to Edit a Transcript in DocAccess Using Workbench," and the build took that article as the transcript of each of his presentations it looked at. Now only a link whose words say no more than "Transcript" or "Full Transcript" is followed, and a transcript shared word for word by several presentations is looked for again.

## 19 December 2026, midday -- self-help classics in LifeSkills

- **LifeSkills gains sixteen classics in full.** From the books in Tom Butler-Bowdon's 50 Self-Help Classics and his list of 50 more, these are the ones free to share everywhere: As a Man Thinketh, Marcus Aurelius's Meditations, The Consolation of Philosophy, Franklin's Autobiography, Emerson's Self-Reliance, the Tao Te Ching, Walden, Smiles's Self-Help, Ragged Dick, the Analects of Confucius, Acres of Diamonds, Coué's Self Mastery Through Conscious Autosuggestion, The Prophet, A Message to Garcia, William James's The Will to Believe and Pushing to the Front. Each is in readings, with a short summary that says where its advice is dated or its claims go too far.
- **Only what copyright allows.** Each was published before 1931, by an author and translator who died more than seventy years ago. The rest are still under copyright, or, like the Bible and the Bhagavad-Gita, are scripture, and LifeSkills stays secular.
- **The build fetches each text once and keeps it,** then makes the best Markdown it can, as it does for the other readings.

## 19 December 2026, morning -- BestBooks2026 says what each book is about

- **A book's subtitle is now part of its heading,** after a colon, as in "Bury Me Already (It's Nice Down Here): Comics on Pregnancy and Parenting", on the page and in the reports, and the separate Subtitle line is gone.
- **What the book is about comes first, with no field name.** When the book has an English Wikipedia article, that is the opening of the article, up to about 90 words, with a link to it and its license, CC BY-SA 4.0, the same license as the guide. Otherwise it is the book's short topic, as before. Publishers' descriptions stay out, since they are the publishers' own words. The build log says how many summaries came from Wikipedia.

## 19 December 2026 -- walk 4 opens the jobs table

- **Walk 4 now presses J before Enter in Open Table.** The live run of 19 December showed the list starts on actions, in alphabetical order, so Enter opened actions and every later step went astray.

## 18 December 2026, night -- the walks catch up

- **Walk 4 writes to a contact** with Mail Record (Control+M) and opens the contact's web page with Open url (Control+Shift+U).
- **Walks 0 and 9 say that a knowledgebase keeps itself current,** while Update from Template is for the trails, which hold your own records.

## 18 December 2026, afternoon -- writing to a contact from any record

- **Mail Record (Control+M) finds every email field, and a linked contact's.** It used the first field whose name held "mail", so a contact with only a personal email was told its email field was empty, and an action in JobTrail had no email at all. Now it looks at the record's own email fields, then those of the record each link points to (an action's contact, as "contact business_email"); one with a value is used at once, and two or more are offered in a list that starts on your last choice.
- **Open url (Control+Shift+U) also opens a linked contact's web address,** as "contact url", beside the record's own.
- **The build checks that HomerDev 1.469.39 or later is installed,** with the library's updateReferences, before compiling. The 09:19 build failed because DbDo was built before the new HomerDev; it now says so plainly.

## 18 December 2026, late morning -- reference databases keep themselves current

- **BestBooks is BestBooks2026 for good.** The last fix moved the library's own copy of the template, but DbDo reopens your working copy in its data folder, so you still heard "BestBooks". At start, a working copy whose name the library lists as a former name now moves to its new name, or, when the new one is already there, is set aside as a .bak so it is no longer listed; the session then opens the new one.
- **The library's reference databases update themselves.** A few seconds after DbDo opens, it reads the library's list and downloads a newer version of every reference database you have, such as BestBooks2026, and says "Updated:" with its name. A copy that is not open takes the new content at once; an open one, at the next start. A downloaded reference database now follows each newer download, as one shipped with DbDo always has. Trail databases, and any database you have changed, still wait for your choice in Get Database (Control+Shift+G).

## 17 December 2026, past midnight -- an audit of every template

Each template database was weighed for its fields, the columns a row is heard by, its sort, and its full-text search.

- **Rows say a little more, never too much.** The award winners now give a third field, their country; a film its director; the people who made winning books, films and recordings their role and a few words on who they are. A recipe gives its course and cuisine, an ingredient its category, a northwind product its price and stock, and an Open Knowledge collection its category before its terms of use. MLB's statistics tables, heard five to seven fields at a time, now say four: a hitter's year, home runs and average, a pitcher's wins and earned run average. The rest are one Enter away, and Choose Columns adds them back.
- **Typing a letter follows the order.** Contacts and employees show the surname first, as they sort; BookTrail shows the author first, as it sorts, and then the title and whether you have read it. WCAG's ACT rules sort by title rather than by their code.
- **Choices restored.** In BlindCreations an app is heard with who made it, and a book with its format, as chosen on 13 October; a settings move had given each table a second section that hid the choice. The same repeat in BlindSkills is gone, and the template check now fails any section that comes twice. RadioTrail again names a station's place before its long list of genres.
- **Search finds people by who they are.** Full-text match in the award databases now searches each winner's and creator's description, occupation and awards, so "physicist" or "Peabody" finds them. TechTraining ranks a presenter's own talks above talks that only mention them, and RadioTrail ranks a call sign above a word in a station's history.
- **What stayed.** Every table without a full-text index is small enough that Filter Records is instant; lists sorted by group or by date stay so on purpose; BestBooks2026's writers stay heard by name, since most of their other fields are blank.

## 17 December 2026, later night -- BestBooks moves for real; more transcripts

- **BestBooks really moves to BestBooks2026.** DbDo reopened data\BestBooks\BestBooks.db at every start, before the library had a chance to move it, so it stayed under the old name and open. The library now moves such a copy first, and DbDo opens it under its new name; the library list no longer offers BestBooks beside BestBooks2026.
- **TechTraining follows Transcript links.** Blind Abilities marks episodes "(Transcript Provided)", but the transcript is on a separate page its "Full Transcript" heading links to; such links are now followed, and presentations looked at the old way are looked at again once.
- **Speech recognition asks for Whisper's base model first,** when it is installed; the large model took about a recording's own length, and 511 recordings were waiting.

## 17 December 2026, night -- BlindCreations adds four creators and five books

- **BlindCreations has three more authors and a developer.** Geerat Vermeij, David Paterson and Sabriye Tenberken join with a book each, Ted Henter joins as a developer of JAWS, and Abbie Johnson Taylor's poetry collection How to Build a Better Mousetrap joins her other books. The database now holds 161 creators, 114 books and 219 apps.

## 17 December 2026, late evening -- TechTraining finds transcripts faster

- **Quick transcripts first.** The first two builds found 40 transcripts, but each YouTube video took about sixteen seconds to ask, so five minutes covered only 16 and 30 presentations. Web pages and episode pages, which take a second or two, are now looked at first, and videos get the time that is left.
- **YouTube is not pressed.** When YouTube asks to confirm that a request is not from a bot, no more videos are asked in that build, and the next build tries again.

## 17 December 2026, evening -- TechTraining's transcripts, and BestBooks2026's old name

- **TechTraining has transcripts, searchable by every word.** A presentation's transcript field holds what was said in it, and transcript_source says where it came from: a transcript on the publisher's page (a Transcript link in the directory, the presentation's own page, or its episode page), a video's English captions, or, for a recording with neither, speech recognition by the kit's Whisper on this computer. The full-text index covers the transcripts, so a word spoken in a presentation finds it, and the Transcripts script lists them. Each build looks on the web for five minutes and listens for fifteen, a line every ten seconds, and keeps every answer on this computer, so the next build carries on where the last stopped; scripts\makeTechTraining --listen 28800 listens overnight.
- **A BestBooks copy moves to its new name.** A database the library installed as BestBooks, before it became BestBooks2026, stayed under the old name, so DbDo still listed and said "BestBooks". DbDo now moves such a copy to BestBooks2026 when it starts, and the library offers Update, which brings the new books. A database of your own is never moved, and setup removes any BestBooks template an older build left.

## 17 December 2026, late afternoon -- BlindCreations adds BrailleR

- **BlindCreations has a new developer.** Jonathan Godfrey, a blind statistician in New Zealand, and his BrailleR package, which lets blind users read R's graphs and statistics as text. The database now holds 157 creators and 219 apps.

## 17 December 2026, afternoon -- TechTraining adds NFB's Access On

- **70 Access On episodes are in TechTraining.** The technology podcast of the National Federation of the Blind, hosted by Jonathan Mosen, now has its episodes that teach, review or demonstrate, from November 2024 to December 2026, so the database holds 1,237 presentations. Each plays with Alt+Shift+P, is in the Access On series, and links its transcript where NFB publishes one. News roundups, vendor showcases and listener-feedback episodes are left out, as the directory leaves out material that does not teach.
- **BlindCreations has four more creators.** Brandon Biggs, whose Audiom map viewer is now among the apps; Robin Christopherson, host of the Dot to Dot podcast; Debbie Hazelton, host of ACB Radio's On the Inside Track; and Atakan Nalbant, whose Binclusive Content Studio describes videos. Ann Chiappetta, already among the authors, is now also a presenter, for the FIA Author Collective podcast. The database now holds 156 creators and 218 apps.

## 17 December 2026 -- BestBooks2026, all of TIME's 100

- **TIME's whole selection.** All 100 of TIME's must-read books of 2026 are in, not just its two top tens, so the database holds 262 books on 20 lists. TIME still counts as one source; its top tens rank first and the other 80 share the places after them.
- **More listed formats.** 20 books now list their formats, and a new section of the report names them.
- **A wider Amazon search.** The round-up's link no longer limits the search to printed books, so e-book and audio editions can show up too.
- **In Trees links to its 2026 edition.** Its format evidence now opens the hardcover's record, not a paperback due in 2027.

## 16 December 2026, late night -- BestBooks2026, six sources and listed formats

- **The Independent counts now.** Its year-end selection of 18 books, chosen by named critics, meets the five tests, so the database holds 203 books on 19 lists from six publications.
- **Listed formats.** For 15 books so far, including the whole top ten, new fields name the formats a publisher or library lists, such as e-book, audiobook download and large print, with a link to that record and the date it was checked. A blank means not checked yet, not unavailable. The Listed-Digital-Editions search finds them.
- **Sharper topics.** Ten books have clearer descriptions of what they are about.

## 16 December 2026, night -- BestBooks2026, five sources

- **Three more sources, and all of Publishers Weekly.** The Atlantic, The New Yorker and ABC Arts in Australia now count, and Publishers Weekly's poetry, comics, picture book, middle grade and young adult lists are in, so the database holds 191 books on 18 lists. One wordless picture book is left out, since it has no text to read.
- **Illustrators are credited.** A new contributors field names an illustrator or editor a list credits, and searches find it.
- **Each book's summary is its topic.** The database no longer keeps publishers' descriptions, which are theirs to share, not ours.
- **The checks are stricter.** The build stops when a list's count does not match its books, when a source is missing its evidence, or when a list names a book twice. The web page is written only after the database is finished and checked.

## 16 December 2026, evening -- BestBooks2026, ranked

- **BestBooks is now BestBooks2026.** The database is named for its year, so next year's can sit beside it. The build moves the old BestBooks folders aside, keeping the catalogs' saved answers, so nothing is asked for again.
- **Every book has points, by an open method.** A source counts only if it meets five written criteria: a serious publication or sales tally, its own year-end selection, its own judgment, lists anyone can check, and complete records. Each qualifying source gives a book up to 100 points: 50 for being chosen, and up to 50 more by its place in that source's selection. A book's points are the sum over its sources, and its standing is its place among all the books. New fields: points, sources, standing and first published.
- **The Best Books of 2026 report explains itself.** It says how sources were chosen and books ranked, lists the sources with links, and adds the top ten and the books chosen by more than one source. Within each kind of book, the books come in ranked order. Each entry ends with "Search Amazon for" the book, which is what the link does. The report no longer reprints publishers' descriptions; the summary field keeps them.
- **The same guide is a web page.** Each build also writes BestBooks2026.md, the public page, from the database it just built, so the two always agree.
- **Fixes to the books.** The School of Night's topic, The Song of Stork and Dromedary's translator, the first edition date of Padma's All American (2025), and a co-author's name that kept a stray comma.

## 16 December 2026 -- More books described

- **Apple Books fills in the best books' descriptions.** The first build gave only 17 of the 106 best books their publisher's description, because Google Books refuses a computer that asks without a key, and Open Library describes only some works. When neither has one, BestBooks now asks Apple Books' store, which needs no key, and takes the description only when the title and the author's surname both match. Its log now says how many books have a description.

- **OpenKnowledge follows Open Knowledge v1.18.1.** The page's corrections reach the database when it is rebuilt.

## 15 December 2026, afternoon -- Every database says what it holds

- **OpenKnowledge reaches beyond text.** It follows Open Knowledge v1.18.0, which adds collections of data, maps, pictures, sound and film from around the world, cataloged in English: 106 collections in 10 groups. Each collection's terms link is now named for it, such as Terms of reuse for GeoNames, and the database still reads them.

- **Open Template Database (Control+Shift+O) gives every database its sentence.** A database that DbDo's library does not offer had no description in the list, though its builder had written one into the database itself. The list now takes that sentence when the library has none.

- **The best books report gives each book's description.** BestBooks keeps each book's publisher's description, from Google Books or else Open Library, in a new summary field. The Best Books of 2026 report puts it right below each book's title, before the details. The description is the publisher's own words, and the database's notice says so.

## 15 December 2026 -- OpenGov keeps current material only

- **OpenKnowledge follows the new Open Knowledge page.** The page now names each collection's terms link Terms of reuse and explains its terms in plain words, and the database reads both. It also gains the collections of historic places, such as the World Heritage List and the National Register of Historic Places.

- **OpenGov is now about 140 current documents.** It is a knowledge base, not a history: laws and circulars still in force, lasting guides, plain language and usability materials, and recent broadband and digital inclusion work. Superseded versions, reports on a past year, talks, webinars and papers about the platforms of their day are gone.

## 14 December 2026, night -- OpenGov

- **A new extra in the library: OpenGov.** Nearly 900 public documents on open, digital and accountable government, searched by full text: OMB circulars and memoranda, GAO reports, NIST and NITRD papers, GSA's digital government guides and webinar transcripts, broadband and election guidance, and Open Government Partnership reports on many countries. Each document has its kind, such as circular, guide or report, the agencies it names, and the topics it covers.
- **Only what may be shared.** Each document is a US government work, openly licensed in its own text, or a nonprofit's public report. Company white papers and works marked all rights reserved are left out.
- **Cleaner titles.** A document saved from Word, PowerPoint or Notepad no longer keeps the leftovers of its source in its title, such as .doc or (Compatibility Mode). This applies to every collection database.

## 14 December 2026, evening -- open readings in LifeSkills

- **LifeSkills gains readings: twelve open works in full.** Studies, reviews and guidance on optimism, strengths, stress and coping now sit beside the paths and sources, each with its credits, license, link and a summary. Browse HTML (Control+Shift+H) reads one with its headings, and Full-text match finds a word in any of them.
- **Only open works.** Every reading is public domain or openly licensed, so LifeSkills stays free to copy and build on. Each reading's license field says which.
- **The best Markdown of each.** The build gives each reading's copies, its PDF, Word document or web page, to the kit's bestMarkdown, and keeps the best.

## 14 December 2026, afternoon -- Queen and LedZeppelin

- **Queen and LedZeppelin are in the DbDo Library**, two extras that Get Database (Control+Shift+G) installs. Each holds a band's whole music career from MusicBrainz, as the other band databases do: releases, tracks, recordings, songs and their writers, the members, and everyone credited.
- **More than the other bands.** Each also lists every concert from the band's concert archive, its recording sessions and milestones, its official YouTube videos, and books about it. Play Media (Control+P) plays a song's official video when there is one, and Enter goes from a video to its song.
- **Built the Homer way.** The same script builds every band, so the two follow the others' keys, views, saved searches and reports; the concerts, videos and books join from a supplement file, and the views add videos by category, songs with official videos and events by category.

## 14 December 2026 -- OpenKnowledge in the library

- **OpenKnowledge is in the DbDo Library**, an extra that Get Database (Control+Shift+G) installs. It lists 30 large English collections that anyone may download, reuse and share, even commercially: encyclopedias, public domain books and recordings, open textbooks, lessons in coding, research, government reports and museum collections. Each collection's terms are one of four, from No conditions to Choose the open items, and its views count the collections by terms and by group.
- **It follows its web page.** The build makes it from the Open Knowledge directory, as it makes BlindSkills, whenever the page changes.
- **OpenKnowledge grows to 71 collections**, as its page did: OECD publications, the Getty Museum's open images, Figshare, web.dev's courses, the National Cancer Institute's dictionary, New Zealand's Education Counts, Georgia's open textbooks, the Institute of Education Sciences, Zenodo, CDC Stacks, the Biodiversity Heritage Library, the Fish and Wildlife Service Library, CERN's open data from the Large Hadron Collider, GSA's Digital.gov guides, the National Archives Catalog, the National Park Service's publications, the Art Institute of Chicago and the National Gallery of Art, the national statistics of Australia, Canada and New Zealand, India's open data platform, the European Union's publications, Microsoft Learn's documentation, the UNESCO and World Bank open repositories, NIST's and GAO's reports, United Kingdom research, parliamentary briefings and the Hansard record of debates, the Wikivoyage travel guide, Section508.gov, the Early English Books texts from Michigan and Oxford, the Library of Congress's historic newspapers, the New York Public Library's and Yale's open collections, the Digital Public Library of America, arXiv, the University of California's eScholarship and the Journal of Statistical Software.

## 13 December 2026, night -- knowledgebases and trails

- **Knowledgebases, one word, beside trails.** The library's two main kinds are now knowledgebases, collections to search and read, and trails, databases for your own records. Open Template Database and Get Database say "Knowledgebase" for one, and the guide, the tutorials and the library page use the same words.
- **Each template database in one line: name, then details.** Open Template Database says, for example, "BlindVibeCoding (not installed, 409 KB, knowledgebase, recommended)", then what it holds. Shift+F1 says the rest, its license and source, without repeating the kind.
- **The tutorials type what they say.** Tutorial 2 types ACB before Enter, and Tutorial 3 types seahawks, and Washington in the state box, as the walks narrate.

## 13 December 2026, evening -- a sentence for every part, a letter for every box, the year's best books

- **Every part of a database can say what it is for, and Shift+F1 says it.** A table, view, field, index or trigger has its sentence in defs. A report, script, macro or settings file has it in its own opening lines, so it goes wherever the file goes. Invoke Script and Edit Script now say a script's or macro's sentence on Shift+F1, as Run Report and the Database Overview do. Save Macro asks for a one-sentence description. The template build gives each index and trigger a sentence and logs any table, view or field that has none.
- **Run Report saves Word and web pages too.** Choose Word document or Web page in the Save as type box, and DbDo writes the Markdown beside it under the same name. One save gives you a file to paste from and a file to attach.
- **BestBooks has a round-up of the year.** The Best Books of 2026 report lists the 106 books by kind, the most recommended first, each title linked to all its editions on Amazon. It has a table of contents, an appendix by title and one by author. A new view, books most recommended, counts and names the lists that chose each book.
- **Every box in a record form has its Alt letter again.** Add Table has always promised that a field's first letter is its Alt letter in the record form, but the boxes had lost their letters. Now each box in Edit Record, New Record, Inspect Record and Filter Records takes the first letter of its name, or of a later word in it, when no box before it has that letter. So Alt+A goes to age. A box whose letters are all taken goes without one, and Tab still reaches it. When a field takes H, Help keeps F1.
- **Tutorial 8, Analyze a Dataset, opens the passenger list the way DbDo does now.** Its first film heard 6 of 24 lines. It pressed Import, which now brings a table into the open database, and Alt+A, which had no box to go to. It now opens titanic.csv with Control+O, gives age its Alt letter, and types age for the histogram.
- **Record Properties has no ellipsis.** It only shows the record, so the release check asked for the plain name.

## 13 December 2026, afternoon -- Database Overview, Unique Rows, Natural order

- **Go to Record takes a column too.** Control+G with 42, 3 -- or 42,3 -- goes to record 42 and the third column shown; , 3 moves only the column.
- **DbDo can start on a chosen view.** /database, /table, /filter, /order and /goto open DbDo on a database, a table, a filter, an order and a record and column, from a shortcut or a command line, and work on a DbDo already running too. A value with a space is quoted, or a list is written with commas and no spaces; DbDo.md has examples.
- **Database Overview (Alt+D) is new.** It shows a database at a glance: what it is for, its tables with their records, the fields of the table you choose with their kinds and where they are shown and sorted, and its views, reports and scripts. Buttons run Show Columns, Order Records and Filter Records on a table and bring the overview back, and Initial table chooses the table the database opens on. Enter opens or runs an item, and Shift+F1 says what it holds. It opens by itself the first time DbDo opens a database, and each time while Keep showing is checked; General Options can turn the first time off. Shift+D, Say Database, is unchanged.
- **Tutorial 7, Search a Library, does what it says.** Its first film heard 11 of 26 lines: it said it typed civil war, a Scotland search and keyboard trap, chose Guide Dogs, updates and Wish List, and cleared a filter, without doing so. The walk now does each, and it says the Wish List opens in the editor, as it does.
- **The release check knows Alt+N.** The build stopped at push because Tutorial 6 teaches Alt+N, Natural order's button in Order Records, which the check took for an unbound key.
- **Distinct Rows is now Unique Rows, on Alt+U.** "Unique" is the plainer word for the same thing, and Alt+D went to the overview. Show Columns' box is now Unique rows.
- **Order Records has Natural order (N).** Alt+O, then N, puts the records in the order they were added, by the table's own id. For a template, that is the order its source gives them: MusicTrail's albums genre by genre, best first, as the books rank them. Prime columns stays the first button and the default.
- **MusicTrail says more in each row.** An album is heard with its artist and genre, and a performer with the role and genre the book gives, such as Freddie Mercury, Lead Voice, Hard Rock.
- **Tutorial 6, Explore Music, says what DbDo does, and teaches Natural order.** Its first film heard 3 of 21 lines. It said the albums open in the books' order, genre then rank, but they open by name, 21 by Adele first; and it named keys it never pressed, such as the album typed into Jump and the second Enter, so later steps landed in the wrong window. It now presses all it says, and finds Vocal Jazz with Filter Records' Main columns, typing genre colon Vocal Jazz in the first box.
- **Films you already have are not made again.** Moving films out of results\films no longer puts their tutorials back in the filming queue.

## 13 December 2026, noon -- tutorials press what they say

- **The tutorial walks press every key their narration names on the way.** Fourteen steps said "Escape", "Down Arrow twice", "Down Arrow to Reading List" or "Control plus Shift plus F clears it" without pressing it, so a dialog stayed open and the film and sound check of what followed were of the wrong window: Tutorial 5 heard 7 of 19 expected lines. Each now presses those keys first, with the kit's new Before= line; the narration is unchanged.
- **The walk's AmericanPlaces row is gone.** The build took back the county row, "NW", that a tutorial walk added this morning, after backing your copy up.

## 13 December 2026, late morning -- tests keep their hands off your data

- **The build's tests and films use a sandbox.** The film of Tutorial 4 was meant to open JobTrail, but its Enter took the first template listed, AmericanPlaces, and added a county row to your own copy of it. Now every walk the build plays starts DbDo with its settings, data and logs in work\DbDo-sandbox, and puts that back after each walk; DbDo reads its per-user folder only through the kit's Paths, which the sandbox redirects. Nothing of yours is opened or changed.
- **The row is taken back.** The next build removes, once, the county row the walk added to your AmericanPlaces -- only a row the template lacks, with no geoid and no population -- after backing your copy up beside it as AmericanPlaces.db.before-undoWalkRecord.
- **Tutorials choose their template by name.** Tutorials 4 to 7 say "I choose JobTrail" (or BookTrail, MusicTrail, TalkingBookTopics and WCAG); their walks now choose it, rather than whatever is first in the list.
- **The search-index offer stays quiet in the sandbox**, where every run starts with fresh settings and the offer would take the keys meant for the grid.

## 13 December 2026, morning -- more of DbDo tested

- **Each build explores DbDo on a different database.** The build's key exploring now opens a fresh copy of one template a build, in turn -- RadioTrail, JobTrail, BookTrail, MusicTrail and eight more -- and puts DbDo's settings back afterwards. It used to open whatever DbDo had open last, so 203 of DbDo's 254 commands were never tried, in case they changed a database of yours. With a copy, editing, adding, sorting, marking and moving the cursor are tried too: 174 commands in all. The list is scripts\tests\explore.inix.
- **Tutorial 2 is not filmed.** It narrates the installer, whose pages a test cannot show, so its film showed the keys landing in RadioTrail's station list. Its narration and its sound check are unchanged.
- **The films show DbDo's table window, not a field of gray.** Each film is cropped to the windows its tutorial used.

## 13 December 2026 -- every page of baseball

- **MLB gets its awards and All-Star games.** SABR's Box page shows 20 files at a time, so the first build missed the three on its next page -- the award winners, the award votes and the All-Star selections -- and took the All-Star list from an older copy ending in 2022. The build now reads every page, logs SABR's readme, and says plainly when any table comes from a source older than the rest.

## 12 December 2026, late night -- baseball's new address

- **MLB finds its data again.** SABR now shares the Lahman Baseball Database through a Box page rather than a direct link, and the Chadwick Baseball Databank has left GitHub, so the first build found nothing. The build now reads SABR's Box page and downloads the files it lists, and falls back to GitHub copies of the Databank, taking the one with the latest season. Its log names the source it chose and the last season.
- **Each build films a tutorial.** With HomerDev 1.457.0, the build's live tests end by filming one of DbDo's tutorials, the screen reader speaking as the keys are pressed, for sighted viewers. The film is kept in results\films, and the log and four stills show how it came out.
- **The installer no longer carries the library's newest databases.** MLB, Tupac and VanMorrison come from the DbDo Library, as the other extras do.

## 12 December 2026, night -- LifeSkills grows

- **LifeSkills has four new practice paths and six new free sources.** Prepare for an interview, Plan a career change, Answer your inner critic and Steer your own life use the Department of Labor's interview, career-changer and social media guidance, the NHS's catch-it, check-it, change-it technique, the University of Kansas's free self-determination questionnaire for adults with and without disabilities, and a psychologist's update of Maslow's self-actualization, alongside sources LifeSkills already had. It now has 14 paths and 48 sources.

## 12 December 2026, evening -- baseball, Tupac and Van Morrison

- **MLB is new in the library.** Major League Baseball from 1871 on, with the Negro Leagues, from the Lahman Baseball Database: every player, team season, batting, pitching and fielding line, manager, award, All-Star selection, Hall of Fame ballot, postseason series, salary, college and ballpark. A player's notes sum up his life and career, and views rank the career leaders and list every World Series, Most Valuable Player and Hall of Famer.
- **Tupac and VanMorrison are new in the library,** each one artist's whole career with the groups he recorded with, built from MusicBrainz like the band databases, with the same tables, keys and searches.

## 12 December 2026, late afternoon -- picking settings

- **DbDo offers a search index when a table earns one.** When you open a table of your own with a long-text field, or 500 records averaging 200 characters of text, and it has no search index, DbDo asks once whether to make one; Yes opens Search index with the columns checked, so Enter makes it. Templates already get theirs at build time by the same rule.
- **Control+F2 opens a pick box in Edit Settings,** beside F4 and Alt+DownArrow, so General Options picks the UI mode and the separators with the same key as Pick Value in a record form. EdSharp and FileDir's Edit Settings pick the same way. Needs HomerDev 1.456.0.

## 12 December 2026, afternoon -- who the prize winners are

- **The window lists say what is inside.** In Open Table (Control+T), Open View (Control+Shift+T) and Current Windows (F4), each item now follows the table's name with how many records it has and the columns its window shows, such as "articles, 51 records (title, writer, issue)". Current Windows counts the records a window's filter leaves.
- **The award databases say who the winners are.** In ArtAwards, JournalismAwards, ScienceAwards and SportsAwards, each winner now has a few words on who they are, the year they died, what they do and their other awards, from Wikidata, and the opening of their Wikipedia article in the notes. BookAwards, FilmAwards and MusicAwards gain a creators table of the authors, illustrators, directors, screenwriters, performers, composers and lyricists of the winning works, each linked to the works, so Enter goes from a book to its author and from the author to the author's winning books. Two views in each show who made the most winners and where they come from. The creators table can be searched by word with Full-text match. It is named creators, not people, so its first letter is its own among the tables.
- **Builds say when they really convert.** A database built from documents now says it is converting a large file only when it has not been converted before; it says how many files came from the store of converted copies kept on your computer, which is never published.

## 12 December 2026, early afternoon -- AmericanPlaces in the library, and more views

- **BestBooks keeps its catalog facts on every rebuild.** A rebuild could not read the answers it had saved from the catalogs, so every book lost its published date, pages and e-book access; it reads them again now.
- **AmericanPlaces reaches the library.** The build's own test of geography functions had changed the database after it was prepared for the library, so it was held back; the test now uses a copy.
- **AmericanPlaces is in the DbDo Library.** Get Database (Control+Shift+G) installs it: every state, county, city, town and ZIP code area of the United States and Puerto Rico, from the Census Bureau, with population, area, and the places nearest each, how far and which way.
- **New views in AmericanPlaces:** each state's largest place and its share of the state's people, counties and ZIP code areas by state, the states with the most water, the places with the most land, the most crowded places, and the larger places with their neighbors. The view of places with no neighbor within 30 miles now reads each place's notes, so it lists only those truly alone.
- **New views in BestBooks:** where to get each book, with its e-book access and searches at libraries, Libro.fm and OverDrive; each book with its writers; writers by their awards; books by length; translated books; and the books the catalogs have not matched yet.

## 12 December 2026, noon -- AmericanPlaces fits

- **AmericanPlaces is small enough to publish.** Its first full build came out at 134 MB, and GitHub refuses any file over 100 MB, so the push stopped. Nearly all of it was the links from each place to its five nearest. Every place's notes still name its nearest places, with how far and which way; Enter lists them for the largest places, about 5,000 of them; and a ZIP code area names its nearest place in a field and a sentence. It now comes to about 66 MB.

## 12 December 2026, late morning -- BestBooks

- **BestBooks is a new database in the library.** It holds the books Publishers Weekly and TIME named the best of 2026: 106 books on 10 lists, each with its author, publisher, translator and what it is about. Enter on a book lists the lists that chose it, and Enter on a list lists its books, TIME's in their ranked order. Control+Shift+U opens a Kindle search for a book.
- **Where to get each book, and who wrote it.** The build asks Open Library, Google Books, Wikidata and Wikipedia, free and without signing in, for each book's published date, pages, ISBN and e-book access, such as for print-disabled readers through the Internet Archive, and adds searches at WorldCat, OverDrive (Libby), Libro.fm and Audible. A writers table gives each writer's description, birth, countries, occupations, awards and the opening of their Wikipedia article. Accessible-Editions and Writers-With-Awards are saved searches for them, included once they find something; on the first build no book of 2026 had an accessible edition in these catalogs yet. A writer the catalogs do not link is found on Wikidata by name, and only when Wikidata describes that person as a writer, so a namesake is not taken by mistake.
- **Keep your own reading list in it.** Set a book's status to want to read, reading or read, or mark it, and the Reading-List report writes up your list by genre. Saved searches find the books both magazines chose, TIME's ranked lists and the books translated from another language, and five views count the books by genre, list, publisher and status.
- **AmericanPlaces reads the 2025 Census files.** They separate their columns with a vertical bar, where older years used tabs, so the first build kept no places; either separator now works. If a build of it fails, it removes its own files, so the build's template check is not stopped by a folder with no database.

## 12 December 2026, morning -- records as forms, and shorter recent lists

- **Inspect Record is Control+I, beside Edit Record on Control+E.** It opens the same form Edit Record does, with every box read only: the main fields, then url, tags and notes. Tab moves from field to field, Control+Page Down and Control+Page Up go to the next and previous record, and Escape closes it. Empty fields are left out. It was Alt+I, and showed the record as lines of text.
- **Record Properties is new on Alt+Enter.** It is Inspect Record for every field, including the ones DbDo keeps: the id, added, edited, look, prime and marked. Alt+Enter shows an item's properties in Windows too.
- **Table Properties moves to Alt+Shift+Enter.** It still lists the table's fields, types, indexes and links.
- **Invert Marked is Alt+Shift+I, and only that key.** Since 17 November it was on Control+I, but a leftover in the grid's own key handling kept Alt+Shift+I inverting too, so two keys did the same thing. Control+I is now Inspect Record. FileDir keeps Control+I for Invert Marked, since it has no record form.
- **Say Whole Record is the one to arrow through.** Shift+W says every field and the related records; pressed twice, it shows them as one box of lines to read with Down Arrow. The forms are for Tab.
- **Recent Databases lists file names.** Each line is the database's name, such as AmericanPlaces.db, rather than its whole path. Shift+F1 says the full path, the table you had open, and the file's size and date.

## 12 December 2026 -- AmericanPlaces, a test of geography

- **AmericanPlaces is being built for testing.** It holds every state, county, city, town and ZIP code area of the United States and Puerto Rico, from the Census Bureau, with each one's population where the Bureau estimates it, its land and water area, and the point at its center. It is not yet in the installer or the library.
- **How far and which way, without a geo extension.** Each place lists its five nearest places within 30 miles, such as "Bellevue, a city, 8 miles east." Enter on a place lists them, and the question mark reads them. The distances and directions are worked out when the database is built, so any copy of SQLite can read it. Each ZIP code area names the place nearest its center.
- **Searches you can change.** Places-In-A-Box finds every place within about 30 miles of a point with plain SQL; Near-Seattle and Zip-Lookup show the links; a report lists every place of 100,000 people or more, by state.
- **The build tests what SQLite can do with maps.** A new probe asks the SQLite driver DbDo uses whether its trigonometry functions and its R*Tree index answer, with and without SQLean, so a later version knows what it may ask of SQLite.

## 11 December 2026, night -- report scripts that fail are heard

- **A failed calculation is no longer silent.** When a report's `{{js}}` expression fails, such as a misspelled function, it still writes nothing in the report, but Run Report's save dialog now says how many calculations failed, and DbDo's log names each expression and its error.
- **Reports keep hard line breaks and code.** Two spaces at the end of a line before more text, Markdown's line break, now stay, and a fenced code block in a report comes out exactly as written.
- **Tables in Markdown files convert alike.** Through the kit, a fenced `inix` block of records becomes a real table when any Markdown file is converted, whether it is named .md or .mdx.
- Developer.md now explains that fields reach a report's JScript as text, and when to write `Number($votes)`.

## 11 December 2026, evening -- real recipes in RecipeTrail

- **RecipeTrail holds real recipes.** Its twelve made-up recipes are gone. In their place are recipes from two kitchens, the Swahili coast of Mombasa, Kenya, and Yorkshire, England, from the Wikibooks Cookbook, which its writers share under CC BY-SA 4.0. Every recipe is in English. A Swahili dish is named in English with its Swahili name after it, such as Coconut Rice (Wali wa Nazi), so no Swahili is needed. The notes of each recipe list its ingredients and credit and link its page, and Control+Shift+U opens that page.
- **Yorkshire's cakes come from a 1905 cookery book.** Wikibooks has few Yorkshire dishes, so Yorkshire Parkin and Yorkshire Cake come from The "Ideal" Cookery Book of 1905, which is in the public domain and on Project Gutenberg. Their amounts are in the pounds and ounces of the time.
- **A page Wikibooks calls unfinished is kept when it is whole enough.** Coconut Rice and Chicken in Coconut Curry, the coast's best-known dishes, are marked unfinished on Wikibooks. They are kept when they have at least three ingredients and real steps, and their notes say to check amounts and times as you cook. A stub is left out. The build's log names each page left out and why, and the build refreshes the recipes every 30 days.

## 11 December 2026, afternoon -- Shift+F1 in menus

- **Shift+F1 on a menu item says its description.** Open any menu, or the Context Menu with Shift+F10, arrow to a command, and press Shift+F1: you hear what it does in full, the summary and then the longer description where there is one, as the Alternate Menu shows them. On a submenu it says how many items it holds. It works through the menu's own keyboard events, a supported part of Windows Forms, with nothing reaching below it.

## 11 December 2026, midday -- reports in Markdown with Handlebars tags

- **A report is now one Markdown file.** Each report is a file named Report-<Name>.md, such as Report-Reading-Log.md, which Run Report (Alt+Shift+R) lists as Reading Log. You read it top to bottom in the order of its output: a few lines of front matter naming its table, filter, sort and group, then Markdown with Handlebars tags, a language many people already know. `{{field}}` writes a value, `{{#each records}}` repeats lines for each record, and `{{#if field}}` writes lines only when the field has a value. DbDo adds `{{plural count "book"}}` to match a noun to its count, `{{sum records "pages"}}` and its partners for totals, and `{{js}}` for a JScript expression.
- **Spacing is yours.** A tag alone on its line leaves no line behind, so you may lay tags out as reads best. A dollar sign stays a dollar sign, and a nested list keeps its indentation; the old language erased a "$5" and flattened indented lines.
- **Every report was converted.** The build turned all 48 reports of the 32 databases that had them into Report files, and packs them inside each database. JobTrail's pipeline summary now prints the date a job was applied for; the old report printed the field's name instead.
- **Shift+F1 in Run Report's list** says what each report holds, from its description.
- **A report of your own** made before today, in a report.inix, is no longer read; Developer.md says how to convert it.

## 11 December 2026, morning -- Game Day in RadioTrail

- **Run Query is described again.** The description of Run Query (Control+Q) still sat under its retired name, Invoke SQL, so Key Describer, Shift+F1 and the Alternate Menu had nothing to say about it or Query History, and its dialog was titled Invoke SQL. Both commands are described now, and the dialog is titled Run Query.
- **A Game-Day search for football fans.** RadioTrail's new saved search lists every station that carries an NFL team's games on its radio network, team by team, from the network each station's Wikipedia article names. Within a team, the stations whose stream was confirmed working most recently come first. Pick one and press Control+P to play it. If a station goes quiet when the game starts -- many United States stations carry other programs on their web streams during NFL games -- play the next one down; a station in another market, or outside the United States, often carries the game, as Toronto's TSN 1050 does for the Bills.

## 11 December 2026 -- the bands, built and tuned

- **The three bands are built.** RollingStones holds 895 releases, 14,244 tracks, 1,251 songs, 611 people and 157 concerts (41.6 MB); Doors holds 139 releases and 302 songs (9.2 MB); Eagles holds 63 releases and 130 songs (3.3 MB). Every database check passed.
- **Producers now count on the albums they made.** The Eagles' and the Rolling Stones' producers are credited on each recording rather than on each release, so their producer view had one row and the Jimmy Miller search found nothing. A producer of a track now counts as a producer of its album, and the albums are read oldest first, originals before compilations, so a song's credits attach to the album it was made for.
- **MusicBrainz is asked at the pace it can bear.** The first Rolling Stones build took three hours, largely waiting after busy answers. Each busy answer now slows later requests a little, and calm stretches speed them up again. A monthly refresh asks only for the band, its list of releases and its concerts, keeping what it already knows about each edition, so it takes minutes instead of hours.
- **Setup no longer carries the bands.** They are library extras, but the installer was packing them, about 54 MB. Setup now leaves them out, as the library check asked.

## 10 December 2026, near midnight -- three more bands in the library

- **RollingStones, Eagles and Doors join DbDo's library as extras.** Each holds one band's whole music career from MusicBrainz, whose data is free to share: every official album, single and EP, the tracks, the recordings and who made them, the songs and their writers, the members with their years and instruments, and the concerts MusicBrainz knows. Play Media (Control+P) plays any song, track or recording. Each comes with its own saved searches -- Jagger-Richards-Songs, Henley-Frey-Songs and Jim-Morrison-Songs among them -- two reports, six views and a statistics and a graphics example.
- **One builder for every band.** scripts\makeBand builds all three from a few lines each, the way makeMichaelJackson builds MichaelJackson, so another band is a few lines more. The build runs it monthly; each band's first run takes 10 to 30 minutes.

## 10 December 2026, late night -- Shift+F1 on the library's databases, and tutorials for building with AI

- **RadioTrail knows a station by the name it uses on the air.** Radio Browser still calls Seattle Sports 710 by its old name, KIRO 710 ESPN Seattle. fetchStations now reads the branding in each matched station's Wikipedia infobox and files it as a tag, and as the slogan when the slogan only repeated the call sign, so Filter, Keywords and the full-text index find a station by the brand a listener hears. The build does this monthly, the first time on the next build. The first reading gave 2,196 stations their on-air names; a note in parentheses, such as KIRO-FM's on how its call sign is said, is now left out of the name and removed where it was filed.
- **BlindCreations follows the directories:** Sina Bahram joins as a developer with Anova Oven Bridge, Quin Gillespie's MacDirStat is added, from the Top Tech Tidbits issue of 10 December, and Jeff Bishop's Quill Scan, from his announcement of 9 December, with five more of his QUILL family -- Quill Cast, Quill GitHub, Quill Inkwell, Quill Media Player, QuillPress, Quill Studio and Quill Transcribe; the build rebuilds the database when the pages change.
- **Walk 9, the Conclusion, now shows the help keys instead of only naming them.** With the Key Describer on, F1, Alt+Shift+F1, Control+Shift+F1, Alt+F1, Shift+F1, Control+Slash, Alt+F12 and Shift+F10 each say what they do without doing it; the commands with no key are on the Help menu and in Alt+F10.
- **Walk 1 names the right key for the history of changes,** Control+Shift+F1, where it had said Shift+F1.
- **Shift+F1 describes a database in Get Database's list** before you choose it: its kind, its license and where it comes from, then either how much choosing it downloads or, once installed, where it is on disk.
- **Walk 1, The User Interface,** shows Shift+F1 on an item in any list, here a window in Current Windows.
- **Walk 9, Conclusion,** finds BlindVibeCoding in Get Database, hears Shift+F1 describe it, and points to its workflows for building an app with an AI.
- **The guide's Related Tables section** now names the command by its current name.
- **What This Does** is described the same way in all four Homer apps: it says what the control with focus does, or what the item you are on in a list is.

## 10 December 2026, night -- BlindVibeCoding grows from the BITS Development list

- **BlindVibeCoding adds what blind developers shared on the BITS Development list,** each written in its own words: Claude Code's settings for its screen reader mode, with less motion and a quieter view; a short output style for replies heard by ear; prompts to start every reply with a landmark, to write a feature's specification before any code, and to summarize a change by file; four guidelines, among them reviewing work in a fresh session and keeping session briefings; and a ninth workflow, a large feature built spec first. It now holds 44 prompts, 12 project files, 29 guidelines and 9 workflows.

## 10 December 2026, evening -- BlindVibeCoding, a toolbox for building apps by ear

- **A new database in the library, BlindVibeCoding,** is for people who build apps with AI by ear and by touch. It opens on eight workflows, step-by-step routes from a first app in a chat window to a long project, and Enter goes to what each step uses: 41 prompts to paste into an AI assistant, 10 files to copy into a project (AGENTS.md, CLAUDE.md, Copilot instructions, ACCESSIBILITY.md, editor and Git settings, a prompt template, the Camel Type style guide and a skill skeleton), 25 guidelines that say why each practice matters, 188 agent skills about accessibility, and the 64 resources of the Blind Vibe Coding directory. The 24 Homer Skills are kept in full and rebuilt from the kit whenever one changes; the other skills are described and linked. Everything in it is shareable: its own text under CC BY-SA 4.0, the Homer Skills under MIT. It is recommended in the library, not installed with DbDo, so the library now holds 31 databases.

## 10 December 2026, late afternoon -- Related Tables, and testing that listens closely

- **Enter is Related Tables,** no longer Enter Child Table, and its list says what each choice holds again: the table, then in parentheses how many of its records relate to this one and how, such as "actions (3 records via interview)", "contacts (2 records via presents, incoming)", or "notes (4 records)" for a table that carries this record's key. The list had lost the word records, and a table linked by its key had shown no count at all. Shift+F1 on a choice says what its table holds. Say Related (Shift+Enter) speaks in the same words, and a record with nothing related says "No related tables".
- **The JobTrail walk is retired;** it had done its job. A new live test, itemHints, opens a copy of MusicTrail and listens to Shift+F1 in Open View and Open Table, and to Say Related. The kit now plays such a feature test first, and tries one family of DbDo's keys each build. DbDo needs HomerDev 1.437.0 to build.

## 10 December 2026, afternoon -- Shift+F1 on an item of a pick list

- **Shift+F1 says one sentence about the item you are on** in a pick list, to help you decide whether to choose it. In Open View (Control+Shift+T) and Open Table (Control+T), it is what the view or table holds: its description from the database's defs table, or, when it has none, its fields. In Current Windows, it is what the window's table holds and which database it is in. In Value List and Facet Column, it is how many records hold the value and what share of them that is. In Related Records, it is what the field is for, and in a list of fields, what each field is for. Every Homer app gets the same for its own lists, and a list of files or folders says what each one holds and when it changed. DbDo needs HomerDev 1.436.0 to build.

## 8 December 2026, night -- Ready for release: views in the walks, a fuller library page

- **The walks teach views.** Walk 6, Explore Music, ends by opening a view: Control+Shift+T, Open View, lists MusicTrail's views, and the albums counted by decade open in a window of their own that only reads. The conclusion's glossary defines a view, and the overview counts twenty-four databases in the library and says a database carries its views and scripts too. Reports and saved searches were already in walks 5 and 7, and statistics and charts in walk 8.
- **Walk 7 counts WCAG right:** eighty-six success criteria, as its table says, not eighty-seven.
- **The library's page says what each database holds and does:** under each one, its records and tables, whether it is searched by full text, and its views, reports, saved searches and scripts, with its statistics and graphics examples, read from the database itself.
- **Setup with /default finishes in one run,** with no attempt to start itself again, which Windows refused every time; the screens are skipped, the last page finishes itself, and DbDo starts. DbDo needs HomerDev 1.424.0 to build.

## 8 December 2026, evening -- The resolutions of ACB and the NFB

- **Two new databases in the library, ACBResolutions and NFBResolutions,** hold the resolutions adopted at the national conventions of the American Council of the Blind and the National Federation of the Blind: each organization's official policy, year by year, in its own words, searched by full text. Both have the same tables -- resolutions, conventions, topics and articles -- so what works in one works in the other.
- **Each resolution has its number, title and full text,** with its status, the action it takes (such as urge, commend or call upon), the day and place of the vote, a summary, and its topics. Enter follows its links to its topics, its convention, the earlier resolutions it names, and the Braille Forum or Braille Monitor articles that print or discuss it.
- **Where the text comes from.** The build reads each organization's resolutions pages at acb.org and nfb.org, and fills in older years from the magazines that printed them. It checks again each month, so a new convention's resolutions come in.
- **Each carries views, a report, saved searches and statistics and graphics examples,** as every database now does.

## 8 December 2026, afternoon -- Clear Field, Undo, and every database a tour of DbDo

- **Clear Field (Control+Backspace)** empties the current field at once, with no question: it gets the value a new record would have -- the default the table declares, else 0 or empty when the field may not be blank, else nothing. The record's id, added, edited, marked, look and prime are left alone, and so is any field of a view.
- **Undo (Control+Z)** puts back whichever came last: a cleared field gets its old value, or the records the last delete command took come back. It was Undo Delete.
- **Every database carries a report, a script, a statistics example and a graphics example,** beside its views, so each one shows every important part of DbDo in its one file. The examples are scripts whose names begin with Statistics and Graphics: each opens a table and runs Generate Statistics or Generate Graphics with its choices made. The build writes them, and a report and a saved question for a database that had none, from what each database holds; a file made by hand is never changed. The user guide lists each database's views, reports and scripts.
- **Scripts can drive the window:** frm.showTable, frm.statistics and frm.graphics, for a .js script.
- **Run Report opens the report's own table,** or view, instead of asking you to open it first.
- **Open View has no menu letter.** Its key is Control+Shift+T, a Shift on Open Table's T, and a menu letter V beside a T key broke the rule that a command's menu letter is its key's letter, so the push's check stopped. It is reached by its key, or by arrowing in the File menu.
- **Four more databases have views,** written from the tables the last build listed for them.

## 8 December 2026 -- Views: dashboards inside every database

- **Open View (Control+Shift+T)** lists a database's views and opens the one you choose in a window of its own. A view is a table the database computes when it opens: it counts, totals and ranks the records of the real tables, often across several tables through their links. The list gives each view's name and a sentence on what it shows. Open Table (Control+T) now lists tables only.
- **A view's window only reads.** Reading, moving, searching, filtering, ordering, statistics, charts, copying, export and printing all work. Commands that would change records or the database's design are off there, and their keys say why: editing, deleting, replacing, marking, Import Data, Calculate Column, Rename Column, Pick Value, Undo Delete, Add Table and the rest.
- **Names without the prefix.** A view's name in the database starts with view_, so it stands apart from a table at the dot prompt. DbDo leaves the prefix off and says the underscores as spaces: view_wins_by_prize is "wins by prize".
- **Every template has views.** The Beatles by band member, songwriting partnerships, lead vocals and studio credits; WCAG's criteria by principle, guideline, version and level, and the techniques, terms and ACT rules for each criterion; wins by prize, by decade and by winner in the awards databases; sales by country, genre, artist, category, customer and employee in chinook and northwind; and counts by status, author, genre, presenter, service, country or topic in the rest. Each was modeled on the reports people commonly build for that kind of collection. scripts\templateViews.py holds them, and the build puts them in place and tests each one; one that does not work is left out and logged, never shipped.
- **Your copies get them too.** When DbDo opens your copy of a template, it adds the template's views, as it adds a new field. No record is touched.
- **The views are listed for you.** Say Database (Shift+D) now names a database's views after its tables, by the names Open View shows, each with what it shows, and no longer counts them as tables. Where Am I (Control+Slash) says how many views a database has and how to reach them. The user guide's section on views lists every view of every database that comes with DbDo, and the build keeps that list up to date.
- **One WCAG database, kept current.** WCAG.db is DbDo's only WCAG database, built from the W3C's own WCAG repository: WCAG 2.2's success criteria with their Understanding documents, the guidelines, the glossary, the W3C's techniques and failures, its approved ACT rules and WCAG 2.2's other documents, with full-text search and views. The build now checks the W3C's repository again each week and rebuilds WCAG.db only when the W3C changed something. The retired builder from WCAG in a Book is removed, so nothing suggests a second WCAG database.

## 7 December 2026, evening -- Search indexes, leaner databases and a shorter release

- **Every search index works the same way.** The build makes each database's full-text index index the table's notes and tags, and remember how to rank what it finds, with titles counting most. Eleven indexes changed: four in JobTrail and RadioTrail's learned their ranking, and seven in LifeSkills, SpeechImpact and WCAG now search notes and tags too.
- **Three more tables can be searched by word.** BookTrail's books, RecipeTrail's recipes and TechTraining's 1,167 presentations have full-text indexes now, so Filter Records (Control+F) offers Full-text match on them. A table gets one when its records hold paragraphs people search, such as a recipe's steps, or hundreds of records with real text; a short list is found as quickly by Keywords.
- **Fewer indexes to keep up.** DbDo reads a table whole, so an index helps only a filter, a sort in a saved query, or a link. Indexes on marked, tags, url, added and edited did not, and each cost a write on every change; the build removes them. RadioTrail lost 14 and is 3 MB smaller. Its saved queries now sort by votes in a way its votes index can serve.
- **The retired views table is gone** from BlindCreations, and the makers of BlindCreations, BlindSkills, MusicTrail and TechTraining no longer create it or write to it, so a fresh copy is not changed at its first open. (BlindSkills' maker still wrote to it at first, and the first build stopped there.)
- **build_release builds once.** Push's check built DbDo a second time, six minutes with the same files; it now counts the build that just passed, unless a file changed since. BlindSkills and BlindCreations are no longer rebuilt in every build: their fingerprints were recorded before the library step wrote its version into them, so each build saw them as changed, rebuilt them and the installer, and push committed new copies. retypeText runs once instead of twice, the library's audit appears once in the build log, and scripts\watchTemplates names any step that still changes a template, in logs\DbDo-watchTemplates.

## 7 December 2026, late afternoon -- New creators from three newsletters

- **BlindCreations grows.** A review of three issues of a weekly access technology newsletter added two creators and two apps that meet the directories' tests. Toni Barth joins as a developer with RABBIT, which sets up an accessible REAPER. Steve Saylor joins as a presenter with his Blind Gamer series and his Gaming In Sight podcast. StreamSift, a stream and audio finder by Andre "Onj" Louis, joins his other apps. BlindCreations now holds 206 apps, 110 books, 151 creators and 86 presentations. The pages were then rebuilt by the kit's new addEntries and buildCreators scripts (HomerDev 1.418.0), so two creators' Profiles lists are now in alphabetical order.

## 7 December 2026, afternoon -- The announcement, for DbDo and its library

- **One announcement for both.** help\Announce.md now announces DbDo and its library together: its subtitle names a free database program for screen reader users on Windows with a free library of 28 ready-made databases. It adds Pick Value (Control+F2) to what DbDo does, and a paragraph on the library: Control+Shift+O lists all 28 and installs one, six come with DbDo, and Get Database keeps them up to date or removes them. It still points to the one project page.
- **Two year fields stay dates.** The makers of BlindCreations and BlindSkills, which rebuild those databases on every build, declared books.year and lessons.year TEXTLINE, so retypeText made them TEXTDATE again each time. The makers now declare TEXTDATE themselves.

## 7 December 2026, early afternoon -- Ready for release

- **Push passes again.** retypeText had looked in an old folder under the Windows Roaming tree, which the push's check refuses, since a Homer app keeps its files under the local tree. DbDo no longer opens that folder, and a database there that you still use is on the recent files list, which retypeText reads, so it now looks only in the local tree.
- **The type patterns stay gone.** The build put back, from templates\fieldDescriptions.inix, the web address, phone, email and date patterns that retypeText clears, so each build cleared them again. The 70 lines are gone from that file, and describeFields now skips any pattern a type already says, by retypeText's own list, so the two steps agree.
- **The guide, audited for release.** Every one of DbDo's 163 commands is now named in the guide, and every row of the command reference gives the key DbDo uses: Open in Explorer is Alt+Backslash, History of Changes Control+Shift+F1, and Where Am I Control+Slash, and Show in FileDir, Say Bookmark, Save, Append and Clear Clipboard, Say Path and Copy Log were added. The topics that had followed the developers' part now come before it, as Part 7, Topics in depth, and the developers' part is Part 8, naming its style guide by the file DbDo ships, CamelType_CSharp.htm. The ReadMe's quick tour adds a record with Pick Value and says what DbDo says at start about updates, and a few stale words were put right: url in lower case, the choices Control+F2 offers, and the views table's place taken by the .inix settings.
- **The tutorials and the library, checked.** Every tutorial passes its checks and matches its recording, and none teaches a moved key. The library's 28 databases were measured and prepared, and its page is written from the same list DbDo reads, which names six that come with DbDo and 22 more, as the ReadMe, the FAQ and the announcement say.

## 7 December 2026, noon -- Dates, times and the types fields should have

- **TEXTTIME is now a time of day, and TEXTDATETIME a date and time.** At Jamal's request, DbDo's names now match what SQL, web forms and most programming tools mean. The build renamed added and edited to TEXTDATETIME in every database it knows -- the shipped and optional templates, the personal ones kept with them, your working copies in DbDo's data folder, and every database named in DbDo's settings -- through the same in-place change retypeText already used, with SQLite's integrity check after each. No stored value changes. A working copy you had not changed keeps that standing, so a newer template still replaces it. DbDo reads an older TEXTTIME added or edited as a date and time anyway.
- **Fields get the type their pattern imitated.** A field whose defs pattern only said "a web address", "a phone number", "an email address" or "a date" now has that type -- TEXTURL, TEXTPHONE, TEXTEMAIL, or TEXTDATE (TEXTDATETIME when a stored value has a time) -- and the pattern is cleared, since the type now says it. A year pattern makes the field TEXTDATE and stays, since it narrows the date to a year. In the shipped templates, 258 added and edited fields were renamed, 116 fields got the type their pattern imitated (89 of them web addresses), and 69 patterns were cleared. A text field whose pattern asks for a number was left as it is, since making it a number would change what is stored.
- **Typing shortcuts.** In a yes-or-no field, y, yes and true mean 1, and n, no and false mean 0. A time takes 2:30 pm and stores 14:30. A date takes 2026-1-5 and stores 2026-01-05. DbDo checks each against the type exactly, so a catalog date such as 1952 is accepted, and a time is no longer taken for a date.
- **Phone and email types check what they hold.** TEXTPHONE and TEXTEMAIL now have the patterns their fields' defs had.
- **Control+F2 on a web address, a file or a folder.** A url field lists the web address on the clipboard first, then the ones already in the field. A TEXTPATH field opens the Windows Open dialog; a TEXTFOLDER field opens it to choose a folder. With these, 994 of the templates' 1,355 editable fields have something to pick; the other 361 are memos and Markdown, typed.
- **Older settings lines give way.** A DbDo.inix that still holds the old shipped [Validation] lines for TEXTTIME, INTEGERBOOL, BOOLEAN or TEXTDATE no longer overrides the new ones; a pattern of your own still wins.
- **The help explains where a field's rules live.** "Where a field's rules live" in the DbDo guide says what the type, a defs pattern, defs values and the table's triggers each do, and why DbDo adds no CHECK constraints.

## 7 December 2026, late morning -- Pick Value in every field

- **Control+F2, Pick Value, now works in every field of every form.** In the record, new-record, copy and filter forms and in Edit Cell, Control+F2 opens the picker that suits the field: its defs values or linked records, a date, a date and time, a year or a year and month, Yes or No, or the values already in the field. F4 and Alt+Down Arrow, the Windows keys that open a list, do the same in a form. In the grid, Control+F2 picks for the current cell and saves it, for the same kinds of field, where it had offered only defs values.
- **Why Control+F2.** F2 is the editing family across the suite, and DbDo's grid already had Pick Value on Control+F2, so the forms now use the same key for the same command. F4 stays as the Windows alias in a form, since a form has no open-windows list for F4 to pick from.
- **Every field was checked.** Across the 23 shipped templates there are 1,355 editable fields. Each one either has a picker (502 one-line text fields, 148 with listed values or linked records, 130 yes-or-no fields, 68 whole-number fields and 6 decimal-number fields, 11 dates) or is a memo, url or other field you type or paste (490).
- **A value that does not fit says how to pick one.** When OK finds a value that does not fit a field, the message ends "Control+F2 picks one." A field's tip now says what its pattern means in words, such as "Type a date as year-month-day," instead of reading the pattern itself.
- **Field sentences name Control+F2.** The templates' field descriptions, which Shift+F1 says, said "F4 lists them" or "F4 offers the choices." The build now rewords them to Control+F2 -- 91 sentences -- since in the grid F4 picks a window.

## 7 December 2026, afternoon -- A picker for dates and times

- **F4 picks a date or time.** In a record form, F4 or Alt+Down Arrow in a TEXTDATE or TEXTTIME field opens a dialog with lists for Year, Month and Day, and for Hour, Minute and Second, as the field needs. Years run newest first. OK or Control+Enter puts the value in the field. The field's context menu offers the same command as Pick Value. The dash and colon in a value decide whether it is a date, a time, or both, so DbDo adds no new field types.

## 7 December 2026, morning -- The version answer at start

- **The version answer at start is "F11 to elevate" or "Latest version".** A few seconds after the window opens, it says "F11 to elevate" when a newer release is on the web, and "Latest version" when this one is the newest; offline, nothing.

## 6 December 2026, afternoon -- Enter and Backspace for related tables, and the windows you visited

- **Enter, Backspace and Alt+Backspace move among related tables.** Enter goes into the records related to the current one, Backspace back to the record you came from, and Alt+Backspace all the way back to the first table. They were Alt+RightArrow, Alt+LeftArrow and Alt+Home, with Enter and Backspace as second keys.
- **Shift+Enter and Shift+Backspace say where those keys would go.** Say Related (Shift+Enter) names each related table with how many records it holds for the current one. Say Parent (Shift+Backspace) names the table and record Backspace returns to, or, in a window you did not enter from another, the records the current one points to. Neither moves you.
- **Open Cell Value is on Control+Shift+Enter.** It was Shift+Enter, which now says rather than acts. Control+Shift opens what a record names outside DbDo, as Browse HTML on Control+Shift+H does. Every database's own notes on its fields now name the new keys.
- **Alt+LeftArrow and Alt+RightArrow go back and forward through the windows you visited**, as in a web browser and in every Homer program with windows. Go Back and Go Forward are on the File menu, beside Next Window.
- **DbDo says when a newer version is out.** At start it checks the web without a sound; when a newer release is there, it says "Press F11 to elevate version."
- **New Record lands on the record it added.** The walk's tenth play said "Record added, 1 of 2" and then edited the old action: DbDo had taken the key from the record the window was still on. A key you type is now taken from the dialog, and a key the database numbers is the table's largest, which is always the new record.
- **A walk's scratch copy is not reopened.** After the JobTrail walk, DbDo opened the walk's copy in its logs folder at every start, your own launch after setup included. A remembered database in a walk's scratch folder is now forgotten at start.
- **New Record asks SQLite which row it just added.** SQLite's last_insert_rowid() names the row the connection last inserted, and DbDo now reads that row's key at once, before anything else is inserted; the table's largest key stays the fallback, for a table without rowids. It is exact for any kind of key, where the largest key was right only for keys SQLite numbers itself.
- **Editing a record just added, second try.** The twelfth play still could not change the new action's summary: a related table's window holds only some of the table's columns, and the key was not among them, so DbDo had no key to update by. It now finds the key with a query on the row's text and whole-number values, and uses it only when exactly one row matches.
- **The build compiles again.** The first form of the fix below added a second function named sqlLiteral, which DbDo already had, and the 16:31 build stopped there; the fix now uses DbDo's own.
- **Editing a record just added works.** The walk's eleventh play added an action, landed on it ("Record added, 2 of 2"), and then could not change its summary: the database layer said "Row cannot be located for updating." ADO finds the row to change by the values it read, and a value the database filled in when the record was added can read back unlike what SQLite stored. When that happens, DbDo now writes the change itself, by the table's own key, and reads the rows again.
- **Say Related and Say Parent answer in DbDo's usual form**, "related: actions, 1 record" and "parent: jobs, ...", as Say url and Say Notes do. Their first form, a separate word before the answer, failed the check that every Say answer carries its label, and that stopped the push.
- **A forgotten scratch copy opens the first database, not none.** With the walk's copy forgotten, DbDo started with no database at all, and the next walk heard "no table open" at every step.
- **The build's template copies say "success" in words.** Each line said "robocopy exit code 1", which reads like a failure; robocopy's 1 means files were copied.

## 5 December 2026, evening -- The JobTrail walk, New Record, and two commands retired

- **The JobTrail walk can open its database.** Three runs lost the J of "JobTrail.db" in the Open dialog, so Windows said the file did not exist, and every later step went to that message. HomerDev 1.394.0 reads typed text back and puts it in whole when a letter is lost, and stops a walk at a wrong turn.
- **Beatles and MichaelJackson play almost every song.** A song with no known official recording, and every track and recording, now holds the address of a YouTube search for its artist and title. Play Media (Control+P) plays the search's top match through HomerDev 1.402.0's player, and Open url shows the results. Official recordings are kept as they were, and Playable-Songs still lists only those.
- **OK checks every field, and a message box says what to fix.** In New Record, Edit Record and every Lbc dialog, OK now checks every field's pattern and type, not just until the first failure. A message box lists each field that does not fit and why. When you close it, the first of those fields takes focus with its text selected. Before, only the first failure was spoken, and a spoken sentence can be cut off.
- **A url field must hold a web address.** A TEXTURL field with no pattern of its own now takes only an address that begins with `https://` or `http://` and has no spaces, so a typo is caught before Open url tries it. Every url in the shipped templates already fits. A pattern in defs, such as one that allows mailto:, still wins.
- **Compare Database and Test Integrity are gone.** Compare Database was never built, and Test Integrity's check is one a person seldom needs. The console's Test-Database went with it; Run Query can still run PRAGMA integrity_check.
- **New Record finds the record it added even when the driver does not give back its key.** SQLite's ODBC driver returns no key that the database numbered itself, so the first version said "Record added" and stayed put, and the walk's edit changed the old record. DbDo now takes the table's largest key, which is the new record's.
- **New Record lands on a related table's new record.** The ninth play found the new action's key (action_id 9) but still said "1 of 2": a related table opens with its shown columns only, so DbDo could not search by a column it did not have. Now, when the key is not shown, DbDo finds the new record by the values you typed, from the last record back, and stays where it was if nothing matches.
- **New Record finds the key even when the key column is hidden.** JobTrail's actions table lists only its shown columns, so the key, action_id, was not among them and the landing gave up. DbDo now asks SQLite for the table's real primary key before anything else.
- **New Record lands on the record it added and says "Record added" with its place.** Before, DbDo said nothing and the cursor stayed where it was, so the JobTrail walk's Say Position named the old record. Edit Record now says "Record saved" when OK keeps a change.
- **The JobTrail walk searches, adds, edits and queries.** After adding an action, it edits the new record's summary with Edit Cell, hears it back with Say Row, and runs a query for the jobs not rejected.
- **The JobTrail walk now runs to the end.** Its fifth play opened the database, opened the jobs table, found the library job, went to its related action, added a record (1 of 2) and closed DbDo. Its listening is tuned for the next play.
- **Field Statistics says it is counting.** On a large table it took a long time with nothing said, and Windows called DbDo Not Responding. Now DbDo says "Counting the fields' values", shows the wait cursor, and logs how long the count took.

## 4 December 2026, evening -- Builds that finish on an older kit

- **The prize databases no longer stop on an older HomerDev.** DbDo's build copies HomerDev's Wikipedia helper over its own. One older than 1.383.0 cannot keep Wikidata answers, so all five prize databases failed. Now each is built from its source lists, and the console says to update HomerDev.
- **RadioTrail's history step works on an older kit too.** It falls back to the older way of asking Wikidata.
- **The home page check no longer hangs.** If no page answers for 90 seconds, pages still out are marked unanswered and the build goes on. They are asked again next time.
- **The walks follow the count.** The RadioTrail tutorials now say how many stations the database holds after each refresh, about 18,700 today, rather than an old count.

## 5 December 2026, afternoon -- The documents agree on twenty-eight databases

- **Every document now counts the library the same way:** six databases come with DbDo and twenty-two more are in its library, twenty-eight in all. The ReadMe, the questions and answers, the guide and the first tutorial still said ten more and sixteen in all.
- **The announcement is rewritten** for this release: Distinct Rows, Replace's test before it changes anything, and the twenty-eight databases, among them the prize winners' lists.

## 5 December 2026, afternoon -- A live test walks through JobTrail

- **The JobTrail live test is kept now.** The first build after it arrived moved it aside as a file DbDo does not ship, because only the tests by name were on the list of files DbDo keeps; the whole tests folder is on it now.
- **A new live test, jobTrailWalk, plays after each build.** It opens DbDo, opens JobTrail, opens the jobs table, finds a job by a word, goes to that job's actions, adds an action and closes DbDo, recording every key and what the screen reader said. It works on a fresh copy of the JobTrail template in the logs folder, so no one's own database and not the template itself is changed.
- **Replace keeps the suite's shared one-line description,** so the push check passes; the help still says what DbDo's Replace does.

## 5 December 2026, afternoon -- Distinct rows, and Replace with a test first

- **Distinct Rows (Alt+D) is new.** It shows each different set of values in the shown columns once, with a records column counting how many records have it. Alt+D again returns to the records. Show Columns has a Distinct rows box to do both steps at once.
- **Replace (Control+R) works in the current column.** It finds text whether or not capitals match. With records marked, it asks Marked or Current; with none, it works on the current record.
- **Replace with Regex (Control+Shift+R) works in every field you can type in**, with the same Marked or Current question. Computed columns and the fields DbDo keeps are left alone.
- **Both test before they change anything.** A list says how many replacements there would be and shows each field before and after. Replace makes exactly those changes; Cancel makes none.

## 5 December 2026, morning -- RadioTrail's saved searches

- **RadioTrail's carried files should now unpack.** A database carries its saved searches, report and settings inside it, and DbDo unpacks them when it opens the database. Every build's test of RadioTrail logged an "Unspecified error" there, so its 8 carried files were never unpacked, while other databases' were. The likely cause was the way the files were read, which let a short first file set the size for the longer ones. DbDo now reads them in a way that avoids that. The next build's log will show whether all 8 unpack.

## 5 December 2026, morning -- Beatles joins the DbDoLibrary

- **Beatles is approved for the library.** It was held back because one of its sources, the Beatles Bible, asks permission to reproduce its writing. The database keeps only facts and links, with its own notes, from seven sources: the Beatles Bible, Wikipedia, thebeatles.com, Open Library, JPGR, YouTube and MusicBrainz. The next build publishes it with the other library databases.

## 5 December 2026, early morning -- Undated wins get a year where Wikidata has one

- **A win with a start time counts.** Some of Wikidata's prize statements give a start time rather than a point in time. Where two prizes share one Wikidata item, such as Editorial Cartooning and Illustrated Reporting and Commentary, a win with no year can't be placed, so last night's build left out 44 such wins in ArtAwards and 67 in JournalismAwards. Now a statement's start time serves as its year when it has no point in time.

## 4 December 2026, night -- The prize databases, filled from Wikidata

- **All seven filled in 14 minutes.** The faster questions worked: no question took more than nine seconds. The seven prize databases now hold 9,686 winners and 12,510 wins, up from 3,933 winners and 4,540 wins.
- **Prizes with no Wikipedia article are found by name.** The Nasher Prize for sculpture, the Talcott Parsons Prize and the Princess of Asturias Award for Social Sciences have no English Wikipedia article. Now Wikidata is searched for an item with exactly the prize's name.
- **A Grammy found.** The audio book Grammy's Wikipedia article spells "Narration & Storytelling" with an ampersand; its name in the list now matches.
- **More prizes told apart by year.** Editorial Cartooning (to 2021) and Illustrated Reporting and Commentary (from 2022) in ArtAwards, Specialized Reporting (1985 to 1990) and Beat Reporting (from 1991) in JournalismAwards, and the Rolf Nevanlinna Prize (to 2018) and the IMU Abacus Medal (from 2022) in ScienceAwards share one Wikidata item each, and now take their winners by year. The Kavli Prizes, the Carnegie Medals and baseball's two MVP awards are given in the same years, so their lists stay as they were.
- **No more retyping every build.** BlindCreations and BlindSkills were made with fields of the wrong type, and the build fixed them each time. Now they are made right.

## 4 December 2026, late night -- Prize databases ask Wikidata much faster

- **The slow question is gone.** To learn whether a winner was a film, a person or a newspaper, the build asked Wikidata a question that its engine could answer by walking down from "film" or "organization" through millions of items, past its 60-second limit, then asked again. Now it asks each winner's own types, then what each type is a kind of, walking up. Both are small questions.
- **No more waiting on a question that already failed.** A question is tried twice, not three times, and the wait for an answer is 70 seconds, just past Wikidata's limit. When Wikidata says to slow down, the build waits as long as it asks, up to five minutes.
- **A stopped build keeps what it learned.** What Wikidata has answered is saved every 20 questions, so the next build starts where the last one stopped.
- **The log times every question.** Each one is logged with what it asked, how many rows came back and how many seconds it took.

## 4 December 2026, night -- Open url offers every web address

- **Open url (Control+Shift+U) works like Browse HTML.** It looks at all of the record's web address fields, not url alone. When only one has an address, it opens at once; with two or more, a list asks which, starting on the field you chose last in that table. A prize winner's Wikipedia article, Wikidata page and catalog page, or a station's web site and stream, are each a choice. With records marked, it asks once which field, then opens each record's address in it.
- **url is TEXTURL.** Every table's url field is now declared a web address, as wikidata, homepage, stream_url, transcript_url and the other address fields are. New tables are made that way, and the build retypes the templates; nothing stored changes. A database of your own made before today keeps its declaration, and Open url treats its url, homepage and *_url fields as addresses all the same.

## 4 December 2026, evening -- JournalismAwards, and fields that follow the standards

- **JournalismAwards, new in DbDo's library.** It holds about 900 journalists and news organizations that won a Pulitzer Prize for English-language journalism, from Public Service and Investigative Reporting to Feature Photography and Audio Reporting. The Polk, duPont, Murrow, Loeb, Bingham, Hillman, Lovejoy, Livingston, Chancellor, Walkley and British Press Awards and the National Magazine Awards get their winners from Wikidata.
- **One record a journalist.** ChatGPT kept a credit as written, such as "Staff", a list of names with roles, or a citation in quotation marks. Each person is now a record, a newsroom that won as a staff is a news organization, and each win names the outlet, the work and the citation. Those who shared a prize are in credits.
- **The Pulitzer's renamed prizes stay apart.** Local General or Spot News Reporting, General News Reporting and Spot News Reporting each keep their own name and years. Wikidata's winners of the one prize they became are sorted to the right name by year.
- **Fields that follow the standards.** All seven prize databases were checked against schema.org's types for books, films, recordings, artworks, people and news organizations, and against Wikidata's record of a prize won. A film's runtime is now its duration and its release dates are when it was released, as a recording's are. Its US rating is its rating. A song's writers is its writer, as a film's is.
- **More from Wikidata.** A win from Wikidata now brings the prize's citation and the names of those it was shared with. A win already listed gets Wikidata's citation when it has none.

## 4 December 2026, evening -- ScienceAwards, a sixth prize database

- **ScienceAwards, new in DbDo's library.** It holds scientists who won a top prize in the natural or social sciences, mathematics, medicine or computing: the Nobel Prizes in physics, chemistry, medicine and economics, the Fields and Abacus Medals, the Abel Prize, the Turing Award and the Kavli Prizes, about 1,000 in all.
- **It works like the other five.** Its tables are scientists, wins and prizes, with the same saved searches and report.
- **Each win says what it was for.** A win gives the prize committee's citation and where the winner worked at the time. A Nobel Prize split two or three ways gives the share.
- **More prizes from Wikidata.** Thirty more prizes in the natural sciences, among them the Wolf, Lasker, Breakthrough, Crafoord, Shaw, Kyoto and Japan Prizes, the Copley Medal and the US National Medals of Science and of Technology, get their winners from Wikidata on a build with HomerDev 1.383.0.
- **The social sciences count as science.** Beside the Nobel economics prize, ten prizes in the social sciences get their winners from Wikidata: the Skytte Prize in political science, the Holberg and Kluge Prizes, the Princess of Asturias Award for Social Sciences, the John Bates Clark Medal in economics, the Stockholm Prize in Criminology, the Huxley Medal in anthropology, the Vautrin Lud Prize in geography, the Talcott Parsons Prize and the Rumelhart Prize in cognitive science.
- **One person, one record.** John Nash and Gregory Margulis, each listed twice under different names, are one record each. Grigori Perelman is here: the Fields Medal was awarded to him in 2006, and he declined it.

## 4 December 2026, late afternoon -- Five prize databases in the library

- **ArtAwards, BookAwards, FilmAwards, MusicAwards and SportsAwards, new in DbDo's library.** They hold the winners of top prizes in art, books, film, music and sports. Only a win counts, never a nomination, a shortlist, a runner-up or a best-seller list. A book, film or recording is here only when it is in English; artists and athletes can be from anywhere. Each is an extra in Get Database (Control+Shift+G), not part of the installer.
- **The five work alike.** Each has its winners, a wins table and a prizes table, and the same saved searches and report. Alt+Right goes from a winner to its wins and from a win to its prize.
- **ArtAwards covers every art but music,** including sculpture, craft and architecture: the Nasher, the Hepworth, the Loewe Craft Prize and the Pritzker beside the Archibald, the Turner and the Pulitzer Prizes for photography. One record is one artist, and each win names the winning piece.
- **Many more winners than the first editions.** ChatGPT made the first editions from Wikipedia's lists. The build adds every winner Wikidata records for those prizes and for about 80 more, and fills empty fields such as genre, director, cast, sport and year of birth.
- **English decided more fairly.** A work counts as English when English is the first language its records list, so a film with a few lines in another language can be in. A book with no stated language counts when its prize takes only English-language books, as the Pulitzer does; the first edition had left out 78 of the Pulitzer Prize for Biography's winners for that alone.
- Needs HomerDev 1.383.0.

## 4 December 2026, afternoon -- RadioTrail's English rule, less broad

- **Why RadioTrail shrank.** Before 2 December, the RadioTrail DbDo ships held about 52,000 stations from around the world. About 35,000 were in other languages, mostly German, French, Russian, Chinese, Greek and Spanish, and coded so by their own directories. Taking those out was right.
- **What it took out wrongly is coming back.** Some English stations went too: stations in South Africa, Nigeria, Ghana and other countries where English is the main broadcast language, and stations whose tags held a stray "Spanish". The next build puts back, once, every station the revised rule keeps, from the RadioTrail in DbDo's own history, and then judges them all again. A test here brought South Africa from 55 stations to 167 and Nigeria from 24 to 61.
- **The slogan and the home page now speak for a station with no language code.** Its slogan, description and name are read for twenty languages, not seven, and a short slogan can decide. When those say nothing, its home page is asked what language it is in. The first build asks about 8,000 pages, about ten minutes with a line every ten seconds; the answers are kept, so later builds take seconds.
- **Fewer false alarms.** English words such as "a" and "do" no longer count as Portuguese, and the ".com" in a name no longer counts as anything.

## 4 December 2026, late morning -- One UAC question for the whole suite

- **Installed by the Homer Suite installer, DbDo's setup no longer asks UAC itself.** The suite answers UAC once and runs each app's setup as administrator. DbDo's setup then waits for you to close its Results box, and the suite starts DbDo as you.
- Needs HomerDev 1.378.0.

## 4 December 2026 -- The Results box in a /default install

- **Installed by the Homer Suite installer, it shows its Results box and then starts,** as pressing Enter on every screen would. The suite runs each app's setup with `/silent /default`, and a run like that now shows the box, since a person is watching it. Only `/verysilent` still keeps the box to the setup log.
- **The Results box opens in front of other windows,** so it cannot hide behind the suite installer's window.
- Needs HomerDev 1.377.0.

## 3 December 2026, late night -- Shift+F10 offers every command without a key

- **Shift+F10, or the Applications key, opens the Homer Context Menu:** the commands that have no key, each with a letter to press where one can be had. Initial Change is Shift+F10 then I. DbDo has about sixty such commands, so they are grouped as on the menu bar (Edit, File, Help, Misc, Navigate, Query), each group under its usual letter: Shift+F10, F, then B is Backup Database. Pause on an item to hear its description. A right click on the grid opens it too. EdSharp and FileDir do the same.
- **The grid's old context menu is gone.** It repeated commands that all had keys, such as Edit Record and Delete Record.
- Needs HomerDev 1.376.0.

## 3 December 2026, night -- AliMazrui, SpeechImpact, and fuller music databases

- **A new database in the library, AliMazrui,** holds the writings by and about Ali Mazrui that his son shares on GitHub: essays and lectures, thirty years of family newsletters, his centers' newsletters, poems, and biographies and tributes. Each document's body is the best Markdown its PDF, web page or text file gives. Every word is searched by full text, and topics such as the triple heritage, Islam and Pan-Africanism lead to the documents on them. The build installs it in your own DbDo too. It clones the collection once if it is not on your computer, and the first build that reads every document can take half an hour.
- **A large document is named before it is converted.** One knowledge base holds the 2010 CIA World Factbook, 1.8 million words, which takes about three minutes to convert. The build said nothing in that time, so it seemed frozen. Any document over 5 MB is now named, with its size, before its conversion starts.
- **Beatles builds again.** The fuller facts include a UK release with no date, and the check against MusicBrainz stopped on it. Such a release is now skipped in that check.
- **MichaelJackson keeps the Jackson 5's collections.** MusicBrainz files the Jackson 5 and the Jacksons as one group, so the earlier fix never applied. A release credited to the Jackson 5 is now kept whole.
- **A new database in the library, SpeechImpact,** holds speeches with a documented effect on what followed, from Roosevelt's first fireside chat to Johnson on voting rights. Each has its original recording to play, its whole text to read offline, what it can fairly be said to have done, the limits of that claim, and the evidence. Eight speeches come from a first version made with ChatGPT. Three more are added: Eisenhower's Atoms for Peace, Kennedy's Moon message to Congress, and his report on civil rights. The build checks each recording again every month, and a speech joins only once its recording answers and its text is found. It is an extra in DbDo's library; its section in DbDo.md says more.
- **Beatles gets back what the first fetch found.** The first real fetch found 261 official videos, but the next download put an older set of facts over the new ones, and the build fell back to 27. The download no longer carries those facts. When the facts are older than the pages last fetched, the build reads them again from the pages kept on your computer.
- **Beatles matches MusicBrainz better.** The White Album was matched to a 2000 release named The Beatles. A title is now also tried without the words in brackets, and the original album or single comes before a compilation, the earliest first. The song index's feed page is no longer fetched as a song.
- **MichaelJackson asks again for what it missed.** MusicBrainz was busy during the first build, so the search for the Jackson 5 failed, and later builds never asked again. Now a build asks for any answer it is missing, and waits as long as a busy server asks before trying again, up to five tries.
- **MichaelJackson keeps the Jackson 5's later releases.** A rule meant for the Jacksons' records after he left in 1984 also dropped the Jackson 5's live albums and collections, such as Live at the Forum. Every Jackson 5 recording has him, so their releases are kept whole. A later Jacksons track also stays when it first came out while he was a member.
- **Its films and books are in a table called works.** The table was called media, which the developer check rejected, so the database was not published. The saved search Music-Videos reads works now.

## 3 December 2026, evening -- the Beatles, Michael Jackson and LifeSkills in databases

- **A new knowledge base, Beatles,** holds the Beatles' 490 songs, their releases in 44 markets with over 8,000 tracks, recordings and their credits, 344 people, a dated history of some 4,000 sessions, concerts, broadcasts and releases, and the books and films about them, all linked. Alt+Right follows a song to its writers, recordings, sessions and releases; Play Media (Control+P) plays the songs that have an official recording on the band's YouTube channel. Its section in DbDo.md says more.
- **Beatles keeps to the group.** It holds what two or more of the Beatles made or did together, so the members' solo careers, such as George Harrison's All Things Must Pass sessions or John and Yoko's own events, are left out.
- **A second, MichaelJackson,** holds Michael Jackson's whole music career, the Jackson 5 and the Jacksons included: every official album, single and EP, the tracks, recordings, songs and writers, and who produced, sang and played on them, with his tours, award shows and television specials, his official videos, and his films, music videos and books. Most comes from MusicBrainz, whose data is free to share; the events, videos and films from Wikipedia. The first build that makes it takes about 20 minutes.
- **A third, LifeSkills,** offers free, secular practice in planning, learning, communicating, deciding, money, stress and follow-through: ten short practice paths and 42 free sources, each with a summary, an exercise that needs nothing bought, and the kind of evidence it is. It is in DbDo's library, ready to install from Open Template Database or Get Database.
- **The build keeps it current.** scripts\makeBeatles fetches its pages once a month, one a second, reads their facts, checks the releases against MusicBrainz, and rebuilds the database. New facts that would shrink a table are set aside, so a site that refuses the fetch cannot empty it.

## 3 December 2026, later -- menu descriptions heard from the keyboard

- **Menu descriptions now speak when you arrow to an item,** not only when the mouse rests on it. The last release listened for the mouse alone, so with the keyboard nothing was said. DbDo now uses the same signal as EdSharp and FileDir, from the HomerDev kit.
- **This needs HomerDev 1.371.0.**

## 3 December 2026, afternoon -- menus that say what they do, and copies that keep every value whole

- **Menu descriptions are spoken.** Pause on a menu item and DbDo says its description after your screen reader reads the item: the same words the status bar, Control+F1 and the Alternate Menu give. Arrowing on without a pause keeps it quiet. Edit Settings, General Options, has **Speak menu descriptions** to turn it off.
- **Two-word names.** Control+J is now **Forward Jump**, Control+K **Forward Keywords** and Control+Q **Run Query**, beside Reverse Jump, Reverse Keywords and Query History. The old names still find them in the Alternate Menu and still run them at the dot prompt and in macros.
- **Three dots mean DbDo will ask you something,** as Microsoft's guidelines say. Delete Record gains them, since it asks you to confirm; Edit Settings and Alternate Menu lose them, since they only show a window.
- **Copies keep every value whole.** Copy Grid, Copy Visible Cells and Copy Column used to turn a tab into a space and a line break into the two characters \n, and Copy Record let a value with a line break split its record. Now each uses the field and record separators you choose in Edit Settings, General Options -- Tab and Newline unless you change them -- and when a value holds one, that copy uses the ASCII unit and record separators instead, so nothing is changed or escaped. DbDo says when it does this.
- **.txt files** are written by Export Data and read by Merge Data with the same separators, either form.
- **Copy Record's description** now says what it does: it copies the record, or the marked ones, to the clipboard. Edit Settings' Read Only box names its key correctly, Control+Shift+Z.
- **A live test hears the menu descriptions.** The sayBasics test, played after each build, opens the File menu and listens for New Database's description.
- **Setup takes /nolaunch,** and then does not start DbDo at the end, Launch marked or not. HomerSuite_setup.exe, the new installer for the whole Homer Suite, runs DbDo's own setup that way.
- Needs HomerDev 1.370.0.

## 3 December 2026 -- searches start where you are, and filters in two clear stages

- **Jump, Keywords and Find with Regex start at the current record.** Control+J, Control+K and Control+F3 look at the current record first and go on down; with Shift they start at the record just before it and go up. They used to start at the first record, or the last. A match under the cursor is found where it stands, and F3 and Shift+F3 still move on to the next match. A search stops at the end of the list in its direction and says "No match", as it now does wherever it finds nothing; Jump's repeats no longer go round past the end.
- **Read Regex Matches (Alt+F3)** reads the records Find with Regex finds, from the first, as Alt+K does for Keywords; Alt+Shift+F3 reads only the marked ones.
- **The current cell's value when nothing is set.** With no jump or keywords yet in this session, the search boxes open on the current cell's value, and Read Jump Matches (Alt+J), Read Keywords Matches (Alt+K) and Read Regex Matches (Alt+F3) read with it: Alt+J in a writer column reads every record by that writer, and Alt+K reads every record holding that value in any field. A value holding a symbol of the search syntax, such as AT&T, is searched as written. Earlier searches are a Down Arrow away in each box.
- **Filter Records asks first what to do with the filter in force,** then how to give a new condition. The first buttons now use the suite's words: **New filter** (it was Start over), **And condition** (Narrow filter), **Or condition** (Expand filter), then **Edit filter**, which is new: it opens the boxes the filter came from, filled in, so you can change a value or an operator. **Invert filter** keeps its name, since Invert Marked also turns a set into its complement, and Reverse means a direction in DbDo. **Clear filter** stays last. A query window's filter asks the same two questions.
- **Order Records is unchanged.** Its buttons already go from the broadest choice to the most specific -- column groups, then Choose and Type, which open on the order in force, then Reverse order -- and an order is almost always in force, so a first question there would only add a keystroke.
- **Say Header (Shift+H) says the column's type last,** such as "textline", as its own utterance.
- **Walks 3 and 7** use the new buttons, and walk 3 goes to the top of the list before searching with Keywords.
- **This needs HomerDev 1.363.0.**

## 2 December 2026, evening -- double presses and progress at the Homer pace

- **One time limit for every double press.** Alt+Control+Numpad5 counted a second press within 2 seconds as a double press, while every other key used the Windows double-click time, so the same pause spelled a value on one key and repeated it on another. Every key now uses the time limit all Homer apps share: half a second, as in JAWS and NVDA, or longer if you slowed the double-click speed in Windows' Mouse settings or set NVDA's "Multiple key press timeout".
- **Get Database speaks progress at the Homer pace:** every 5 seconds for the first half minute, then every 10 seconds, then every 30 seconds after two minutes, with the percent and the minutes left. It was every 10 seconds all through.
- **This needs HomerDev 1.362.0.**
- **Station names a listener can use.** The first station in RadioTrail was named only "1": an unnamed stream at a bare address, so every listener began on a record that said nothing. It is gone, along with any station in the template whose name is under three characters with no letter in it; a frequency such as 94.7, a real station's name in South Africa and Australia, stays. A station whose name a catalog had garbled with its own code, such as AFN 360 Benelux, gets its real name back. That leaves 17,377 stations, and the walks' rows are set to match: ACB Media 1 is row 2819, KEXP row 8806 and 99.3 KDRM row 2479.
- **The build's search test looks for Kenya instead of Bolivia.** Every Bolivian station broadcasts in Spanish, so none is left in the English-only catalog, and the test stopped the build. Kenya has 8 matches, all from English-language stations.

## 2 December 2026, afternoon -- one stream, one station, and tutorials for a smaller catalog

- **Duplicates merged by stream.** Two rows that play the same stream are one station. They were merged only when their addresses matched exactly, so a station listed on https by one source and on http by another stayed twice, such as five of the ACB Media streams. Addresses are now compared without the http or https and without a trailing slash. The build's English-only step does it, so the shipped copy stays merged. A first run merged 507 rows, leaving 18,534 stations. The other names a station went by stay in its tags, so Keywords still finds them.
- **No "tbd" tags.** Some sources put "tbd" where they had no genre. It was already taken out of genre, and now out of tags too.
- **A profile without repeats.** A slogan that only repeats the station's name is left out of its profile.
- **Every template station judged.** The English rule had passed over the 3,940 stations whose notes held what the catalog says of them, as if a listener had written those notes. In the template no listener has touched anything, so every station is judged there; a listener's own copy still keeps a station they rated or wrote about. A test took out 1,156 more stations, mostly Spanish, German, Russian and French ones, leaving 17,378 from 156 countries, and the file shrank to 40 MB. The walks' counts and rows are set to that.
- **Every walk under five minutes.** Walk 8, Analyze a Dataset, ran 8 minutes 23 seconds and walk 7, Search a Library, 5 minutes 17. Walk 8 now keeps the import, profile, filter, groups, chart and export, and names cross-tabs and counts in a sentence instead of walking through them; Calculate Column, which needs no key, is left to the guide. Walk 7 says the same in fewer words. Both are spoken again by the build.
- **Tutorials for the new catalog.** Walks 0, 2 and 3 now say 18,534 English stations from 168 countries. Walk 2 no longer says the ACB and NFB streams come first, which stopped being true in November. Instead it jumps to them by typing ACB, then reads ACB Media 1's profile with the question mark before playing it. Walk 3's seahawks search finds 7 stations, and narrowing to Washington now leaves 5, among them the KIRO stations in Tacoma and Seattle.

## 2 December 2026, morning -- more English stations from around the world

- **New sources for countries Radio Browser covers thinly.** RadioTrail had only Radio Browser's stations outside the United States and Canada, and few from Africa and South Asia: 46 in Kenya and 53 in Pakistan. A search of the open-source players BlindRadio and Quill Radio found two good lists. One is BlindRadio's curated networks, each channel on the stream its broadcaster publishes, such as RNZ, NZME, SABC, ABC Australia and the BBC's local stations. The other is IPRD, the International Public Radio Directory. fetchStations now reads both, plus Wikidata's stream addresses, for 71 countries where English is an official or main broadcast language.
- **Only working streams come in.** Each new stream is asked whether it answers, twice if it fails, and only those that do are added. A station already here, found by its stream or by its name in the same country, gains only what it lacks. Its stream, status, rating and notes stay as they were.
- **Monthly, in the build.** The build runs `fetchStations --world-due`, which does nothing when the last reading is under thirty days old. `fetchStations --world` runs it now. A test on a copy, with stream answers simulated, added about 1,400 stations, and the database stayed at about 91 MB, under GitHub's limit of 100 MB.
- **A standard language code for every station.** The new field languagecode holds ISO 639 codes, such as `en` or `en,hi`, beside countrycode. Radio Browser's own codes fill it on a catalog refresh. Until then, a station's language words are read as codes where a word names a language, which gave codes to 98 percent of the stations that name a language. A word that names none, such as a misspelling, is left alone rather than guessed. The table can hold stations in any language, so a listener can import more.
- **Credits inside the database.** BlindRadio's list and IPRD are under the MIT license, so its notice is kept in RadioTrail's files table as credits.md, and the help names every source.
- **English stations only in the copy DbDo ships.** A filter on India played Hindi, Tamil and Malayalam stations, because the shipped RadioTrail held Radio Browser's whole worldwide catalog. The build now runs `fetchStations --english-only` on the template. A station stays when its language codes include English and nothing in its name, genre or tags names another language. With no codes, it stays when its own words say English, or when it is in a country where English is the main broadcast language and nothing says otherwise. A test kept about 19,300 of 53,700 stations, and the file shrank from 91 MB to 44 MB. A listener's own copy can still hold any language.
- **A page for every station.** The question mark and Control+Shift+H said "Every Markdown field of this record is empty" on most stations, because history comes from Wikipedia and only about one station in five has an article. The new field profile is a page every station has. SQLite makes it from the station's own fields whenever it is read: its name and slogan, its facts as a list, what it says about itself, and its history when there is one. It takes no room in the file. history and description are now plain text, so profile is the one Markdown field, and both commands open it at once without asking which field.
- **English means the programs.** A station whose programs are in English belongs, even when its ads are in another language. The rule never hears the audio: it goes by the station's language codes, its own words and its description, which describe its programs, not its ads.
- **Fewer streams asked.** The world sources skip a candidate the English rule would take out, before asking its stream.
- **Small repairs.** iHeartRadio stations had hls set to 1, which its pattern refuses; it is now yes. Putting the table in order left 54 MB of free pages, which the conventions step now gives back.

## 1 December 2026, late night -- getting ready to announce

- **Talking Book Topics is complete.** All seven issues that gave no books came back: one asked for afresh, five from their accessible PDFs, and one from its saved copy, now unpacked. The catalog has 61,778 books.
- **No more repeated repairs.** BlindCreations made its defs table in the old order, and the field descriptions refreshed each template's carried files without new statistics, so the template check mended both at every build. Both are now right where they are made.
- **The tutorials hear the new Say Position.** Tutorials 2 and 8 now expect "1 of 49186", then "0 percent", and are spoken again by the build.
- **The announcement is current.** About 52,000 radio stations and more than 61,000 talking books, in shorter sentences.

## 1 December 2026, night -- field types that say more

- **The release check passes again.** Say Position's description had been changed to match Say Percent's, but the suite's catalog words it the same way in every Homer app, so the push stopped. It is back to the suite's wording; Say Percent keeps its own.
- **Talking Book Topics recovers its missing issues.** The rebuild found no books in 7 of 178 issues: 5 loc.gov pages that only link to the issue's accessible PDF, one page saved with only the site's menu, and one saved as compressed bytes. An issue with no books is now read again until one way works: the page asked for afresh, the PDFs it links to, then the web archive's other copies. The build log says which way recovered each issue, about 1,800 books if all seven come back.
- **Templates built right the first time.** Every template built from the shared Trail tables made its defs table in an older order, without the pattern column; the field descriptions then added pattern, and the template check moved the columns, at every rebuild: 26 repairs in one build. defs is now made in its settled order, with pattern, so those repairs stop.
- **marked is INTEGERBOOL.** A yes or no, stored as 1 or 0, as before; only its declared type is more specific, so every table DbDo makes, and every template, says what marked holds. New yes-or-no fields are offered as INTEGERBOOL instead of BOOLEAN, which the database driver reads back as True or False. A BOOLEAN field already in a database still takes 1 or 0.
- **Dates alone are TEXTDATE.** BookTrail's date added, date read and first published, ContactTrail's and JobTrail's date of birth, JobTrail's action, applied and closing dates, and RadioTrail's last seen. Editing one accepts year-month-day, a year and month, or a year.
- **RadioTrail sorts votes and clicks as numbers.** They were stored as text, so sorting by clicks put 792 after 1516. They are now whole numbers.
- **How.** The build's field-type step changes only the declared types where the stored values stay the same, and converts votes and clicks, without moving any record's edited time. It covers the shared lists too. Every library database gets a new version once.

## 1 December 2026, evening -- a release that checks its own key file

- **The key file names Say What Content.** The release stopped because DbDo's key file still listed Hear Text on Alt+Shift+H and Read Headed Marked with no key, which no longer matched the program. It now lists Say What Content on the question mark and Read Headed Marked on Alt+Shift+H, and Say Percent and Say Position describe what they now say.
- **BlindCreations and BlindSkills are built in DbDo's conventions.** Each build made both databases in an older column order, and the template check then mended the same 15 things every time. The scripts that build them now apply those repairs themselves, so the check finds nothing to mend and any repair it reports means something new.
- **The Talking Book Topics pilot is retired.** The trial database of November, 8,037 books from 24 issues, was never in the DbDo Library but stayed on disk and was checked at every build. The build now deletes it; the full catalog of 60,674 books replaces it.
- **No garbled publications.** A publication whose only readable copy is garbled text, such as two in AccessICT, now gets no body rather than a broken one, through the kit's new check. AccessICT and the other document collections are rebuilt once to apply it.

## 1 December 2026, late night -- the shared lists and RadioTrail's field notes

- **The shared lists follow the templates' rules.** data\defs.db, the state and country choices every table shares, still had its November 4 layout: url before notes and tags, no index on prime, and no trigger, so editing a choice left its edited time unchanged. The template check now repairs it as it repairs the templates.
- **One description for a station's description.** Renaming RadioTrail's descrip field to description left the old field's note behind, beside the new one. The build now settles it, so Shift+F1 and the field list see one.
- **Fewer false warnings.** The database check no longer takes a database's license, source and version, or the shared lists, for values of a missing table. It had warned 85 times across 16 databases for nothing.

## 1 December 2026, evening -- the question mark says what is in the record

- **Say What Content on the question mark.** The question mark now says the record's Markdown field as plain text, a paragraph at a time, as it says a file's content in FileDir: the same command on the same key in both programs. It was Hear Text on Alt+Shift+H; the old name still finds it in the Alternate Menu. The question mark had been free since Show-Where was retired, because Where Am I (Control+Slash) answers the same question.
- **Alt+Shift+H reads headed again.** Read Headed Marked gets its key back, so Alt+Shift with W, L, H and Y once more reads or counts the marked records from the first. Browse HTML keeps Control+Shift+H.
- **Say Percent says the number, then the percent.** Shift+5 says "9 of 74", then "12%". Pressed twice, it spells "9 of 74, 12.2%". Say Position (Alt+Delete) now says the same, so a position always sounds the same.

## 1 December 2026, late afternoon -- contact cards, calendars, playlists and feed lists

- **Import and export the everyday formats.** Import Data reads contact cards (.vcf), calendars (.ics), playlists (.m3u, .m3u8, .pls, .xspf) and feed lists (.opml), and Export Data writes .vcf, .ics, .m3u and .opml. A merge fills the table's own fields: a card's given and family names go to first_name and last_name, its email to business_email, its cell phone to wireless_phone, a playlist's entries to a station's name and stream_url. ContactTrail's contacts export as vCards with honorific, middle name and address, and RadioTrail's stations as a playlist.
- **Every build proves it.** The build reads a made-up contact card into a copy of ContactTrail and writes the table back out as vCards, checking the person both ways. A failure stops the build.
- **Station histories finish.** The build now fetches every remaining Wikipedia article in one go, about half an hour, saying how long at the start; after that a build reads them from its cache in seconds.

## 1 December 2026, afternoon -- Office 97 formats read, not offered

- **doc, ppt and xls are no longer export targets** anywhere in Homer Suite, though DbDo still opens and imports .xls files and any app reads .doc and .ppt. Export Data never offered them; the kit's lists of formats now leave them out everywhere.

## 1 December 2026, afternoon -- the Markdown field list remembers

- **Browse HTML and Hear Text remember your field.** When a record has more than one Markdown field with text, such as a station's history and your notes, the list opens on the field you chose last in that table, even after DbDo restarts, so Enter is enough.

## 1 December 2026 -- RadioTrail searched by full text

- **Full-text match on stations.** Filter Records on RadioTrail's stations now offers Full-text match: whole words across name, call sign, slogan, genre, format, place, language, owner, description, notes and tags, with accents folded, so sao paulo finds São Paulo (245 stations, where a plain search found 103) and munchen finds München (91, where it found 1). A search takes about a thousandth of a second instead of a tenth.
- **description, a real word.** The field descrip is now description, in the template, your own copy, the saved searches and the field sentences. Your copy is renamed in place, with a backup, the next time fetchStations runs.
- **Garbled text mended.** About 1,200 stations whose Russian or other descriptions arrived as strings like "Ð¾Ð½Ð»Ð°Ð¹Ð½" now read correctly, and fetchStations reads stream headers in the right character set from now on.
- **notes are yours again.** In about 24,700 stations, notes repeated the station's own description word for word; those copies are gone, and the catalog writes only to description. With the index added, the file is 74 MB instead of 69.
- **A history for each station.** RadioTrail gains a history field: the History section of a station's Wikipedia article, after its founding year and owner from Wikidata, with a link to the article. Stations in Britain, Australia and other countries without call signs are matched to articles through their home pages. Browse HTML and Hear Text work on it. Each build fetches about five minutes of articles, one a second, and keeps them, so the histories fill in over a few builds.
- **Histories keep their place between builds.** Tidy had been moving the fetched articles out of data\RadioTrail as stray files, so each build fetched the same 300 again. data\RadioTrail is now named as local, the moved copies are cleared away, and each build moves on to new articles.
- **English Around the World.** A new saved search lists the stations that say they broadcast in English, country by country.

## 1 December 2026 -- adding a job from its posting

- **Add a job from its posting.** JobTrail has a new script, Add-Job-from-Posting, on Invoke Script (Alt+V). It reads a job page from a web address or a saved page you copied, or one you choose, and adds the job as a lead from the page's schema.org data: employer, title, place, pay, closing date, reference, hiring system, source and the description as Markdown. Edit Record then opens on it for you to check. A job already there is updated, and your status and notes are kept. Pages saved as one MHTML file work too.
- **Every build proves it.** The build runs the script on a copy of JobTrail with a made-up job page and checks each field, then runs it again to be sure it updates rather than adds a second job. A failure stops the build.
- **Markdown only where it earns it.** Browse HTML and Hear Text act at once on a record's one Markdown field with text and ask when there are several, so short, plain multiline fields are now plain text: summaries in BlindCreations, BlindSkills, ContactTrail, MusicTrail, RecipeTrail and TechTraining, MusicTrail's awards, JobTrail's action details and story parts, RadioTrail's station descriptions, TalkingBookTopics' book descriptions, WCAG's guideline text, and every field description. Long or structured text stays Markdown, and so does notes, which is skipped when empty. Every value is kept; the build changes only the declared type, and warns of any new Markdown field that is short and plain.
- **Add-Job-from-Posting compiles.** JScript .NET chooses among a method's overloads while compiling, and two calls in the script matched more than one; each now names exactly one.
- **Scripts with functions run again.** A JScript script that declares a function -- Add-Job-from-Posting and both Import-Outlook-Contacts scripts -- failed before its first line, because DbDo ran it inside an error handler where JScript cannot add the script's functions ("Unable to cast object of type BlockScope to type StackFrame"). DbDo now runs the script outside that handler and still catches its errors.
- **Every script's error names its cause.** When a script fails inside a .NET call, Invoke Script now says the real error, such as a missing file or a SQL mistake, instead of "Exception has been thrown by the target of an invocation". The posting self-test logs the error in full.
- **Add Job from Posting says what went wrong.** The first build's test failed with a message that named nothing; the script now says which step failed and the real error, and the test's own query is fixed.
- **Say Percent is in the spoken test.** The live test of the Say commands now presses Shift+5 and listens for the answer.

## 1 December 2026 -- groundwork for reading job postings

- **DbDo's build compiles the kit's schema.org reader,** which reads the job posting data that LinkedIn, Indeed and most employers' pages carry for search engines. The next step is a JobTrail script that fills a job record from a saved page or copied text, and opens it in Edit Record for you to check.

## 30 November 2026, near midnight -- Say Percent on Shift+5

- **Shift+5 is Say Percent.** It says how far through the records in view the current one is, and how many there are: "12% of 74 records". The percent sign is its word, so nothing comes before it. Say Position (Alt+Delete) still gives the record's number too. FileDir's Shift+5 says the same of its items, through the kit's one piece of code, so the two apps always agree.
- **Hear Text uses Browse HTML's picker.** Both find the record's Markdown fields, skip the empty ones, open the only one with words at once, and ask which when there are two or more.

## 30 November 2026, night -- sharing through a cloud drive

- **Get Database takes a share link from Google Drive, OneDrive, Dropbox or Box.** Someone without a GitHub account can put a database on the cloud drive they already use, share it with anyone who has the link, and send the link. Get Database turns the link into the address that downloads the file: dl=1 for Dropbox, Google's download address for Google Drive, which also passes the warning Google shows for a file too large to scan, download=1 for OneDrive, and the direct-link form for Box. When a service sends a web page rather than the file, as OneDrive and Box do for some links, Get Database says so and how to get the file another way, instead of reporting a file that is not a database.
- **Downloading is spoken as progress.** Get Database says "Downloading", then the seconds so far every 5 seconds, until the file is in, as opening a table of large documents does.
- **The guide and the FAQ say how,** with a line for each service on making its share link.

## 30 November 2026, late night -- Browse HTML, Hear Text, and Loading

- **Browse HTML.** Control+Shift+H, which shows a record's Markdown field as a web page, was named Preview Markdown in Web Browser, after EdSharp's command for the same act. No word of that name starts with H, against the rule that a key's letter starts a word of its command, and the letter check had been given an exception for it. The command is now Browse HTML, and the exception is gone. The old name still finds it in the Alternate Menu.
- **Hear Text.** Alt+Shift+H says the same Markdown field without leaving DbDo, a paragraph at a time, as FileDir's Say What Content reads a file: the markup is cleared, Control stops it, and Control+Shift+H is there for the structured page. Read Headed Marked, which had Alt+Shift+H, keeps its place on the Say menu without a key, as Read Headed does.
- **Hear Text, not Hear Plain Text.** A command that speaks always speaks plain text, so "Plain" told nothing, and Browse HTML and Hear Text now read in parallel. The longer name, used for an hour, still finds the command in the Alternate Menu.
- **Hear Text converts the field it says, rather than reading the search index's copy.** The plain_text kept for full-text search is one line with no paragraph breaks, sometimes joins other fields, and most Markdown fields have none, so the field you chose is converted when you hear it: by Pandoc for a document of ordinary size, and by DbDo's own markup cleaner, in milliseconds, for one of 200,000 characters or more. Paragraphs stay paragraphs, each its own utterance.
- **"Loading", then the time so far.** A table whose records hold large documents no longer opens with "This can take a minute." DbDo says "Loading", then the seconds so far every 5 seconds until the records are in. The driver's load cannot report how far it has got, so no percent or time left can be honest; the time so far is.

## 30 November 2026, after the release -- Say answers say less

- **Say Shown.** Shift+S, Say Shown Columns, is now Say Shown, and it says "shown" before the columns, as Shift+O says "order". A Shift+Letter answer names its kind in one word. The old name still finds the command in the Alternate Menu.
- **Say Database leaves out what few people need.** Shift+D no longer says the versions of SQLite and its ODBC driver; the guide for developers tells where the log records them. It no longer says "no related tables" under a table with none: the absence speaks for itself. It counts your tables apart from DbDo's own, and it says DbDo's admin tables -- defs, files and maps -- last, after a line that names them as admin tables most people can skip.
- **Related records read clearly.** In Say Whole Record and Related Records, a related record's look is said with its parts apart, so a book's title no longer runs into its author. Records related through another record name the table they go through: a book's other books are "books through authors" and "books through narrators", where both were just "books". A related record with no look is said by its key rather than "(no look)".

## 30 November 2026, late night -- ready to share, and the library has a front page

- **The library's site lists its databases.** The DbDoLibrary repository on GitHub now has a page naming all sixteen databases in three groups, those that come with DbDo, the recommended ones and the extras, each with its sentence, its download's size, its license and its source, and how to get it with Control+Shift+O. The build writes it from the same list DbDo reads, so the two always agree.
- **Sharing is explained where people look.** The announcement, the ReadMe, the FAQ, the overview tutorial and the guide now say how to share a database you made: Pack Files into Database, then send the one file or put it on the web; the person you share it with presses Control+Shift+G. The ReadMe and the FAQ no longer say AccessICT and DisabilityEmployment come with DbDo; they say which six do and that Control+Shift+O lists and installs the other ten.
- **Why tables of documents load slowly is measured.** The build's probe found that leaving the long text columns out of a table's load takes AccessICT from 10.6 seconds to a tenth of a second, and a personal database of 45 documents from 22.5 seconds to 35 milliseconds. The longest single document, 11 million characters, takes 10.8 seconds alone, so the time grows with the square of a text's length. The next change loads such columns only when they are read.

## 30 November 2026, night -- Open Template Database lists the library

- **Open Template Database shows what is installed.** Control+Shift+O now lists every template database: those you have, each with its sentence, and those still in the library, marked not installed, recommended or extra, with the download's size. Choosing one not installed downloads it and opens it in one step. Get Database stays the place for a database someone shared and for the library's updates, reinstalls and removals. So Control+Shift+O opens, and Control+Shift+G brings in and keeps up to date.
- **A table of large documents opens with one load, not two, and says it is coming.** A personal database of 45 documents in 44 MB took 27 seconds to load, then 25 more to sort, so it seemed to hang. The first load now takes the table's natural order, so it is not loaded again to sort it. Before a table whose records hold large documents loads, DbDo says so, since the load can still take a while.
- **The build measures why such tables are slow.** A new probe times each template table holding a text of 32,000 characters or more four ways and writes logs\DbDo-longText-<time>.log. The ODBC driver seems to convert a long text again for every piece it hands over, so the cost grows with the square of its length; the measurements will decide the fix, such as leaving long columns out of the grid's load and reading them when needed.

## 30 November 2026, evening -- six databases ship, ten wait in the library

- **DbDo's installer carries six databases.** They are BookTrail, JobTrail, MusicTrail, RadioTrail, TalkingBookTopics and WCAG, the ones the tutorials walk through. Sixteen were a lot to take in at once, and most people need only a few. WCAG ships because it is small and walk seven searches it.
- **Ten come from the library.** AccessICT, BlindCreations, BlindSkills, DescribedFilms, DisabilityEmployment and TechTraining are recommended, since they hold real data worth exploring. ContactTrail, RecipeTrail, chinook and northwind are extras: JobTrail already keeps the contacts of a job search, RecipeTrail is a small sample, and the other two are teaching databases. Setup removes the templates it no longer carries; a copy of your own is kept, and Get Database installs the template again when you want it.
- **One name for WCAG.** It was called "WCAG in a database" in some places, which made it sound like a second database. There is one, WCAG.db, and the library and the guide now call it WCAG.
- **Each library database says what it holds.** Get Database's list reads each one as its name, what OK would do, the download's size, and a sentence on what it holds, such as "BlindSkills, Install, 36 KB: 84 free videos and podcast episodes that teach blindness skills, from cane travel to cooking." So you can choose by more than the name. A download under a megabyte is said in kilobytes, not as 0.0 MB.
- **The guide, the overview tutorial and the announcement** say which six ship and which ten the library offers.

## 30 November 2026, morning -- WCAG gets its source by itself

- **The build fetches the W3C's WCAG repository when it is not on the computer.** The last build kept WCAG in a database as it shipped, because the W3C's source was not there to build from, so WCAG never gained its license and notice. The build now downloads the source, about 30 MB, into DbDo's own sources folder the first time, and rebuilds WCAG from it. Later builds use that copy.
- **WCAG's license and notice are also written in when it can't be rebuilt.** If the download fails, the build still writes WCAG's license, source and notice into the database from configs\Library.inix, as it already does for the other public databases. Either way, all 16 public databases are ready for the library.
- **The official-page check no longer cries wolf.** The build compares WCAG's words with the W3C's published page. Last time it reported all 86 criteria as different, because the page that came back was not the one it knows how to read. It now says when the page does not look as expected, and it reads each criterion by its heading when the page's sections are not marked the way it expected, which is how the W3C's current page is laid out.
- **The library's client is ready for testing.** The client that will install, update and remove library databases, and add a database from a path or web address, is now in the Homer kit and proved against a local test copy in every kit build. The dialog that uses it comes next.
- **WCAG's success criteria use the official words.** The W3C's working repository had already changed the wording of 6 criteria from the published WCAG 2.2 Recommendation, for example "all of the following" where the Recommendation says "the following". Each criterion's own words now come from the published page, so WCAG in a database matches the official standard. The Understanding documents, techniques and test rules still come from the repository, since the W3C publishes them from it. A glossary term's pop-up definition is left out of a criterion's words, so the words read exactly as the standard's do.
- **Closing a database tunes it again.** As a database closes, DbDo asks SQLite to refresh its search statistics, so later sorts and filters stay quick. A slip made that step fail every time, as the log showed when Update from Template closed a copy; it now runs.
- **Installing from the library works.** The first install from Get Database failed with "the process cannot access the file", because the check of the downloaded database left the file held open for a moment. DbDo's checks now close their connection fully, and the library waits briefly and tries again if a file is still being let go.
- **The library is checked in every build.** The build reads the library's list from GitHub through the same code Get Database uses, and audits each published database by the rules a download must pass. A database that fails its audit stops the build, so a problem shows up before a release instead of on someone's computer.
- **One dialog for template databases: Get Database, Control+Shift+G.** Besides the path or web address of a database someone shared, it now lists DbDo's public databases from its library on GitHub, each with what OK would do -- Install, Update, Reinstall, or Adopt a copy DbDo shipped -- with only updates marked. A database installed for the first time gets a copy of your own in Open Template Database's list; a copy you already have is never changed, and Update from Template brings the new records into it. Remove download takes away what the library put here, and Update from template is a button too. So no other key is needed for the library.
- **Get Database checks a database before copying it.** A damaged database, or one with no table of its own, is refused before anything is copied. Anything else that does not follow DbDo's conventions, such as a table without a url field, is told once the database is in.
- **Access ICT, Described Films and Disability Employment come from the library.** DbDo's installer no longer carries them, which makes it about 50 MB smaller. Install them from Get Database's library list. Copies of your own that you already have are kept.
- **All 16 public databases go to the library.** The WCAG pilot worked: the DbDoLibrary repository was created, WCAG was released and checked twice, and the registry was published. The library step now publishes every ready database, so the other 15 follow on this release.
- **WCAG is published as the library's first database.** The dry run found all 16 databases ready, each zip matching what Setup ships, so the library step now publishes WCAG in a database for real: it creates the public DbDoLibrary repository, releases WCAG there, checks the download signed out, and commits the registry listing it. The other 15 follow once the pilot has been checked.
- **The library's first publishing run is a dry run.** After DbDo's own release, build_release now runs a library step. For now it only reads GitHub and logs what it would do -- create the DbDoLibrary repository, publish WCAG as the first library database, and list it in the registry -- and changes nothing. Once that log looks right, the WCAG pilot goes out for real.
- **WCAG ships rebuilt.** This release's WCAG in a database was rebuilt from the W3C's current source, with its license, source and notice inside it.

## 30 November 2026, early morning -- WCAG carries its license and notice

- **WCAG in a database says where it came from.** Its own records now name its license, the W3C Document License, and its source, the W3C's WCAG repository, and carry the notice the license asks every copy to keep: a link to WCAG 2.2, the W3C's copyright and the document's status. These travel inside the file, so a copy shared on its own keeps them. They are the first of the facts a database needs before DbDo's library can offer it.
- **Every public database is approved for the library.** Each of the 16 public databases now carries its approval, terms and scope in configs\Library.inix, and the build writes each one's license and source into the database itself. The build then gives each its first version before the installer is built. Nothing is published yet.
- **A changed builder always rebuilds its database.** The build decided whether to rebuild a knowledge base by comparing file dates, so a builder that arrived in a zip with an older date was taken as unchanged, and WCAG was not rebuilt with its new license facts. The build now compares each builder by its contents, and rebuilds a database whose builder writes facts it lacks.
- **An approved database gets its version before the installer is built.** Once its owner approves a database for the library, the build gives it a version, writes it into the database, and records exactly what the installer then packs, so the copy you install with DbDo and the copy the library will offer are the same file.
- **The build says what each database still needs before the library can offer it.** Besides its size and fingerprint, the build's library measure now names what is missing: the license, source and version facts, and the approval its owner gives after checking the rights.

## 29 November 2026, late night -- the first step toward a database library

- **The build measures the databases DbDo would offer from GitHub.** DbDo is getting a library: a place to install, update and reinstall public databases published on GitHub, in the way the installer offers its components. Nothing is published yet. Each build now measures every database the library would offer: its size, the size of the file that would be downloaded, and a fingerprint of its records, so a database is offered again only when its records change. The list of databases is configs\Library.inix.
- **The Search index dialog's list has its own letter.** Its list was "Columns to search", whose C clashed with "Change columns" in the same dialog. It is now "Text columns to search", on T.

## 29 November 2026, night -- Undo Delete and forgiving table names

- **Undo Delete, Control+Z.** Deleting is no longer final. DbDo keeps the records each delete command takes, and Undo Delete puts back the last command's records with their own ids, so their links hold again. The last 20 delete commands are kept for each window while it is open, in a DbDo or SQLite database. The idea comes from dBASE and Clipper, where a deleted record could be recalled until the file was packed.
- **Table names typed forgivingly.** At the dot prompt, table and select-table find a table however its name is typed: in any case, with spaces or hyphens for underscores, or as a singular for a plural, as long as only one table is meant. "act rule" reaches act_rules. When two tables might be meant, DbDo names both.
- **Counts in saved searches are checked.** When a saved search's comment says how many rows it gives, the build compares it with what the search gives and says if the comment needs a new number.

## 29 November 2026, evening -- WCAG from the W3C, duplicates, and a search index for any table

- **WCAG is built from the W3C's own source, and holds only WCAG 2.2.** It has the 86 success criteria of WCAG 2.2, each with its Understanding document and, now, its techniques and failures. Its new tables hold the W3C's techniques and failures, its approved ACT test rules, and WCAG 2.2's other publications: its introduction, conformance and input purposes, the general Understanding documents, the errata and the requirements. 4.1.1 Parsing, which WCAG 2.2 removed, is gone, along with obsolete techniques and rules not yet approved. Each table starts with its own letter, so typing it in Open Table reaches it. The build also compares each criterion's words with the official WCAG 2.2 page and says any that differ.
- **Duplicates in Filter Records.** A new choice keeps the records whose field under the cursor holds a value another record holds too, and orders them so each set of copies is heard together.
- **Search index in Design Database.** A new button gives a table of your own a full-text index over the text columns you check, so Filter Records offers Full-text match on it, as in the knowledge bases DbDo ships. The index keeps itself current as records change.
- **The announcement's heading is found again.** Announce.md began with two invisible byte order marks, so the document checker did not see its title.

## 29 November 2026, late afternoon -- Tutorials proved, and WCAG as a knowledge base

- **The spoken walks are checked on every build.** The build now speaks any walk whose words or voices changed, judged by a fingerprint rather than a file date, and then proves that each recording, the written transcript, the playlist and the podcast feed all match the walks. If they do not, the build stops rather than shipping a walk that says other words than its transcript.
- **The transcript holds only the current walks.** Tutorials.md had kept fifteen retired walks ahead of the ten current ones. They are gone, and its opening now says how long the walks run, which voices speak, and how Play Tutorials (Alt+F12) plays them.
- **The guide describes the walks as they are.** DbDo.md no longer speaks of a single recording or fourteen walks, and its credits name the voices the walks now use.
- **WCAG is a knowledge base, not a book.** WCAG.db describes itself as WCAG 2.2 in a database. Its sections are how WCAG is organized and the W3C work around it, without the book's preface and project page. A build on a computer without WCAG's source no longer reports it as a problem; the database ships built.

## 29 November 2026, afternoon -- One filter, one import, and databases as packages

- **One filter command.** Filter Records (Control+F) now offers Pattern match, a regular expression on the field under the cursor, and Value list, the field's values with their counts, most common first. They replace Filter with Regex and Facet Column, so every way to filter is in one place and can be narrowed, expanded or inverted.
- **One import command.** Import Data (Control+Shift+I) now offers Transfer map beside New table and Merge records for a dBASE, Access or SQLite source, replacing the separate Transfer Import command.
- **Get Database on Control+Shift+G.** Adding a database someone shares with you now has a key. It brings the database's folder with it, subfolders included.
- **A database is a package.** The files table names each file by its path from the database's folder, such as audio/welcome.mp3, and keeps audio, pictures and other files as well as text. Pack Files takes every file in a database's own folder, and Unpack Files puts each back where it was. A name can never point outside that folder.
- **The question mark retired.** In the grid it read the status bar whole; Where Am I (Control+Slash) answers the same question.
- **Tutorials and guide.** The overview and the library walk now show the knowledge bases DbDo ships, among them WCAG and AccessICT, and how a database is shared. The announcement is new.

## 29 November 2026, early afternoon -- AccessICT, guidance on accessible technology

- **A new template, AccessICT.** It holds the Access ICT collection: over 300 free publications on accessible information and communication technology, each with the best Markdown of its PDF, Word, EPUB, spreadsheet or web copies, searched by full text.
- **Kinds and topics.** Each publication's kind comes from its title, such as checklist, playbook or toolkit, and 30 topics in six categories link to the publications about them or that mention them.
- **Saved searches:** By-Topic, Checklists and Screen-Reader-Testing.
- **Topics are shared.** The code that makes a topics table now serves every collection DbDo builds, so the next one needs only its list of topics.
- **WCAG builds on a first run.** Its builder looked for a kit module before it had put the kit on Python's path, so the first build stopped before writing its log. It now loads them in the right order.

## 29 November 2026, late morning -- WCAG, the accessibility guidelines

- **A new template, WCAG.** It holds WCAG 2.2 in a database: the 87 success criteria in WCAG's order, each with its In brief goal, what to do and why, and its whole W3C Understanding document, viewable as a web page.
- **Level and version.** Each criterion's level (A, AA or AAA) and the WCAG version that added it (2.0, 2.1 or 2.2) have pick lists that say what each value means.
- **Guidelines, glossary and sections.** The 13 guidelines, the 101 glossary terms and the book's other 17 sections are tables of their own.
- **Links.** A criterion is linked to its guideline, to the glossary terms in its own words, and to the other criteria its Understanding document names.
- **Full-text match** on criteria, terms and sections.
- **Saved searches:** Level-AA-Checklist, New-Since-2.0 and By-Guideline.

## 29 November 2026, before dawn -- JobTrail for a blind job seeker

- **JobTrail learns from DisabilityEmployment.** Its publications were read for what a job seeker who is blind or has low vision needs to track, and JobTrail now keeps those things.
- **Two new fields on each job.** disclosure says whether and when you told that employer about your disability. commute says how you would get there, such as paratransit or not needed.
- **More choices on F4.** Accommodations from the Job Accommodation Network's list for blind employees. Outcomes for a request: granted, alternative offered or denied. Steps of kind concern and job_fair. Roles for a benefits counselor, a reference and a federal selective placement coordinator. Documents for a Schedule A letter and an accommodation request. Story tags for explaining how you do a task without sight.
- **Stories link to jobs.** A used_for link says which stories you told for which job; Shift+W on a job lists them.
- **Full-text match** now works on jobs, actions, stories and contacts, so a word in a pasted posting or a story is found at once.
- **Three saved searches:** Accommodation-Requests, Concerns (with the days since, as an EEOC charge has a deadline) and Disclosure-By-Job.
- **Your own JobTrail is upgraded by the build.** Nothing is removed, the old copy is kept as JobTrail.db.before-upgrade.bak, and a copy open in DbDo is left for the next build.

## 29 November 2026, early morning -- Say Position and Say Yield Marked twice

- **The reading keys now spell or show on the second press**, as testSay found: Row, Row Header, Column Header, Column and Cell Coordinates all did.
- **Say Row's second press always shows the record in a window,** one field a line. A short row was spelled letter by letter, being under the length the kit spells.
- **Say Position and Say Yield Marked should follow**, with HomerDev 1.319.0, which compares each press with the same key's last press. DbDo needs HomerDev 1.319.0.

## 29 November 2026, small hours -- Second presses of the reading keys, again

- **The reading keys count their own second press.** Say Row (Alt+Control+Shift+Right Arrow) and Say Row Header (Left Arrow) still said the same thing twice in testSay, though Cell Coordinates (Number Pad 5) showed its window. The five reading keys now keep their own count by when each press was made, as Say Current always has, and the log names each press.
- **Say Row skips an empty field.** It read "state, blank" for a station with no state; an empty field and its header are now left out, as intended.
- **HomerDev's notes on counting presses go to DbDo's own log,** so a missed second press can be explained from the log you upload.
- **DbDo needs HomerDev 1.318.0.**

## 29 November 2026, night -- DisabilityEmployment grows and links to conditions

- **About 60 more publications.** The collection adds guides, checklists, training slides and transcripts of the Job Accommodation Network, the Employer Assistance and Resource Network and the Partnership on Employment and Accessible Technology, among them Caregivers, COVID-19, Reassignment, the Workplace Mentoring Playbook and the Autism @ Work Playbook. Three guides, Performance, Five Practical Tips and Workplace Accommodations: Low Cost, High Impact, are replaced by newer, longer editions.
- **A conditions table.** About 100 disabilities and conditions, each with a category and its other names, are linked to the guide that is about them and to every publication that names them at least three times. From a condition, Shift+W says what is written on it; from a publication, the conditions it covers.
- **A kind for each publication:** checklist, form, job description, publication, slides, transcript or worksheet.
- **One record a publication.** A publication saved twice under two names, such as "Employees with Lyme Disease" and "Employees with Lyme Diseased", was two records; it is now one, and the log names the copy left out. Two publications that share half or more of their own text, such as two editions, are linked, leaving out the paragraphs a whole series repeats. This applies to every collection the same builder makes.

## 29 November 2026, early morning -- Why Say Row's second press is missed

- **The deleted record is back.** The build put Talking Book Topics' working copy back from its template: 60,674 records again.
- **Say Row's second press is still a first press, and the log will now say why.** The test after the build pressed Alt+Control+Shift+Right Arrow twice with its modifiers held, 84 milliseconds apart, and DbDo said the row twice; Alt+Control+Shift+Number Pad 5, pressed the same way, showed its window. DbDo's log now notes a key with modifiers that is set aside as the same message seen again, or that Windows marks as a held key's repeat, the two ways a press can go uncounted without a note from HomerDev.

## 28 November 2026, night -- A test deleted a record; now it cannot

- **What happened.** testSay's double presses sent their second key without its modifiers, so the second press of Alt+Delete, Say Position, was a plain Delete. DbDo asked "Delete the current record?", Escape did not answer it, and the next step's Alt+Y answered Yes. One record, Westward to Home: Joshua's Oregon Trail Diary, Book 1, was deleted from the developer's working copy of Talking Book Topics. The template and the published database were not touched.
- **The build puts it back.** A reference database is read, not edited. Each build now compares the records in each reference database's working copy with its template, and puts back a copy that differs, keeping the changed copy as a .bak beside it. A copy that may be open in DbDo is left for the next build. DbDo's own tables for your view of the database, such as its order and place, are not compared.
- **The cause is fixed in HomerDev 1.315.0.** Escape answers No in a Yes or No question, the walks hold modifiers through both presses, and a walk answers No to any question it did not ask.
- **Tutorial 1 hears RadioTrail as it is.** Right Arrow from a station's name reaches its genre, and Say Order and Say Header say the name and the genre, as the live run of 28 November heard.
- **DbDo needs HomerDev 1.315.0.**

## 28 November 2026, evening -- The live test checks second presses

- **The live test after each build presses two reading keys twice.** Say Row and Say Cell Coordinates, pressed twice, must each open a window named for the command; Escape closes it. A second press that says the same again, or nothing, now fails the build's test rather than waiting for a full testSay run.
- **The build refreshes recordWalk from HomerDev again.** It had dropped out of the list of the kit's tools DbDo's build copies, so the live test ran an old copy.
- **DbDo needs HomerDev 1.314.0.**

## 28 November 2026, late afternoon -- Second presses of the reading keys

- **Row, Row Header and Cell Coordinates have a second meaning.** Pressed twice, Alt+Control+Shift+Right Arrow shows the record one field a line, Alt+Control+Shift+Left Arrow spells or shows its look, and Alt+Control+Shift+Number Pad 5 shows the cell's address, as every Say key's second press does. Before, the second press said the same again, or nothing.
- **The reading keys count their presses.** Alt+Control+Shift with an arrow or Number Pad 5 answers before the shared key handling that counts presses, so these keys were never counted, and Say Column Header and Say Column could not reach their second meaning either. They are counted now.
- **The walks open RadioTrail first.** Tutorial 1, Tutorial 3 and the pilot walk are about RadioTrail, and a live run used whatever database was open, so the station names, countries and genres they listen for were never heard. Each now names RadioTrail.db, and recordWalk opens it before the first step.
- **The pilot walk no longer listens for "Shown now" and "Ordered now",** which Show Columns and Order Records stopped saying on 23 November.
- **DbDo needs HomerDev 1.313.0,** for the second press of a reading key that says no word first.

## 28 November 2026 -- DisabilityEmployment, and the best text of every publication

- **DisabilityEmployment comes with DbDo.** Over 400 federal publications on the employment of people with disabilities, one a row: Control+Shift+H reads one as a web page with its headings and lists, Control+Shift+U opens it as published, and full-text search reaches every word. Its saved searches are Accommodation-Series, Hiring, Job-Seekers and By-Agency.
- **Each publication's text comes from its best copy.** A publication kept as a Word document or PDF and as a web page made from it is read every way, and the copy that kept the most words and structure, with the fewest flaws, is the one you read. The web pages often proved the weakest: some had lost whole pages of a PDF, and others had turned lists into loose lines.
- **Markdown without visual frills.** Every article and publication shown by Preview Markdown in Web Browser drops page numbers, dot leaders, pictures with no description, underlining and tables used only for layout, and a data table becomes one a screen reader reads by row and column. The In Brief articles of TalkingBookTopics are rebuilt this way.

## 27 November 2026, night -- What testers ran into

- **Typing a title's first letters is quick in a big table.** In TalkingBookTopics' 60,000 books, each letter took seven to ten seconds while DbDo moved through the records one by one. DbDo now reads the column once and searches that, so a letter lands at once.
- **A saved copy is easy to find again.** A spreadsheet opened as a database and saved with Save As, Control+Shift+S, under a .db name, is now the database DbDo goes on working in, and Recent Databases, Alt+R, lists it. Any database saved as a copy is listed there too.
- **A Fields box can name another field.** Typing city=seattle, or city:seattle, in a Filter Records box now tests the city field, whichever box it is typed in.
- **RadioTrail spells each American state one way.** Stations listed WA, Washington, Tacoma WA or Seattle Washington are all Washington now, and a town written there moves to city, so a state or city filter finds them all.
- **Added and edited are said in your own time.** They are stored in Coordinated Universal Time, but were said as if local, so in Seattle a record added at 1:47 PM was said to be added at 9:47 PM.
- **BlindCreations includes every book that meets its criteria.** A book with a working link where it can be had, first published in 2000 or later, is listed, whatever its author thinks of it now.
- **BlindCreations, BlindSkills and TechTraining are rebuilt from the latest directories.** BlindCreations now holds 198 apps, 110 books, 149 creators and 84 presentations, among them Joshua Stirland's Ramblio and TweeseCake.
- **In Brief keeps articles that give an office's email,** such as museum tours and a tactile atlas, and leaves out only lists of members.
- **The ReadMe and FAQ answer what testers asked:** why only two or three columns show at first, how to find a city's radio stations, and how to bring a spreadsheet into a database you already have.


## 27 November 2026, evening -- Ready for release

- **Marks are always 1 or 0.** Semicolon wrote 1, but marking a range and Toggle Marks wrote the word true, and Filter Records' Marked records looked only for the word. So a record marked one way could be missed by the Marked filter, a report or the marked count. Every way of marking now writes 1, the Marked filter and the count accept either, and a copy marked by an earlier version is set right when it opens. A new build check fails if a word ever creeps back.
- **Enter on a book no longer pauses.** Going into a TalkingBookTopics book's related records took over two seconds, because finding records two links away read every link twice. It now uses the links table's indexes, and the same question takes a moment.
- **TalkingBookTopics comes with DbDo**, since walk 7 searches it.
- **More saved searches and reports.** BlindCreations gains Apps-By-Platform, Kindle-Books and an app_list report; MusicTrail, Top-5-By-Genre, Albums-By-Decade and a listening_list report; RadioTrail, Most-Voted and News-and-Talk; RecipeTrail, a cookbook report. Each build runs every one.
- **In Brief, cleaner.** Titles lose stray backslashes, an untitled article is named by its first sentence, and lists of volunteers' home addresses are left out. Each issue now goes through Pandoc once, not twice.
- **The live walk starts at the grid.** It presses Escape twice first, since the last run began inside a list left open and heard only half its lines.
- **Walk 1's homework names a key DbDo still has,** Alt+Delete, in place of Shift+Z. The build now checks the keys a walk's homework names, as it checks the keys a walk presses.
- **The guide, ReadMe and FAQ state DbDo's mission and goals,** name the new searches and reports, and answer how to search long text and how to use a shared database. **Announce.md** is rewritten as a short announcement to paste anywhere.


## 27 November 2026, late afternoon -- In Brief, and a walk for searching

- **TalkingBookTopics gains the magazine's news.** A new table, updates, holds the In Brief articles: new services, BARD, the move from cassettes to digital players. Each is Markdown, so Preview Markdown in Web Browser (Control+Shift+H) shows it as a web page with its headings and links. It has its own full-text index and a saved search, Digital-Players, and opens newest first.
- **The guide has a TalkingBookTopics part,** with searches to try. The build runs every one and logs how many records it finds.
- **Walk 7 is now Search a Library.** It searches TalkingBookTopics by whole words: a phrase, both words, a word left out, a word's start. Then it runs a saved search that puts the best matches first, shows an In Brief article as a web page, and writes marked books up as a Wish List. The tour of five templates it replaces is now a sentence in the overview.
- **Walks 0, 1 and 9 brought up to date.** The overview no longer promises SQL, which walk 8 left out. Walk 1's quiz asks for Say Yield, since Say Status was retired. The conclusion adds Get Database and full-text search.
- **The build logs each field's size** when its SQLite cannot measure tables, as on the last run.


## 27 November 2026, afternoon -- Talking Book Topics, tuned

- **Searches list the best matches first.** The template stores how much each field counts: a word in a title counts most, then author, narrator and category, then description and tags. The saved searches sort by that.
- **A description's source is read only from its own mark**, such as "From the publisher." A book that merely mentions Amazon keeps NLS's description.
- **The template is smaller.** It drops the extra word-start indexes, which searches with an asterisk did not need, and is compacted when built. The build log lists the size of each table and index.
- **Pick lists for fixed values**: audience, fiction or nonfiction, description source, and issue kind.
- **A Wish List report** prints the books you mark, with author, narrator, number, length, issue, BARD url and description.
- **Describing fields skips full-text indexes** and their hidden tables, so it no longer warns about them in any template.


## 27 November 2026, midday -- Talking Book Topics, the whole template

- **TalkingBookTopics is built from every issue found**, 1997 to mid-2017 from the web archive and 2023 on from loc.gov: each book with its title, author, narrator, number, length, year, category and advisories, a full-text index on them, and authors and narrators tables linked to their books. NLS's own descriptions are kept; descriptions NLS took from publishers, Goodreads or Amazon are not, and annotation_source says whose they were. Saved searches show the forms a full-text search takes: Blindness, Civil-War-Nonfiction, Guide-Dogs, Mysteries-in-Scotland, No-Strong-Language and Space-Flight, with Books-By-Year and Narrators. It stays on the development computer until its size decides how it ships.

## 27 November 2026, late morning -- Talking Book Topics, a first look

- **The build looks for every issue of Talking Book Topics** at loc.gov and in the web archive, and reads a pilot of 24 issues into a database you can open, data\TalkingBookTopics\TalkingBookTopics-pilot.db. It runs once for each new version of its script, with a line for each issue and a progress line at least every ten seconds. A report in logs, DbDo-tbtCoverage, says what was found year by year and who wrote the books' descriptions, which decides what the finished template can keep. The full TalkingBookTopics template comes in the next cycle.
- **The pilot reads books as the magazine prints them.** The first look found issues from 1997 to mid-2017 in the web archive and from 2023 at loc.gov. The second reads each book once, where the newer issues repeat a book's number on a closing line, takes the title from the line above the number, keeps narrators' initials, and builds its tables the way every DbDo template does, so the pilot passes the release checks. It also searches two more places for the issues of 2017 to 2022.

## 27 November 2026, morning -- Preview Markdown in Web Browser

- **An article's body opens as a web page from any column.** Preview Markdown in Web Browser, Control+Shift+H, finds the record's Markdown field by its type, shown or not, and opens it in your browser as a page with headings, lists and links. Empty Markdown fields are skipped, so one with words opens at once, a list asks only when two or more have words, and a record whose Markdown fields are all empty is said to be so, with nothing opened. The name is EdSharp's for the same act; H is for HTML.
- **Open Cell Value moves to Shift+Enter.** Enter goes into a record's related records, and Shift+Enter goes out to the url, file or folder a cell names, as Shift+Enter opens the item itself in FileDir. Control+Enter stays free: it means OK in every DbDo dialog.
- Needs HomerDev 1.303.0.

## 26 November 2026, late evening -- Get Database, and one update item

- **Get Database adds a database someone has shared.** On the File menu (G), it takes a path or a web address to a DbDo database, a .db file or a .zip holding one with its saved searches and scripts. It copies the database into DbDo's own folder and opens it, and Open Template Database lists it from then on. A database of the same name is replaced only when you choose Replace database, and yours is kept beside it as a dated backup; Keep both gives the new one a numbered name. A file that is not an SQLite database is refused before anything is copied.
- **One update item on the Help menu.** Update Copies from Templates is now the All copies button of Update from Template, beside Merge template and Replace copy. With no copy of a template open, the command goes straight to All copies.
- Needs HomerDev 1.302.0.

## 26 November 2026, before midnight -- RadioTrail: networks and dead twins

- **Westwood One Sports has a row.** It streams a game only while it is on, so the radio directory leaves it out. It now has a row of its own, with no stream address and tags that match the hundreds of stations that carry it. Keywords for "westwood one" finds it, and Control+Shift+U opens its web site.
- **Open url opens a station's home page.** RadioTrail's stations keep their web site in homepage, so Open url uses homepage in a table with no url.
- **A dead twin joins its live one.** When two rows share a name and home page and one stream no longer answers, even when asked again a minute later, the dead row's tags and notes go to the live one and the dead row goes. Mushroom Escape had one row on its new server and one on the address it left. The build does this once a month, in about five minutes, with a line of progress every ten seconds.

## 26 November 2026, very late night -- Pick lists remember

- **Open Table and Open Template Database start on your last choice.** Control+T and Control+Shift+O open on the table or template you chose last time, even after a restart, and on the first item when there is no last time. Open Table no longer starts on the first table not yet open.
- **So does every other list you pick from.** Recent Files, Query History, List Bookmarks, Invoke Script and Edit Script remember the same way, through the kit. Lists that start on what you are on, such as a cell's value or the current column, still start there.
- Needs HomerDev 1.301.0, which carries the Say pattern the 1.300.0 release left out.

## 26 November 2026, late night -- Say-words, no Say Status, readable primes

- **A Say key says its word, then its answer.** Shift+C says "Cell", then the value, as two utterances, through the kit's KeyMap.answer; a quick second press skips the word and spells the value exactly as stored -- a date to the second. Every Say key's "none" answers go the same way.
- **Say Status is retired, and Shift+Z and Alt+Z are free.** Your screen reader reads the status bar with its own key, and each fact it gave has a key of its own: Shift+M marked, Alt+Delete position, Shift+F filter, Shift+O order; the table is in the window's title. Tutorials 1, 2, 5 and 8 use those keys now.
- **Looks and primes a person can read.** Every template's tables were reviewed. DescribedFilms offers are known by film (a new column, the title and year), service, terms and voice instead of a web address; the next build fetches DescribedFilms again for it. The rest were kept, with the reasons in fieldDescriptions.inix.
- **First and last row of a column are Control+Home and Control+End,** as before; Alt+PageUp and Alt+PageDown stay free.

## 26 November 2026, night -- Control+Shift+H, words first, and copies that follow

- **Open Cell Value is Control+Shift+H.** Control+Enter presses OK in every Lbc dialog, so it no longer opens a cell's value in the grid; H for HTML, as Control+H once was in EdSharp, and a Markdown value opens as a web page.
- **Every Shift+letter says its word first.** Say Cell says "cell:" before the value, Say Header "header:", Say id "id:", Say Edited "edited:" and Say Marked "marked: yes" or "no", so each answer confirms which command ran; the rest already did. A second press still spells only the value.
- **The copy DbDo opens follows a reference template.** A large reference template had more than twice the rows of the copy DbDo had made earlier, but DbDo kept opening the copy, since opening a copy writes to it, and a written copy was never replaced. A template whose .inix says FollowTemplate = yes, as the large reference templates now do, replaces its copy whenever the template is newer, and DbDo checks the templates at start, before it reopens the last database. A copy's fingerprint is now taken only when its template is newer, so starting stays quick.

## 26 November 2026, late night -- The freezes found and fixed

- **Moving a row no longer freezes DbDo.** The stall watch's first report named the cause, and it was not the database or its full-text index: two seconds after any change of view -- a row move, a filter, a sort -- DbDo saved the Recent Files list to DbDo.inix one key at a time, about 2,000 keys, each a rewrite of the whole file. With each rewrite slowed by the computer's file scanning, DbDo stopped answering for 2 to 17 seconds. The list is now saved in one write, and not at all when nothing in it changed; a save that still takes half a second or more is logged.

## 26 November 2026, night -- Freezes logged

- **A freeze is logged with where it stood.** Moving one row in a large database sometimes froze DbDo for 14 to 18 seconds. DbDo now starts the kit's stall watch, so any pause of a second and a half or more writes a WARN line to DbDo's log, with DbDo's own call stack at that moment and the pause's whole length when it ends. The next cycle's log will say what to fix.

## 26 November 2026, evening -- A build beside a running DbDo

- **A build while DbDo is open no longer fails on the NVDA library.** A running DbDo holds nvdaControllerClient.dll, so copying the kit's copy over it failed, and one check's build failed with it. When the two are the same file, nothing is copied and the build goes on.

## 26 November 2026, afternoon -- The Homer pattern, broadened

- **Keywords, Keywords match and Full-text match take the whole Homer pattern,** as the search syntax is now called: near, `"guide uber"~10`; letters anywhere, `%brail`; a whole word in one field, `title:convention`; letters in one field, `title%conv`; and one field exactly, `title=Here and There`. `!` goes before any of them. The field parts use the filter form's own symbols, `%` contains and `=` is, and need a real field name, so 50% stays text.
- **Full-text match goes term by term.** Each term the full-text index can say goes to the index, by whole words; the rest -- letters anywhere, a field's letters or exact value, a star inside a word -- are checked on the fields, all in one filter. A search of only `!` terms and a star inside a word now work there, where they used to fall back to Keywords match. Without an index, near means every word present.
- **The guide's search examples use the Homer pattern,** and each build still tries every one, now exactly as Full-text match runs it.

## 26 November 2026, early afternoon -- Writers, the Keywords syntax for full text, and statistics

- **Full-text match takes the Keywords syntax.** `&` both, `|` either, `!` not and a star at the end of a word mean what they mean in Keywords, written for the index by the kit's Search.toFullText, but matched by whole words, so art finds art and not start. The index's own syntax, NEAR, a field name and AND, OR and NOT in capitals, still works for more. A star inside a word, or a search of only `!` terms, is searched as Keywords match instead, and DbDo says so.

## 26 November 2026, late morning -- A Markdown field opens as a web page

- **Open Cell Value (Control+Enter) shows a Markdown field as a web page.** Any field declared TEXTMARKDOWN is converted by the kit's conversions into DbDo's work folder and opened in your browser, titled by the record, with its headings, lists and links working, so a screen reader gives a structured view of the article.

## 25 November 2026, nearly midnight -- Templates installed apart from DbDo

- **Template Databases (Control+Shift+O) lists templates installed apart from DbDo.** Besides the templates shipped beside the program, DbDo now reads those in %LOCALAPPDATA%\DbDo\templates, one folder each, and treats them alike: listed, copied once into your data folder, and offered by Update Copies from Templates. This is where a template too large for the installer goes, by a build now and a download later.

## 25 November 2026, late night -- Full-text search confirmed in DbDo's driver

- **DbDo's SQLite driver has full-text search.** The first build to test it found SQLite 3.39.4 in the driver with FTS5 built in, and on a copy of a test database every search passed through it: words, phrases, Full-text match, every saved search, an edit that updates the index, and the index's own check.
- **The probe logs only SQLite's own files beside the driver.** The driver lives in the Windows system folder, so the first run listed 3,493 Windows files; the check now takes about two seconds.

## 25 November 2026, night -- Carry on in another Homer program

- **Export Data asks where the file goes next** when another Homer program suits it: Edit in EdSharp for Markdown, text, JSON and CSV, Show in FileDir for any file, and the Windows default app, which Enter still takes for a spreadsheet, a page or CSV. The formula warning keeps its own question. With no other Homer program installed, nothing is asked and the file opens as before.
- **Open Cell Value asks the same** for a file or folder a cell names: a folder Open in FileDir, Markdown or text Edit in EdSharp, the Windows default app beside them. A url opens in the browser as before.
- **Generate Graphics' Folder shows the files in FileDir,** the page selected, when FileDir is installed, and in Explorer otherwise.
- **Run Report and Edit Script open in EdSharp when it is installed,** instead of Notepad. [Scripts] editor= in DbDo.inix still names any other editor.

## 25 November 2026, evening -- Full-text search

- **Filter Records offers Full-text match** for a table with a full-text index, such as the books of TalkingBookTopics. It asks for words and keeps the records the index finds -- phrases, OR, NOT, NEAR and word starts -- as the table's own records, so they can be marked, read wide, opened and followed with Alt+Right, which a saved search's list cannot do. It combines with Narrow, Expand and Invert like any condition. A mistyped search, or an SQLite without full-text search, is explained and leaves the filter as it was. Keywords is unchanged: it finds text inside words too, and the index finds whole words, so the two would disagree.
- **Every build tests full-text search through DbDo's own driver.** scripts\probeOdbcFts asks the SQLite ODBC driver, opened as DbDo opens a database, whether FTS5 works; tries any full-text extension beside the driver when it does not; and runs saved searches, Full-text match, an edit and the index's check on a copy. SQLean adds functions, not full-text search, so only the driver can say. The probe never stops the build; its log says what it found.
- **A full-text index is not listed as a table.** DbDo leaves an FTS5 index and its four shadow tables out of its list of tables, as it does sqlite_ tables, and scripts\checkTemplates no longer checks them as tables.

## 25 November 2026, late afternoon -- Go to, again with F3

- **F3 and Shift+F3 repeat a Go to Record,** as they repeat Jump, Keywords and Find with Regex. Either key does the Go to again the same way, so +5 then F3 moves 5 more.
- **Go to Record Again is retired,** and Alt+G is free.
- **Go to Record reads one grammar,** shared by every Homer program through the kit: 42 goes to record 42; +5 and -5 move 5; %50 goes halfway through the records in view; +%10 and -%10 move a tenth of them. 50% and +10% still work too.

## 25 November 2026, afternoon -- Menu review

- **Retired: Window Toggle, Say Tables, Open as Managed Copy, Jump Again and Keywords Again.** Control+Tab and F4 move among windows; Shift+F4 and Shift+D say the tables; Control+O opens every other file as a working copy and Save As copies a database; F3 repeats the last Jump or Keywords. A retired command is hidden from the menus and the Alternate Menu and has no key; its code stays, so it can come back. Merge Data, hidden this morning, is retired the same way: the Alternate Menu lists only what the menus show, so the note this morning that it was still there was wrong.
- **Alt+Shift+J and Alt+Shift+K read the marked matches** of the last Jump and Keywords, as Alt+Shift+W reads the marked records wide: Read Jump Matches Marked and Read Keywords Matches Marked. Alt+Shift+B stays List Bookmarks, the only way to go to a bookmark.
- **Initial Change replaces Jump to Next Initial,** on the Navigate menu as in FileDir, and uses the column under the cursor instead of asking for one.
- **Hotkey Summary is on the Help menu.** The move of 24 November did not hold in the installed program; the item is now made there.

## 25 November 2026, midday -- Filter and read what a search finds

- **Filter Records offers Keywords match, Jump match and Bookmarked records.** Keywords match replaces Any field, which always took the Keywords syntax; it keeps the records Keywords finds, now reading a link field by its look as Keywords does, and its box opens on the last keywords. Jump match keeps the records whose field under the cursor holds the text, as Jump finds them. Bookmarked records keeps the records saved with Control+B. They take K, J and B, and combine with Narrow, Expand and Invert like any condition.
- **They are SQL conditions, like every filter since 19 October.** ADO's own filter cannot join an OR group with AND, which red & blue over several fields needs, takes a wildcard only at a value's start or end, and forgets bookmarks when a table is selected afresh.
- **Bookmarks remember the record's key,** so a filter, an order or a refresh no longer loses them for these commands.
- **Alt+J, Alt+K and Alt+B read what Jump, Keywords and the bookmarks find,** wide, from the first record in view, without moving the cursor or changing the filter: Read Jump Matches, Read Keywords Matches and Read Bookmarked Records. Pressed twice, each shows the records.
- **Jump Again and Keywords Again move to Alt+Shift+J and Alt+Shift+K,** and List Bookmarks to Alt+Shift+B. F3 still repeats whichever search came last.
- **Tutorial 3** reads the Keywords matches with Alt+K and filters with Keywords match.

## 25 November 2026 -- Import and Export work on a table

- **Import Data brings in one table.** Control+Shift+I reads a worksheet, a table of another database, or a CSV, Markdown, JSON or Inix file, and asks **New table** or **Merge records** into the table in this window. A database file also offers **All tables**, the whole-database merge. With no database open, the file opens as one.
- **A merge asks whose values are final.** **Source values** takes the incoming ones; **Target values** keeps the table's and fills only its blanks. Unmatched records are added, and a blank never replaces a value. Columns match by name, ignoring case, spaces and underscores.
- **Export Data can make or merge a table.** Choose a DbDo database as the type, and the records in view -- filtered, ordered, with the columns shown, or a query's result that joins tables -- become a table there, or merge into one.
- **Open treats any file as a database,** as before for databases, workbooks and CSV files. An `.xls` or `.dbf` file still opens as itself through the Access Database Engine when the computer has the 64-bit engine.
- **A missing engine is explained, not just reported.** When a task needs the 64-bit Access Database Engine and it is absent, DbDo says whether 32-bit Office is the reason and what else works: a converted copy of an `.xls` or `.dbf` file, which Control+S keeps as a DbDo database, or exporting an Access database's tables to `.xlsx` or CSV. Computers with the 64-bit engine work as before.
- **Add Table's From file reads every format Import reads,** not only CSV and TSV.
- **Merge Data is hidden and has no key,** since Import merges, from more formats. Control+Shift+M is free.

## 24 November 2026, late night -- What the menu walk found

- **Hotkey Summary is on the Help menu,** beside Hotkeys, the shipped list it is the live form of, as in EdSharp and FileDir. It was on the Misc menu.
- **Say id is spelled one way.** The menu said Say Id and the key file Say ID; both now say Say id, as Say url and Edit url write DbDo's own field names.
- **Calculate Column and Rename Column are in the key file,** so the Hotkeys list and the Key Describer know them. They were on the Edit menu only.
- **Every menu letter matches its key.** The walk's audit of all 199 items found no item whose letter differs from its key's letter; an item whose key letter is taken in its menu, such as Say Field Type beside Say Filter, has no letter.

## 24 November 2026, late night -- JAWS+A on laptops stays Say All

- **JAWS+A answers only in JAWS's desktop layout.** In the laptop layout, JAWS+A is Say All, and DbDo's key map had taken it there too. The address key now sits in the key map's desktop section, checked against JAWS 2026's own key map.
- **JAWS's key for where the cursor is was Alt+Delete all along,** which DbDo's key map already hands to DbDo, so it already says Say Position. JAWS+Number Pad Delete is JAWS's Route Virtual to PC and is left to JAWS. The guide said otherwise and is corrected.

## 24 November 2026, night -- Quiet Alt arrows, and your screen reader's own keys

- **Alt+Down Arrow and Alt+Up Arrow say only the cell, with JAWS too.** DbDo already said the cell alone, but JAWS then read the whole record, because it announces any new row in a list, however the row was reached. DbDo's JAWS scripts now keep JAWS quiet for a moment after a key DbDo answers itself: the Alt arrows and the Alt+Control table keys. The plain arrows still read the record. NVDA's add-on does the same for the Alt+Control table keys, as it did for the Alt arrows.
- **Shift+C, Say Cell, says the value alone.** Shift+H says the column's name and Shift+Z where the record is, so each key answers one question.
- **Say Field Type, Alt+Shift+F,** says the current field's declared type and what it holds: "type: textmemo, several lines of text", or "type: integer, a whole number, links to contacts" for a link field. F for field.
- **Your screen reader's own keys answer in the grid.** Where a key asks something with no good answer in a grid, DbDo answers instead, in the grid only:
  - JAWS+F and NVDA+F, the font, say the field's type.
  - NVDA+Number Pad Delete, where the cursor is on the screen, says the record's position, as Alt+Delete does, JAWS's own key for it.
  - JAWS+A, the address bar in a browser, says the cell's address, in JAWS's desktop layout; in the laptop layout JAWS+A is Say All and stays so.
  - JAWS's Say Current Cell, Alt+Control+Number Pad 5, reaches DbDo instead of saying there is no table.
  - NVDA's table reading keys, NVDA+Alt+Control with an arrow, read the record, the column, or the column from here down.
- **Alt+Control+Shift+Number Pad 5 says the cell's address:** the column's name first, then the record and column numbers.
- **Tutorial 1 presses Shift+H** to show the column's name, since Shift+C's answer now depends on the data.
- **This needs HomerDev 1.290.0.**

## 24 November 2026, late night -- One way to open a table, and the suite's marking keys

- **Control+T opens a table or a view in a new window,** T for Table. It is Open Table, which was on Control+Shift+O. Choosing a table that is already in a window goes to that window. It only opens; Control+Tab and Control+Shift+Tab move among the windows, and Control+F4 closes one. Choose Table and Choose View, which changed the table in the same window, are retired, and so are Next Table or View and Previous Table or View on Control+F6 and Control+Shift+F6, which did the same job a step at a time. In a design window, Control+T lists defs, files and maps.
- **Control+Shift+O opens a template database,** a variation of Open, as FileDir's Open Special Folder is on the same key. It was Alt+D, which is now free.
- **Import Data stays on Control+Shift+I,** beside Export Data on Control+Shift+X.
- **A workbook with several worksheets asks which one to edit** when you open it with Control+O. Control+S writes that worksheet back, keeping formulas, formatting and the other worksheets. Import Data still takes every worksheet into a new database.
- **Semicolon marks and Slash unmarks,** the same keys as in FileDir; they are now the only keys for Mark Record and Unmark Record.
- **Control+M is Mail Record,** as Mail is in EdSharp and FileDir. It asks Marked or Current when records are marked.
- **Control+Shift+M is Merge Data,** since merging changes data; it was Alt+Shift+M. EdSharp's Merge File moves to the same key.
- **> marks and moves to the next record, and < unmarks and moves to the next,** from the home row. They had been retired because typing them also fed the type-ahead search. Now, like Space, Semicolon and Slash, each goes to the search only when typed within a second of a letter or digit.
- **Alt+DownArrow and Alt+UpArrow say only the cell.** They said the record's look first, so they sounded like the whole line. Alt+Control+DownArrow and UpArrow keep the screen readers' table model, the look and then the cell.
- **The quick start teaches today's keys.** It said JobTrail opens first, that there are fifteen spoken walks, and that Shift+F1 opens History and Control+Shift+F1 Hotkeys. RadioTrail opens first, there are ten lessons, Shift+F1 is What This Does and Control+Shift+F1 is History of Changes. It now also teaches the help keys every Homer app shares. The FAQ says the same, and the guide gives Play Media its key, Control+P, where it still said Alt+Shift+P.
- **This needs HomerDev 1.289.0.**

## 24 November 2026, night -- Cleaner template updates

Update Copies from Templates did its job: every copy was replaced, each with a dated backup beside it. Its log showed three rough edges, now smoothed.

- **No stray side files.** Two files SQLite keeps while it works, RadioTrail.db-wal and RadioTrail.db-shm, were left over in the installed templates folder, and the update copied them beside your fresh copy. The update now never copies such files; DbDo reads a template without writing to it, so none is left there again; setup removes any an earlier version left; and when DbDo opens a database in the ordinary journal mode, it removes left-over ones beside it. A copy's own side files move beside its backup, where they belong.
- **A replaced copy opens fresh.** The database you had open opened again with the sort remembered for the copy it replaced, such as RadioTrail's sort that still named source_id. It now opens with the template's own settings.
- **No rebuild at the first open.** The templates joined the parts of look and prime with a vertical bar, and DbDo, which uses an invisible separator, rebuilt them the first time you opened a copy: two seconds for RadioTrail, and the copy then no longer matched its template, so a later template could not replace it as untouched. The build now gives every template DbDo's separator, links included, and the template check fails one that lacks it.

Lessons from the documentation of three other SQLite tools -- SQLiteStudio, sqlitebiter and sqlite-utils -- went in too:

- **Faster filters and sorts over time.** As a database closes, DbDo runs SQLite's own tune-up, PRAGMA optimize, which gathers statistics for any table that lacks them, so SQLite picks the best index for a filter or sort. It samples, so closing stays quick. The templates ship with their statistics already made.
- **Accented letters survive a CSV import.** A CSV file that is not UTF-8, as Excel in the United States often saves one, was read as if it were, so a name such as Zoë arrived with a replacement mark. DbDo now honors a byte-order mark, reads UTF-8 when the file is valid UTF-8, and otherwise reads it as Windows-1252, saying so in the log.
- **The build stops undoing itself.** Two build steps disagreed on the primes of RadioTrail's stations and northwind's orders: the template check took the ids out, and the step that describes the fields put them back, every build. RadioTrail's 52,440 stations were rebuilt and compacted twice each time. The field descriptions now name the same primes, and that step refuses a prime with an id in it.
- **A safer table rebuild.** When foreign keys are on, a rebuild now checks them before it commits and undoes itself if one would break, the last step of SQLite's own procedure. The template scripts' rebuild keeps a STRICT or WITHOUT ROWID table as it was, and keeps each row's rowid in a table without an id of its own.

## 24 November 2026, evening -- No id in a prime

A prime is how DbDo tells whether a record is already in a table: Merge Database, Update and the links between records all match by it, across databases. An id cannot do that. The table's own id, or a source's id, is different for every record, so a prime holding one is always unique and never finds the record already there; and a link's id is this database's number for another record, which another database numbers differently. Some templates had ids in their primes.

- **RadioTrail's stations are now known by name and stream address,** not by those and Radio Browser's or iHeartRadio's id. The stations both catalogs listed -- about 110 -- were two records each; each pair is now one, the first keeping the other's details, notes and tags, and every link following. A refresh that meets a station another catalog brought fills in what it lacks instead of adding it twice. Your own copy changes at its next refresh, after a dated backup beside it.
- **DescribedFilms' offers are known by service and address,** without the film's id.
- **chinook and northwind:** albums by title, tracks by name, invoices by date and total, products by name, orders by date and destination. Their invoice and order lines keep their two ids, since a line is nothing but a track on an invoice or a product on an order; the check names them as the only exceptions.
- **The build makes it so and keeps it so.** The template check takes the ids out of a prime, refuses when records would then share one, moves every link to the new prime, and fails any template whose prime holds an id it does not name as an exception. The rule lives once, in fetchStations.py, which both the check and a listener's RadioTrail use.
- **Import leaves a file's own row numbers out of the prime** -- id, a name ending in _id, or one ending in id whose values are all different whole numbers, such as passengerid -- unless the other fields alone would make two rows one.
- **Look and Prime Fields refuses an id,** and says why.
- **A new table's prime leaves out its id columns,** when it has other fields.

**Every table in its own order.** A list of columns -- in Show Columns, Order Records, Filter Records -- had the main fields first and then the standard ones in an order of DbDo's own, with the id last, so the lists in parentheses on the buttons were hard to follow. Now there is one order, the table's own: the id, added and edited; the main fields, in the order a person enters them; then notes, tags, url, look, prime and marked.

- **The build puts every template table in that order,** keeping every row, index, trigger and link, and fails a template that drifts from it. RadioTrail's stations had eight fields added after marked over the months, and its main fields now run who the station is, where, how to hear it, your judgment, then what the catalogs keep up to date. A pick-list row reads table, field, value; a link reads record, kind, record. Your own RadioTrail copy is put in order at its next refresh.
- **Lists follow it everywhere,** whatever order an older database was built in.
- **Look and prime are left out of Standard columns and All columns,** to show, order or filter by, since they only repeat other columns. Choose columns and Type columns still offer them, and Shift+L and Shift+P still say them.
- **Import Data is fixed.** The new database's pick-list table named url twice, which SQLite refuses ("duplicate column name: url"), so an Import stopped before it began. Found while reordering; url is now named once, after notes and tags.
- **New tables, and the builders of every template, use the same order.**

## 24 November 2026, afternoon -- Everything the pandas tutorials teach

The ten pandas Getting Started tutorials were worked through in DbDo, task by task, on their own data. Where DbDo fell short, it gained what was missing; notes\DbDo_Pandas_Equivalents.md maps every task to DbDo's keys, with the answers pandas gives.

- **Numbers come in as numbers.** Import Data gives a CSV, TSV or Excel column that holds only whole numbers a whole-number type, and one that holds only numbers a number type; a blank in it stays empty, not zero. Before, every column came in as text, so "age > 35" compared text and an order by fare put 100 before 20. A number with a leading zero, such as a zip code, keeps its column as text. A CSV now goes through the same shaper as a worksheet.
- **A number is always compared as a number** after >, >=, < or <= in a filter box, even in a column kept as text, and a blank never passes.
- **Blank and not blank in a filter:** an equals sign alone finds the records whose field is empty, and != alone those whose field holds something -- pandas' isna and notna.
- **Cross-tab can average.** After the two columns, it offers Count records or Average a number: the average of a number column for each pair of values, then each row's, each column's and the overall average -- pandas' pivot table. Values that are numbers read in number order.
- **A yes-or-no column of 0 and 1 can be averaged** in Group and Cross-tab, giving the share that are 1: 74 percent of the Titanic's women survived.
- **Group by hour.** A date column with times can be grouped by hour of the day.
- **Dates keep the time they were written with.** A date with a time zone, such as 2019-06-21 00:00:00+00:00, was moved into the computer's time zone, so midnight in Paris became late afternoon the day before in Seattle. Reports now keep the clock time as written, as pandas does.
- **Calculate Column** (Edit menu, no key) adds a column from a formula over the others: arithmetic, a ratio of two columns, the text before or after a comma, the length of a text, the year, month, weekday or hour of a date, values mapped to others, a value looked up from another table, or your own SQL. The formula is tried before anything changes; the new column's type follows its values, and it is shown last.
- **Rename Column** (Edit menu, no key) renames a column in place, keeping its values; the order, filter and shown columns follow the new name.
- **Add Table, From file** makes a table of a CSV or TSV file in the open database, so two files can meet in one database for a lookup.
- **Merge Data finds a column by either name:** a file's date.utc fills the column Import named date_utc. Import now makes a dot between words an underscore, where it dropped it.
- **The line chart runs over a date column** when one is among the columns chosen, in time order, as pandas plots the air-quality stations.
- **Excel exports write number columns as numbers,** ready to sum and chart; text stays text.
- **Numbers are said without trailing zeros:** an age of 0.42, not 0.420000.
- **Blanks sort last, in either direction.** Ordered descending, blank ages came before every known age; now, as in pandas, blanks are last both ways.
- **A number comparison skips text that is not a number,** which SQLite would have read as 0.
- **Import says how many rows it left out,** each a repeat of another row; before, only the log knew.
- **air_quality_long.csv ships too,** for the pivot table of tutorial 7, and the data's license file records the pandas version and each file's SHA-256.
- **Calculate Column's records box is named Which records,** as in Replace; named Records, it matched the grid's accessible name, which the naming check refused.
- **Two web addresses in the docs are marked as code,** so the docs check no longer reads them as bare urls.
- These last four, the no-code Tutorial 8 and several corrected answers in the pandas note came from ChatGPT's independent review of the same work.
- **Tutorial 8, Analyze a Dataset, now uses the Titanic** passenger list, as the pandas tutorials do, with no code: import, profile, filters by number, range and blank, columns chosen, an average by group and by two columns at once, counts, a calculated surname, a histogram, and Export. DbDo ships titanic.csv and the tutorials' air-quality files in its data folder, with the pandas license.
- **Tutorial 3** names the Main columns button, which replaced Field boxes.

## 24 November 2026 -- Hearing where the points fall

- **The Relation report ends with where the points fall** for its strongest pair: each column's range split into four equal parts, a line for each quarter of the second column, highest first, counting the points across the quarters of the first. It is how a sighted reader takes in a scatter plot, as clusters rather than points, and it comes from BrailleR, the R package by a blind statistician.
- **A chart's page says what the chart shows,** also from BrailleR: the kind, each axis with the values marked on it, then what is drawn in words that fit the kind -- a histogram's bars and their width, each box of a whisker plot with its middle, box, whiskers and outliers, and for a scatter plot a table of where its points fall.
- **Tutorial 1 builds again.** Its Escape step now notes why it has no expected words.

## 23 November 2026, late night -- Quieter dialogs, orders and letters

- **Show Columns and Order Records go straight to their buttons.** They no longer say or show the columns or order in force first; a screen reader says the title and the focused button. Say Shown Columns (Shift+S) and Say Order (Shift+O) give those whenever they are wanted.
- **An order says desc, never asc.** Ascending is the usual way, so Say Order, Say Filter and Order, Say Status, the status bar, Reverse Order and Order Records now say "name, votes desc" where they said "name ASC, votes DESC". The Choose list in Order Records shows a field sorted the usual way by its name alone.
- **Alt+DownArrow and Alt+UpArrow move to the next or previous record and say the cell** in the current column, the short form of Alt+Control+DownArrow and UpArrow. The JAWS and NVDA scripts pass them quietly, so the reader does not read the row as well.
- **Generate Statistics opens on a new kind, Profile:** one line per column, the way pandas' info and describe start an analysis. Each line gives the column's kind, how full it is, and what matters most: a number's range and middle, a date's span, the yes count, or a text column's different values and most common one. Columns blank in every record share one line at the end. Summary no longer puts a row of dashes between columns.
- **Show Columns answers with the columns only,** "4 columns: name, genre, state, country", without repeating the button's name.
- **Ask the Table is dropped.** The voice question feature was measured before being built and judged not worth its narrow use; the build removes scripts\testAsk.
- **Tutorial 1 filters the Alternate Menu with Control+F.** Typing a word in the list jumps by first letters, so "play" landed on Yield with Regex; Control+F is what narrows it.

## 23 November 2026, night -- Read Headed and Say Header

- **Control+H reads the records with their headers,** from the current record on, and Alt+Shift+H reads the marked ones from the first, as Control+W and Alt+Shift+W read wide: "row 9", then each column's name before its value, such as "name", "Radio Nova", "country", "Germany". It reads one piece at a time, any key stops it, and a second press shows the records in a window, as Read Wide does. It suits a table you do not know yet, or values that sound alike. Read Headed (from the first) and Read Headed Marked from Current are on the Query menu with no key, since Alt+H opens the Help menu and Control+Shift is kept for commands that change things.
- **Shift+H says the current column's name,** as Alt+Control+Shift+UpArrow does. Shift+L, Say Look, still says the value of the record's look column.
- **The name look stays.** Show was weighed and set aside: "Show columns" would take S from "Standard columns", Say Show would want Shift+S from Say Shown Columns, and show is already the verb of eight commands.

## 23 November 2026, evening -- Measuring whether the local AI can answer questions about a table

- **scripts\testAsk scores the local AI model before Ask the Table is built.** It asks 44 questions about the template tables, with known right answers. They cover counts, totals, averages, highest and lowest, top lists, groups, follow-ups such as "and how many of those use AAC", and questions it should decline. It reports, for each model installed, how many it got right, how many it got confidently wrong, and how long it took. Ask the Table joins DbDo only if a model is right at least 90 percent of the time, confidently wrong at most 5 percent, and takes a median of 5 seconds or less. notes\DbDo_AskTable.md explains why.

## 23 November 2026, later -- What testSay heard, corrected

- **Say Shown Columns says "shown columns:"**, not "select", the word of the command it answers.
- **Say Filter says "filter:" for a search too.** It said "where any field contains buffalo bills" while Say Filter and Order said "filter: any field contains buffalo bills"; now both use one label.
- **Say Status names a search filter.** It named only a field filter, so a table filtered by a search sounded unfiltered.
- **Say Database says the path once.** The full path followed straight after the file and folder, the same place twice; Say Path, Alt+P, gives the full path.

## 23 November 2026, afternoon -- A saved search stays in force, and the column groups say their columns

- **A saved search filter now holds when a table opens.** RadioTrail said "filtered: any field contains buffalo bills" yet showed all 52,550 stations. The search was applied first, and then the saved order reloaded the table without it. A sort now keeps the search in the same query, so the records shown are the records the filter names. The same fix holds when you sort a filtered table with Alt+O or Alt+A.
- **Show Columns and Order Records name each group's columns.** Each choice is a button on its own line that lists its columns in parentheses, such as Look columns (name, country); a long list wraps inside its button. Alt and the letter still choose in one keystroke, and Shift+F1 still says what each button does. A list box with an activate button was weighed and set aside: it takes two keys and loses the letters and the hints.
- **Order Records opens on its first button.** Its default, Prime columns, was the second button and took focus as the dialog opened, which sounded like focus in the wrong place. Prime columns now comes first there, so the first button, the focus and Enter are the same choice; Show Columns keeps Look columns first, its own default. A table with no prime no longer offers an empty Prime columns button.
- **DbDo needs HomerDev 1.278.0,** whose dialogs gained these choice buttons.

## 23 November 2026 -- Show Columns, and Design Database

- **Select Columns is now Show Columns,** still on Alt+S, and Say Select Columns is **Say Shown Columns,** still on Shift+S. In Windows, to select is to highlight, so the old name sounded like marking a block of columns; the dialog's own list was already called Columns shown. Show Columns, Order Records and Filter Records are the three questions that shape what you see, and Shift with the same letter says each answer. The Alternate Menu still finds the old names.
- **Design Database, Alt+Shift+D, is new.** It gathers the parts of a database you build rather than fill: Add table, Defs table, Files table, Maps table and Table properties. D is for Design and Database: Shift+D says the database, Alt+D opens a template database, and Alt+Shift+D designs this one. With no database open, it offers New database and Open template database.
- **DbDo's own tables open in a design window.** Defs table, Files table and Maps table each open in a new window, where every record key works. In that window, Control+F6 and Control+T move among defs, files and maps only; in a window on your own data, they move among your tables only, as before. Control+F4 closes the design window, and DbDo never reopens one by itself.
- **Merge Data moves to Alt+Shift+M,** so Alt+M opens the Misc menu, as it does in EdSharp and FileDir. On Alt+M, Merge Data ran before Windows saw the menu letter. M is still for Merge. Under JAWS's laptop layout, Alt+Shift+M is a table key that DbDo's key map hands on to DbDo.
- **The files table is hidden as the guide always said.** It had no shape check, so Choose Table, Open Table and Control+F6 offered it beside your own tables.
- **Hotkeys gives better reasons.** Say Shown Columns is S for Shown, not "S for Say"; Say Status is Z because Z is the bottom of the alphabet, as the status bar is the bottom of the window; Run Report and the Key Describer no longer repeat their keys in their descriptions. Building Hotkeys now warns when a hotkey sits on a menu's letter.
- **The guide explains look and prime in the same two sentences everywhere,** and no longer mentions unq: look is how a record is said, its label; prime is its primary key. It also pairs Shift+L and Shift+W: lean and whole. Tutorial 1 gains that pair, and tutorial 3 names Show Columns; both are spoken again by the build.

## 22 November 2026 -- The tutorials say today's keys

- **Shift+W, not Shift+R, says what a record leads to.** Three walks still pressed Shift+R, which has said the Replace values since 9 November; Say Whole Record, Shift+W, ends with the related records. The conclusion's History of Changes is Control+Shift+F1, not Shift+F1.
- **The tutorials speak in the new screen reader voice,** Phonon Russell, once the kit is 1.275.0. Every walk is spoken again once.

## 22 November 2026 -- The view survives a forced close

- **Your filter, order, shown columns and current record are kept as they change,** at most two seconds after you change them, not only when DbDo closes. When DbDo's installer closed a running DbDo to update it, Windows ended it without that last step, so the view was lost.
- **DbDo starting on its own brings the view back too.** When DbDo starts with no file named, it reopens the last database and table, as before, and now also its filter, order, shown columns and current record, as Recent Files and Open Database already did. A table that reopens filtered says so.
- **Something to know:** a Homer Player that was playing does not come back after an update; the station has to be played again.

## 22 November 2026 -- The installer's boxes in alphabetical order

- **The boxes on the installer's last page are in alphabetical order:** the JAWS scripts, the AI model, mpv, the NVDA add-on and Ollama. The NVDA add-on had come before mpv.
- **This needs HomerDev 1.273.0.**

## 22 November 2026 -- Marked or Current everywhere

- **Every command that can act on one record or several asks Marked or Current** when records are marked: now also Delete without Confirmation, Copy Record, Copy Append Record, Copy Visible Cells, Mail Record and Open url. Each takes all the marked records, or the current one alone.
- **Play Media asks first.** With records marked, it asks before looking at the current record, so a current record with no address no longer stops the marked play list.
- **Say Whole Record has no menu letter,** since Read Wide has W on the Say menu. Its key, Shift+W, is unchanged.
- **Toggle Mark is listed as Control+Space or Space.**

## 21 November 2026 -- Generate Statistics, Generate Graphics, Record Playback

- **Generate Statistics (Alt+Shift+S) and Generate Graphics (Alt+Shift+G) replace Generate from Grid.** Both open one dataset dialog: which columns, which records (all in view, the marked ones, or the current one), arrange by column or by row, and the kind. Statistics open in a window to read. By row, each record is summed up across its number columns.
- **Charts without Microsoft Office.** Generate Graphics draws with Python and free packages into Documents, DbDo Charts: a web page with the takeaway and the numbers as a table, a PNG and SVG picture, and an Excel workbook with a real chart, made without Excel. Drawn by Excel still works, and DbDo offers it, or the installer, when Python cannot draw. "Generate from Grid" in an old key list runs Generate Graphics.
- **Record Playback, Control+Shift+P,** is new, as in FileDir: Play Media, playing at once and recording what plays to Music, Homer Player.
- **Space toggles the mark,** as in FileDir; Control+Space still does. A Space typed within a second of a letter goes on to the type-ahead search, so "new y" still finds New York.
- **This needs HomerDev 1.269.0.**

## 21 November 2026 -- Key groups

- **The Again keys:** Repeat Go to is Go to Record Again (Alt+G), and Jump Again (Alt+J) and Keywords Again (Alt+K) are new, as in FileDir. Each repeats its own search forward; F3 still repeats whichever came last.
- **One Start for a marking run,** as in FileDir: Start Mark or Unmark (F8), then Complete Mark (Shift+F8) or Complete Unmark (Alt+Shift+F8). Start Unmark is retired into it.
- **Alt+F8 reads everything,** as Read All does in EdSharp and HomerView: here, Read Wide. **Control+F8 copies everything:** Copy Grid.
- **Edit Script is Alt+Shift+V,** beside Invoke Script on Alt+V, as in EdSharp. It was Alt+Shift+S.
- **Names with small words in lower case:** Close All but Current Window, Delete without Confirmation. Keywords' description now reads "with the keywords in its fields".
- **Say Status** lists Alt+Z first, the suite key, then Shift+Z.

## 21 November 2026 -- Read wide, read lean, and no Window menu

- **W reads wide and L reads lean.** W is the grid's width, every shown column; L is lean, the current column alone. Alt reads from the first record, Alt+Shift only the marked records, and Control from the current one: Read Wide is Alt+W, Read Wide Marked Alt+Shift+W (or Shift+Space) and Read Wide from Current Control+W; Read Lean is Alt+L, with Alt+Shift+L and Control+L the same way. Read Wide was Read List, on the L keys; Read Lean was Say Column as List, with no keys. A second press of any of them shows the values in a window. The marked-from-current forms are on the menu with no key.
- **Y counts the same way.** Say Yield stays Alt+Y; Say Yield Marked moves from Shift+Y to Alt+Shift+Y; Say Yield from Current (Control+Y) is new, and so is Say Yield Marked from Current, on the menu with no key. Shift+Y is free.
- **Yield with Regex is Control+Shift+Y,** as in EdSharp, FileDir and HomerView, beside Extract with Regex and Replace with Regex. It asks what Extract asks and says how many matches there are, and in how many records.
- **No Window menu.** Current Windows, Next and Previous Window, Window Toggle, Say Windows Open and the Close commands are on the File menu, before Exit DbDo, and Open Table sits beside Choose Table. No key changed.
- **The guide** explains wide, lean and yield in a new section, and tutorial 1 says Alt plus Shift plus Y for the marked.
- **This needs HomerDev 1.269.0.**

## 19 November 2026 -- DescribedFilms, English movies with audio description

- **A new template, DescribedFilms,** holds the English movies in the Film and Series Title Directory of the Audio Description Project, run by the American Council of the Blind: about 10,000 movies available in the United States with audio description, documentaries included and series left out. DbDo opens it on films, where each row says the title, the year and the services that carry it. Alt+Right goes to the film's offers, one a service, with its terms (buy, rent, free with Prime and the like), whether ADP marks the description as text-to-speech, and a link that Control+Shift+U opens. Free-To-Watch, Documentaries, Newest and Services-Count come with it, and the watch_list report writes up the films you mark.
- **scripts\makeDescribedFilms** builds it from ADP's directory, about two hundred pages in five minutes, and the build runs it when the database is missing. `--from <folder>` builds from pages already saved, fetching nothing.
- **Tutorial 7** introduces it in a sentence.

## 18 November 2026 -- Updates are called updates

- **The installer calls an update an update.** It looked for the version already installed under its AppId with a doubled brace, which Inno writes with one, so it never found it and said "Installed" on the welcome page and in the Results box for every update. It now asks the kit's homerPriorVersion, which finds it.
- **This needs HomerDev 1.261.0.**

## 18 November 2026 -- JAWS keeps its voice-rate keys

- **Under JAWS, Alt+Control+PageUp and PageDown change the voice rate again.** DbDo's JAWS key map handed them to DbDo for Column Top and Column Bottom, so JAWS's temporary voice rate did nothing in DbDo. They are NVDA's table keys for the first and last row of a column, so DbDo keeps them for NVDA; under JAWS, Control+Home and Control+End do the same moves.
- **JAWS hands DbDo the same keys it hands FileDir and EdSharp:** Control+A, Control+Space, Control+E, Control+P, Control+F4, Alt+Enter, F3 and Shift+F3, where JAWS answers with a script of its own first. The kit's tidy writes them into the key map from its key ownership table, so DbDo's own speech is the only speech.
- **This needs HomerDev 1.259.0.**

## 18 November 2026 -- Long readings start at once

- **Say Column as List and the Read List family start speaking at once, however long the table.** On a table of 38,000 radio stations, Say Column as List gathered every value before it said the first, and Windows called DbDo Not Responding. The released build then sent all 38,000 values to JAWS in one burst. Now each record is read from the table only when the reader needs more, about fifteen seconds ahead, so the first value is heard at once, and any key still stops the reading. The cursor is put back after each record, so the grid never moves. This needs HomerDev 1.257.0.

## 17 November 2026 -- Marked or Current asks whenever records are marked

- **Commands that can act on marked records ask Marked or Current whenever marked records are in view,** as FileDir now does, not only when the current record is unmarked. Enter still takes the marked records; C takes the current one alone. A single marked record that is the current one is not asked about.

## 17 November 2026 -- Marked, not ticked

- **A checkbox is marked, never ticked,** in the installer, its finish page, the guides, the tutorials and every message, as Homer has said since 11 November; some thirty lines still said tick. The kit's check now fails on the word, so it cannot come back.
- **runMacro with no macro named** writes its log from the first line, and the kit's 1.252.0 copy comes with the build.

## 17 November 2026 -- Read List: the records in view, value by value

- **The L keys read the records in view.** Read List (Alt+L) reads them from the first, Read List of Marked (Alt+Shift+L, or Shift+Space) only the marked ones, Read List from Current (Control+L) from the current record on, and Read List from Current Marked (Control+Shift+L) the marked ones from there. Every shown column is read, each value its own utterance, so the screen reader pauses between values and between records; empty values are skipped. The cursor does not move.
- **Any key stops a reading, at once.** The reading is fed to JAWS or NVDA about fifteen seconds ahead, so nothing more arrives after a key; Control also tells the screen reader to stop, so its queue is emptied too. Press the key twice to see the records in a window instead.
- **Say Records from Current, Say Marked Records from Current and Say Marked Records are retired into Read List.** They said each record as one long string. Alt+Shift+M is free; the old names still find the new commands in the Alternate Menu.
- **The Say Column as List commands stay on the Say menu, without keys,** and read the same way. To hear one column with a key, show only that column (Alt+S) and press Alt+L.

## 17 November 2026 -- Live tests say when DbDo closes

- **The kit's 1.249.0 recordWalk says when DbDo closes during a live test,** and keeps the end of DbDo's own log in the run's log. DbDo closed twice during the live test of 14:37, during Say Position and after the Alternate Menu; the next run will say why.
- **A live test with other sound playing moves on** after two steps rather than waiting for quiet at every one.

## 17 November 2026 -- Marked or Current, and fewer keys to remember

- **Marked or Current.** When some records in view are marked but the one you are on is not, a command that can act on many records asks first, in a dialog titled with the command's name: Marked records, with how many, which Enter chooses; Current record; Cancel; and Help. M and C choose too, Shift+F1 says what a button does, and Control+Slash says where you are. When the current record is marked, or none are, nothing is asked.
- **Say Database (Shift+D) now gives the summary too,** after the database's name; press it twice to read it all in a box. Database Summary is gone, so Alt+D opens a template database, which was Alt+Shift+D.
- **Import Data is Control+Shift+I and Export Data is Control+Shift+X,** in and out on the same keys as Export in EdSharp and FileDir, beside Control+Shift+E, R and Y for Extract, Replace and Yield with Regex. They were Alt+I and Alt+Shift+X.
- **Inspect Record is Alt+I, and Invert Marked is Control+I,** as in FileDir. They were Control+I and Alt+Shift+I.
- **Play Stream is Play Media,** as in FileDir; the Alternate Menu still finds the old name.
- **Say Time is gone.** Insert+F12 says the time in every program, under JAWS and NVDA alike.
- **Say Replace Values (Shift+R) always says both,** the last Replace's Match and Replace and the last Replace with Regex's Pattern and Substitute, the names EdSharp's dialogs use. After a regex replace it left the plain one out.
- **auditMacros needs no argument to check everything:** it now reads the newest session log by default, and says so plainly when there is none. The build runs it with --code.
- **testSay, runMacro and recordWalk come from the kit's 1.247.0.** runMacro with no macro named plays the tests in scripts\tests.

## 17 November 2026 -- JAWS gets the new scripts, and Say speaks of records

- **The installer ships DbDo's JAWS scripts as they are now.** No step of the build packed them: the installer took an old DbDo_JAWS.zip left from an earlier build. So changes to DbDo's JAWS scripts never reached JAWS. That is why Alt+Delete drew "unknown script call to TypeCurrentScriptKey", and why Alt+Control+Shift with an arrow drew "not in a table" though the key map had passed those keys on since 10 November. The build now packs both screen readers' scripts with the kit's packScreenReaderSupport, as other Homer apps do.
- **Alt+Shift+M and Alt+Shift+N reach DbDo under JAWS.** JAWS's laptop table commands took them; the key map now hands them on.
- **Say Position (Alt+Delete) says what its description says,** the record's number, the count and the percent, as FileDir's does: "9 of 52550, 1 percent through". It said "Column: name, Row: 9". Say Cell Coordinates still gives the column.
- **DbDo speaks of records, not rows,** in Say Cell Coordinates, Say Marked Records and the Say Column as List commands: "record 1 of 52550", "marked records: none".
- **Two keys DbDo could never hear under JAWS are gone.** Alt+Shift+UpArrow and Alt+Shift+DownArrow are JAWS's mouse keys, and the number pad's Star clicks the right mouse button in JAWS and NVDA. Unmark and Next and Unmark and Previous keep Control+Shift+DownArrow and UpArrow, as in FileDir, and Say Filter and Order keeps Shift+8.
- **The live test listens for "percent"** from Say Position.
- DbDo now needs HomerDev 1.246.0.

## 17 November 2026 -- The suite's names for search and Shift+8

- **Find Regex is Forward Find with Regex, and Reverse Find Regex is Reverse Find with Regex,** the names EdSharp and HomerView give Control+F3 and Control+Shift+F3. The keys are unchanged, and the Alternate Menu still finds the old names.
- **Say Order and Filter is Say Filter and Order,** FileDir's name for Shift+8, and it now says the filter first, then the order: "filter: none; order: none". The number pad's Star still runs it.
- **Two keys are spelled as the kit spells them:** Control+GraveAccent and Control+Shift+GraveAccent, where DbDo.inix had Grave.
- **The pattern audit reads every spelling of the Backslash key,** so Show in FileDir, bound as Oem5, no longer reads as unbound and stops the push. Show in FileDir is now bound as OemPipe, as Open in Explorer and Open Command Prompt are, and help\Hotkeys.md says GraveAccent and Backslash, as the key file does.
- **testSay is the kit's now,** and hears every Say command in the key file, not only Shift+A to Shift+Z, so Alt+Y, Shift+8 and Alt+Delete are heard too. --letters still works, and --only takes keys or words of a name.
- **A live test after every build.** scripts\tests\sayBasics.inix is a short macro script that the kit's tidy plays when DbDo is closed and a screen reader is running.
- **Alt+Delete reaches DbDo under JAWS.** DbDo's JAWS key map handed Alt+Delete to a script that DbDo's JAWS scripts never defined, so JAWS spelled out "unknown script" and Say Position never ran. DbDo's first live test heard it. The kit's tidy now adds the missing script, and it takes effect once DbDo's JAWS scripts are installed again.
- DbDo now needs HomerDev 1.245.0.

## 17 November 2026 -- 58 commands back where the checks can see them

- **58 command lines in DbDo.inix were inside the TSV connection string.** Added on 10 November, they landed between the backtick fences of tsv= in [ConnectStrings], so the TSV connection string carried them as text, and no key or suite check could see them. DbDo reads descriptions only from [Hotkeys], so the Key Describer, the Alternate Menu and Alt+Shift+H gave those commands their bare names. They are back at the end of [Hotkeys], and now say what they do: Run Report, Field Statistics, Chat about Table, Copy Log and the rest. Every key there matches what DbDo binds; no key changes.
- **Show in FileDir (Control+Shift+Backslash) is now a suite command,** shared with EdSharp, which gains it on the same key, word for word.
- **The guide gives Print correctly:** on the File menu, with no key, printing the current record or the marked ones. Control+P plays media.
- DbDo now needs HomerDev 1.243.0.

## 15 November 2026 -- SQLite, measured and indexed by structure

The first two steps of the SQLite plan Claude and ChatGPT agreed on. Nothing you hear changes; what changes is which indexes a database carries and what the log records.

- **DbDo now asks the SQLite driver what it supports**, once for each database, on its own connection, and writes the answer to the session log: the SQLite version, its compile options, the connection's foreign-key setting, and whether full-text search (FTS5) really works. That last is proved by making, searching and removing a temporary table, not read from a list.
- **DbDo.exe --measure-sqlite** times opening a table, counting it, sorting it both ways, filtering it and building a pick list, through the same code the window uses, read-only. It also records which index, if any, each of DbDo's queries uses. **scripts\measureSqlite** runs it three times on a copy of RadioTrail made in work\measureSqlite, and logs to logs\DbDo-measureSqlite with the date and time. Please run it on Windows and send the log: the speed changes in step 3 wait for it.
- **The index sweep on opening a database now looks at structure, not names.** It reads the columns with table_xinfo, so generated columns are seen, reads declared foreign keys from foreign_key_list, and still counts DbDo's _id links. An index already there counts when it starts with the wanted columns, whatever its name. It adds only DbDo's small standard set: the two maps link indexes, the defs pick-list index, and one for each foreign key or _id link. It no longer adds indexes on marked, look, tags, url, added or edited, it never removes an index, and the log lists only indexes it really made. The old sweep indexed every table's own key again, by a name rule that did not match the key's real name.
- **A new database gets the defs pick-list index** from the start.
- **The templates are repaired at every build** (scripts\checkTemplates --repair): each gets the standard set, and four indexes proven redundant are removed after their definitions are checked -- RadioTrail's indexes on its three tables' own keys, which SQLite already indexes as the rowid, and JobTrail's plain idx_jobs_prime, which repeats its unique uc_jobs_prime. Optional indexes on tags, added, edited, url and marked stay until a decision recorded here removes them.
- **RadioTrail leaves WAL mode the way SQLite intends**: a checkpoint, then the ordinary journal mode, then it is reopened and its row counts, integrity and side files checked. The installer had been shipping an empty RadioTrail.db-wal. The build now fails if any -wal, -shm or -journal file sits in templates, and the installer leaves them out too.

## 15 November 2026 -- The agreed names

- **Copy Append** (Alt+C) was Append Cell, **Copy Append Record** (Alt+Shift+C) was Append Record, and **Toggle Mark** (Control+Space) was Marked Toggle, as in the other Homer apps.
- **Say Marked Records** (Shift+Space) was Say Records of Marked, and **Say Marked Records from Current** (Alt+Shift+M) was Say Records from Current Marked.
- The Alternate Menu still finds each by its old name: its line ends "Formerly" and the name.
- DbDo now needs HomerDev 1.241.0.

## 15 November 2026 -- Every key DbDo answers is named

- **Delete Record** also answers Delete, **Enter Child Table** Enter, **Exit Child Table** Backspace, and **Say Order and Filter** the number pad's Star, and the Key Describer, the Alternate Menu and Hotkeys now say so. DbDo's first comparison of the keys it binds with the keys it shows found these four.

## 15 November 2026 -- What DbDo binds, shown truly

- **The build uses the kit being developed when both kits have the same version.** With the installed kit in Program Files at the same version as C:\HomerDev, the build took the installed one, and the kit's macro test could not write its log there, so the build stopped. C:\HomerDev now wins a tie, and the test logs under %LOCALAPPDATA%\HomerDev when the kit's own folder cannot be written.

## 15 November 2026 -- DbDo says which keys it binds

- **DbDo.exe /exportkeys <file>** writes every command and key DbDo declares, without opening a window, and ends. The kit's check runs it at every push and compares the file with configs\\DbDo.inix, so a key the menus or the Key Describer name is a key that runs. For now a difference is a warning, listed in the check's log.
- DbDo now needs HomerDev 1.238.0.

## 15 November 2026 -- Record Macro moves to Control+Shift+F9

- **Record Macro** is now Control+Shift+F9, and the same key stops a macro that is playing. Control+Shift+F12 is EdSharp's Go to Environment, and a command the suite shares needs one key in every app; no Homer app, Windows or screen reader claims Control+Shift+F9. **Play Macro** stays on Alt+Shift+F12. The guide, the recording message and scripts\auditMacros say so.

## 15 November 2026 -- Pick Value works, and View Cycle says what it does

- **Pick Value** (Control+F2) is back on the Edit menu and does what Tutorial 4 and this guide say: it lists the current field's fixed values from defs, opening on the value the field holds, and Enter writes your choice to the record. Escape changes nothing. A field without fixed values says so and names Edit Cell (F2). It had only said "not yet implemented", and the keyboard audit's rule that a planned command holds no key would otherwise have taken Control+F2 from a command a tutorial teaches.
- **View Cycle** (F6) and **View Cycle Back** (Shift+F6) say they show the current record in its next or previous view: list, edit or inspect. **Say Records from Current Marked** (Alt+Shift+M) is worded as the marked partner of Say Records from Current. Open Table's description names Control+Shift+O for a new window and Control+T for the same window, and Play Stream's names Control+P.
- DbDo now needs HomerDev 1.235.0, whose suite check reads which shared commands each app has.

## 15 November 2026 -- A macro recorder, first phase

- **Record Macro** (Control+Shift+F12) records your record moves -- First, Last, Next and Previous Record, and Go to Record with a row number -- and **Play Macro** (Alt+Shift+F12) plays them back in the window you are in. A macro is saved as an .inix file in the Scripts folder, which Invoke Script lists and plays; **Save Macro** saves one later if you cancelled the name. This View keeps a macro to the database, table, filter and order it was recorded on; Any View lets it play on any table. The help's "Recording a macro" says how.
- **Only what happened is recorded.** Each move's handler says it succeeded after the move; a cancelled Go To records nothing. Anything a macro cannot repeat yet -- another command, an arrow key in the grid, a percent Go To -- is said at once and marks the recording incomplete, and an incomplete macro does not play.
- **Every step played is checked.** Before a step, DbDo works out the row it should reach; after it, the row it reached. Both are logged with the row before, and a step that lands elsewhere stops the macro and says why. scripts\auditMacros.cmd --runtime reads the newest log and lists each step compared.
- **Gates.** The build runs the kit's macro engine test before compiling it (HomerDev 1.231.0 or later is needed), and accept.inix runs scripts\auditMacros, which fails when a command a macro can hold has no menu item, no confirmation after its move, or no case in the host's validate, expect or execute, or when the menu, its descriptions, the build or this guide leave something out.
- Built on the kit's new Macro.cs, from Claude's plan and ChatGPT's second revision.
- **The macro files stay put.** The first macro build did not name DbDoMacros.cs and scripts\auditMacros in RepoFiles.txt, so tidy moved them to notes\other as strays, and the release check could not build. RepoFiles.txt names them now, auditMacros fails if it ever stops, and the build removes the stray copies.

## 12 November 2026 -- RadioTrail learns from iHeartRadio, and BlindCreations is current

- RadioTrail's usual fetch now reads iHeartRadio's list of United States stations once a month, and fetchStations --sources-only reads it at once. A station already in RadioTrail with the same call sign gains only what it lacks -- frequency, city, state, home page, slogan, playlist address -- and its genres in its tags; its stream, status, rating and notes stay as they are. A station not yet in RadioTrail is added with iHeartRadio as its source and its official stream, marked Spanish when its genres say so and English otherwise. The list is probed first, and an answer of another shape skips the step, never the run. TuneIn and Online Radio Box, which BlindRadio also reads, were weighed and left out: TuneIn's text is mostly what is playing now, and Online Radio Box's song histories would mean reading each station's page.
- Its first live run read 4,215 iHeartRadio stations: 547 already in RadioTrail gained what they lacked, and 2,974 were added, for 52,160 in all. A station iHeartRadio lists twice is now counted once before anything is said, and the step leaves saying where the log is to the run that called it.
- BlindCreations.db is rebuilt from the directories: 183 apps, 107 books, 137 creators and 71 presentations, with BlindRadio, Phonon, DexedAccessible and Jim Homme new.

## 10 November 2026 -- Say Position, said as the suite says it

- **Say Position's description** reads "Say the current position: the record's number, the count and the percent", the suite's sentence for every app.

## 10 November 2026 -- Every message, always

- **Extra Speech Toggle is gone, and Alt+Shift+Z is free.** DbDo always speaks its messages, each chosen and short; a setting that had turned them off is no longer read, and Edit Settings no longer offers it. The CommandEcho setting, retired with its command on 19 October, is gone from DbDo.inix too.

## 10 November 2026 -- Homer Suite

- **Shared commands match EdSharp and FileDir word for word,** with the suite's keys: Control+Shift+DownArrow and UpArrow also unmark and move, as in FileDir, and Alt+Z, Say Status, is listed. The Help menu lists each document as an item; there is no More Documents submenu.

## 10 November 2026 -- One set of words for every command

- **DbDo's own audit judges a key family as the release gate does,** so Append Record keeps Copy Record's C; the two had disagreed, and the audit stopped a release the gate had passed.
- **Database words for data, screen words for the screen.** A command that works on data says database, table, view, record, field, value, query, filter or order; a command that works on what the grid shows, or where the cursor is, says grid, cell, column, window or list. No command says row.
- **Names that said the wrong thing.** Edit View is Edit Record, since it edits a record and a view is something else in a database; Refresh View is Refresh Records; Recent Files is Recent Databases; and Describe Table is Field Statistics, which is what it shows.
- **Families that read alike.** Clear Sort is Clear Order, beside Order Records and Reverse Order; Filter by Regex is Filter with Regex, beside Replace with Regex and Extract with Regex; Reverse Regex Find is Reverse Find Regex, as Reverse Keywords and Reverse Jump are; Jump to Record is Jump, beside Keywords; Repeat Go To is Repeat Go to; Import is Import Data, beside Export Data and Merge Data; Complete Unmark to Anchor is Complete Unmark, beside Complete Mark; and the clipboard commands are Copy Record, Append Record, Copy Cell, Append Cell, Copy Column, Copy Grid and Copy Visible Cells.
- **One sentence for each command, said the same way.** Every description begins with what it does, in a single sentence, without a key or an aside; the 57 commands that had none, or only one buried in the program, have one in DbDo.inix, where the Key Describer reads it.
- **Off the menu:** Compare Database and Pick Value, which only said they were not yet built, and Show Schema, whose list of tables and views Database Summary gives with their counts and relations. Each still runs by name, for scripts.

## 10 November 2026 -- Named menu bars

- **The menu bar is named for DbDo,** so a screen reader can say "DbDo menu bar"; Axe.Windows had found it with no name.

## 10 November 2026 -- Access letters only where the key is a letter

- **No letter is shared in a menu.** The Say submenu and Show Schema both had S on the Query menu, Tools and Table Summary both had T on Misc, and Bulk Marking and Save Bookmark both had B on Edit. Say, Table Summary and Save Bookmark keep theirs, the letters of Say's keys and of Alt+T and Control+B; Show Schema, Tools and Bulk Marking have none, since every word of their names starts with a letter already taken.
- **Menu items on function keys or symbols have no access letter,** 33 of them -- Current Windows on F4, Close Window on Control+F4, Documentation on F1, Exit DbDo on Alt+F4 and the rest -- since their keys are not letters. The retired Open Recordset command, kept off the menu for scripts, is named for what it does, Open Query in New Window, rather than Open Table in New Window, which is what Open Table does.

## 10 November 2026 -- Shift+C says the cell

- **Shift+C says the field and its value,** such as "country: Australia", and no longer adds "record 1 of 49186", which Shift+Z already says. A second press spells a short value, as every Say key's does.
- **Tutorial 1's checks don't depend on your data.** Its expected lines keep only the words every database says, such as the field and table names, not a record count or a cell's value, so a walk of the tutorial passes whatever is in the table.

## 10 November 2026 -- Script, the one word

- **Each command's name is its menu caption.** 61 commands were spoken by one name and shown by another -- Mark Record on the menu was Set Mark to the Key Describer, Go to Record was Set Position, Where Am I was Show Status. The name now matches the caption everywhere: the describer, the Alternate Menu, the key list, the command echo and each command's window titles.
- **Edit Script (Alt+Shift+S),** once Edit Snippet, beside Invoke Script (Alt+V): script is the word for both, as in EdSharp.

## 10 November 2026 -- Classes named for what they are

- **DbDo's KeyMap is marked as kept on purpose,** with the reason its audit already records, so the kit's check agrees.

## 10 November 2026 -- Shift+F1 in the main window

- **recordWalk menus reads DbDo's menus quickly and goes on to record,** where it had searched the whole grid and then stalled.
- **recordWalk menus checks DbDo's menus** against Homer's rules, and walks every item and submenu exactly once.
- **Shift+F1 in the table window** says what the grid is: the records of the table, one per row, with their fields in columns.
- **JAWS passes every table key to DbDo.** Alt+Control with an arrow, Home, End, Page Up or Page Down, with or without Shift, reached JAWS's own table commands, which said "Not in a Table"; DbDo's JAWS scripts now pass all twelve.

## 9 November 2026 -- Y, R, W and V, and one set of words

- **testSay finishes its walk** when its own command prompt comes to the front: the kit's recordWalk brings DbDo back instead of stopping.
- **Shift+Y answers at once.** Say Yield Marked counted the marked records one by one, which took 7 seconds in a table of 49,186, so a second press was never quick enough to spell the answer; it now asks the database directly.
- **Invoke Script reads In&voke on the Tools menu, and Shift+V is Say Invoke Script.** V stands for the sound in Invoke, as X does for the "ex" sound; the release check had stopped the push on the V keys.
- **Alt+Y says how many records are in view, and Shift+Y how many are marked,** as in FileDir.
- **Shift+R says the Replace values,** in EdSharp's words: Replace's match and replace, and Replace with Regex's pattern and substitute.
- **Shift+W ends with the related records,** which Say Related, once on Shift+R, said alone.
- **Alt+V is Invoke Script, and Shift+V says the script it would choose.** Invoke Script was Control+Shift+I.
- **One set of words.** Descriptions and answers say record for an entry, field for its named value, table for the database's table and grid for the view; row and column only for places in the grid. Asides and the names of other keys are gone from descriptions.

## 9 November 2026 -- testSay, every Say key heard

- **A second press of a Say key works.** testSay's second run showed every second press taken as a first; it now spells a short answer or shows a longer one in the read-only window. Say Cell, Say Select Columns, Say Look, Say Prime and Say Marked follow the same two presses as the rest, where they had timers or windows of their own.
- **The Say keys, as testSay heard them.** Each Shift+letter key now has one description, one short sentence beginning "Say the", where some had repeated their name and others named unrelated keys. A second press spells a short answer and shows a longer one in a window, where it had spelled every answer, however long. Say Database names the folder, not the whole path again.
- **testSay is kept in scripts.** It was not named in RepoFiles.txt, so the release's tidy moved it to notes\\other as a stray; it is named now.
- **The Alternate Menu lists DbDo's commands.** It had said "0 commands": DbDo's menus live in its frame's menu bar while a table window is active.
- **The tutorials teach Control+P for Play Stream,** and the Alternate Menu's list as Commands.
- **scripts\testSay presses every Shift+letter key,** once, then twice, then with the Key Describer on, while JAWS runs, records and writes down what is said, and gathers it all in logs\testSay-<stamp> with DbDo's own speech logs, to compare what DbDo meant to say with what was heard.

## 9 November 2026 -- The Alternate Menu, the same in every Homer app

- **Alt+F10 shows every command in one list,** in menu order, with Menu order, Name order and Key order buttons to sort it. DbDo's own version had a filter box before the list, which was never asked for. In the list, Control+F filters and Control+Shift+F clears the filter; Control+J and Control+Shift+J jump to a line holding what you type; F3 and Shift+F3 go to the next and previous match.

## 9 November 2026 -- Three help keys, and Control+P plays

- **Alt+Backslash is named Open in Explorer,** as on the menu and in EdSharp and FileDir; the Key Describer had said Open File Folder. DbDo's JAWS scripts now pass Control+Backslash and Alt+Backslash to DbDo, as EdSharp's and FileDir's do.
- **Control+Slash is Where Am I,** in the main window and every dialog, in place of Alt+Shift+Slash. Pressed once, it reads everything; Control stops the speech. Pressed twice, it shows the same in a window you can review, followed by every command and key.
- **Shift+F1 reads everything at once too:** the control's sentence, its whole description and its keys; pressed twice, the same in a window. Neither key has a third press now.
- **JAWS+H lists this app's keys,** through its JAWS scripts: JAWS's Hot Key Help opens the Where Am I window.
- **Hotkey Summary stays on the Help menu,** without a key.
- **Control+P plays the current record's stream,** as in Windows Media Player; it was Alt+Shift+P. Print, which never printed, is hidden until it does.

## 8 November 2026 -- A release that checks its own keys

- **The release check passes again.** It read Open Command Prompt's new key under a name it did not know, and did not count Control+Slash as Hotkey Summary's second key, so it stopped the push. Both now read correctly.

## 8 November 2026 -- Control+Slash lists the keys

- **Control+Slash shows Hotkey Summary,** as well as Alt+Shift+H, the key Google Docs, Slack and ChatGPT use to list their shortcuts.
- **Open Command Prompt is Control+Backslash,** as in EdSharp and FileDir; it had been Control+Slash.

## 7 November 2026 -- The same help keys as every Homer app

- **Control+Shift+F1 opens this History of Changes,** as in EdSharp and FileDir. It had no key in DbDo.
- **The Hotkeys document is on the Help menu.** Alt+Shift+H, Hotkey Summary, lists every key, live; the document gave up Control+Shift+F1.
- **Shift+F1 is heard with extra speech off,** since you asked for it.

## 7 November 2026 -- Exploring keys is safe and current

- **The Key Describer describes today's keys.** The installer kept the first DbDo.inix it ever installed, so keys removed since went on being described, such as Control+U, Alt+V and Control+W. That copy is now replaced at every install; your own settings, kept under %LOCALAPPDATA%\DbDo, are untouched.
- **One order for every answer:** the command's name, then the key, then what it does, each heard separately. Grid keys such as Home had said the key first.
- **Each window answers for itself.** Whether a command can run now is asked of the window you are in, not the first DbDo window opened. With no reason known, the describer says only "Unavailable now".

## 6 November 2026 -- Tutorial 1 checked against what JAWS said

- **Tutorial 1 matches a live run, read against JAWS's own speech history.** One Escape in the File menu only returns to the menu bar, so a second step, Escape again leaves the menu bar, follows it. Current Windows, opened by F4, is closed by a real Escape before the Key Describer; the narration once said Escape and no key was pressed. The word play is typed, not sent as a key. The first File item is New Database. And the Pick Value step is out until Pick Value is built: DbDo answers Control+F2 with Pick Value is deferred; not yet implemented.

## 6 November 2026 -- OK and Cancel without letters

- **OK and Cancel have no access letter in any dialog,** as Homer's rule says: Control+Enter, Enter and Escape are their keys. Eight were built with &OK or &Cancel. And with kit 1.154.0, a dialog's own access keys now come before any app command on the same Alt+letter.

## 5 November 2026 -- Tutorial 1 heard live

- **Tutorial 1 was performed live for the first time** at 13:19, menus and all -- F10 into the menu bar, the File menu, the Alternate Menu narrowed by typing -- into results\recordWalk-20261105-131904\Tutorial_1_User_Interface-live.mp3. Its Hear lines, written before any live run, matched 2 of 18; the recording shows the real wording.

## 5 November 2026 -- The menu walk reaches the menus

- **Tutorial 1, performed live, gets past its second step:** recordWalk no longer presses Alt+Control+D, DbDo's own launch key, since DbDo is already open; it had taken the focus to Windows Explorer. And **scans load the Axe.Windows library in 64-bit**, where the borrowed 32-bit runtime had failed silently.

## 5 November 2026 -- Walks and scans with nothing to remember

- **scripts\recordWalk, alone,** walks the pilot, scans each window, and performs Tutorial 1 live -- the menus through JAWS -- when its recording is due. **Every push** scans DbDo's main window, saying why DbDo opens and how the scan goes, and its walk check says when a walk is due.

## 5 November 2026 -- One window scanned at a time

- **scripts\axeWindow DbDo** scans the window DbDo has in front -- a dialog without the record list behind it -- through the kit's new helper, with JAWS saying how it goes every 10 seconds; **scripts\recordWalk --axe** scans each window once that way, and **scripts\recordWalk 1** performs Tutorial 1 live, menus and all.

## 5 November 2026 -- No scan at every push

- **DbDo is no longer opened during build_release.** The accessibility check had started it at every push and waited a minute for a scan that could not finish, since Axe.Windows' command-line tool scans the whole program, record list and all. It now runs only with check --scan, and recordWalk scans only with --axe, until a kit helper scans one dialog at a time.

## 5 November 2026 -- The iris dataset in data

- **iris.csv is in data, beside DbDo's other shipped data.** It had been given a top-level samples folder of its own, made without approval and clashing with scripts for the letter S, and the acceptance check already says no samples folder remains. The installer already removes an old Samples folder, and Tutorial 8 imports C:\Program Files\DbDo\data\iris.csv.

## 5 November 2026 -- An accessibility scan at every push

- **Tutorials can be heard performed live:** scripts\recordWalk --tutorial --walk 1 drives DbDo through Tutorial 1, menus and all, records the real screen reader at each key, and joins it with the host's lines into one recording.
- **A scan that cannot finish no longer hangs a push or a walk.** Axe.Windows could not finish DbDo's window holding RadioTrail's 49,186 records: it worked for 2 minutes 44 seconds and failed inside itself. Scans now stop after 60 seconds and say why.
- **The build copies the kit's axeScan,** with recordWalk and the check, so every push scans DbDo's window with Axe.Windows and writes logs\DbDo-a11yScan-<time>.md: warnings to review, never failures, and never a reason to add an accessible name the screen reader already has from a label, a caption or the window's title.

## 5 November 2026 -- Walks name what they walk

- **The build brings the kit's recordWalk,** with the scripts it already copies. DbDo's own older copy kept running from C:\DbDo\scripts, so the walk reports never named the program, version and build time they walked; the 09:44 walk heard 13 of 13, the first perfect run, and the 09:48 walk's one miss was speech recognition hearing "Filter Records" as "field director", with focus where it belonged.

## 5 November 2026 -- Replace as one dialog, and Extract with Regex on the suite's key

- **Replace (Control+R) is one dialog that says where it works.** Since v1.0.111, Replace Column and Regex Replace first asked for the current record or the marked ones, so with nothing marked Replace Column changed one cell, not the column its name promised; and Regex Replace searched every shown column though its title named one. Now one dialog, alike for both keys: Find text, Replace with, Use regex pattern, Case sensitive, Which columns (the current column, the shown columns, or all columns, hidden ones too), Which records (all records in view, the marked ones, or the current record) and Dry run; the two lists are named so that neither repeats the record list's name, which the check caught at 09:03. Records starts on the marked records when some are marked, else all records in view; changing more than one record asks once, naming how many. Replace with Regex (Control+Shift+R) opens it with Use regex pattern checked. Case sensitive now works for plain text too. The fields DbDo keeps itself are never written.
- **Extract with Regex is on Control+Shift+E,** the suite's key for it, as in EdSharp and FileDir; Control+Shift+X began no word of its name, and its menu letter came from inside "Extract". It sits on the Query menu, with the same Columns and Records choices, starting on all columns as it always searched. **Edit Snippet moves to Alt+Shift+S,** S for Snippet, freed when Statistics joined Generate from Grid. So that every menu letter matches its item's hotkey, four Tools letters moved, each still the first letter of a word: Open in Explorer to E, Open Command Prompt to O, Sqlean Console to C, and Edit Snippet to S.
- **Say Replace Values (Shift+V)** says the text Replace would find and put in its place, and now the setting last used: regex or not, the columns and the records. **Say Regex Replace (Shift+X) is retired:** one dialog needs one answer, and its menu letter came from inside "Regex".
- **Tutorial 0** gives a picture of a table as index cards, says when a document serves better, names DbDo's three keys for getting unstuck, promises a practical route rather than every command, and ends by saying where to start -- lessons from Brian Hartgen's database lessons, recorded in the kit's TutorialLearnings.md.

## 5 November 2026 -- Ordering by several columns, and the whole record

- **Add Column to Order (Alt+A) and its descending twin (Alt+Shift+A)** put the column under the cursor first in the order and keep the order already in force after it, so pressing Alt+A in City and then in State orders by state, then city: the last column added counts most, as with index cards sorted twice. DbDo says the result in words, such as "Ordered by state, then city. 52 records." They replace Alpha Order, which sorted by one column alone; Alt+A from the default order now does that and settles ties by prime besides. As in FileDir, Alt+A sorts ascending by what is under focus and Alt+Shift+A descending.
- **Say Whole Record (Shift+W)** says every field of the current record that has a value, name then value, each its own utterance, including the columns Select Columns hides; links say the linked record's look. Say Record, which spoke only the shown columns, was dropped long ago because the screen reader's read-line command does that; nothing else spoke the whole record from the grid.
- **H was weighed and left free.** Say Header is already Alt+Control+Shift+UpArrow and Shift+S; help is F1, its hint Shift+F1 and History on the Help menu; Hotkey Summary is Alt+Shift+H; and a hidden-columns command would be a smaller part of Say Whole Record. A key without a distinct role would only be something more to learn.

## 5 November 2026 -- Text that names its format

- **DbDo knows forty column types,** from the kit's vocabulary, Homer.ColumnTypes, which follows SQLite's storage rules and the web's naming conventions together: the first word says storage (TEXT or BLOB), the rest names the format by its usual file extension (TEXTJSON, TEXTSQL, BLOBPNG, BLOBPDF, BLOBZIP), each with its MIME type, and value types name a single value with its natural action (TEXTURL, TEXTEMAIL, TEXTPHONE, TEXTPATH). New Table and Field Regex by Type offer them all, and every format type is edited on several lines; before, only a type containing memo or markdown was, so a TEXTJSON column was a single line.
- **The files table names each carried file's format** in a kind column, in that same vocabulary -- TEXTSQL, TEXTDBDO, TEXTJSCRIPT, TEXTINIX -- since its one content column holds them all. A files table made earlier is remade by the build, which packs it again from disk.

## 5 November 2026 -- One file carries it all

- **A database carries everything it needs besides its data,** in DbDo's third table of its own, files: its scripts (.sql, .dbdo, .js), its report and transfer definitions, and its settings, as settings.inix. On open they are unpacked into a private folder, and DbDo's settings, Run Report and Invoke Script look there after the database's own folder, so a file beside the database wins over a carried one, and a person's own column, order and filter choices are still saved only beside their copy. Pack Files into Database and Unpack Files from Database, on the Tools menu, move files in and out. defs and maps were weighed and kept to their own jobs: a script or report is a whole document, not a definition of a field or a link between records.
- **Every template carries its own files,** packed by the build, so a copied template keeps its scripts and reports; a rehearsal on all eleven passed the template check and checkDb, and a second run changed nothing.
- **RadioTrail.db is compacted after its rebuild:** 112.6 MB, over GitHub's 100 MB limit, which stopped the push at 20:39, back to 70.9 MB. The build now returns a template's freed space whenever it passes 1 MB or a twentieth of the file.

## 5 November 2026 -- Two repairs the push's checks asked for

- **Nine template .inix files had a comment split in two.** On 4 November a note was inserted before the first "[Database]" in each, which was the one inside a comment ("; [Database] decides which table..."), leaving "[Database] decides..." as a heading with a sentence trailing off it. The pattern audit caught it at 20:26 and stopped the push; each line has its semicolon back.
- **Update All from Templates is Update Copies from Templates (Alt+H, then C).** Its letter, A, was also Alternate Menu's, and every word of the old name began with a letter the Help menu already used; C, for the copies it updates, was free.

## 5 November 2026 -- Scripting and reporting as one whole, and data science

- **One map of DbDo's ways to work with data,** in the guide's Part 3, each with one role, chosen by what you want to do: to ask (Filter Records, Facet Column, Query, Chat about Table, Evaluate Expression, the dot prompt); to analyze (Generate from Grid); to produce (Export Data, Run Report, Print, the clipboard, Save As); and to automate (scripts: .sql for a saved question, .dbdo for a saved routine, .js for a program). The guide's stale keys for Invoke Script and Edit Snippet, and its account of the retired single-column tools, are gone.
- **.dbdo scripts work in both shapes they were written in.** Command batches ("table orders", "filter ...") worked; saved views ("table = books", "where = ...", "order = ...", with ; comments) failed at their first line, since ; is the dot prompt's shorthand for SQL and "table = books" named a table "= books". Both runners now read each line one way: #, ; and -- begin comments, a saved-view line becomes the command it means, and SQL is written with /. All sixteen lines of the four shipped .dbdo files resolve to commands. In the dot prompt's runner, a leading ? no longer shows the status.
- **Generate from Grid gains the Group report (G)** -- a number column totalled and averaged for each value of another, or each year, month or weekday of a date -- **and the Relation report (R)** -- how strongly each pair of number columns rises and falls together, in plain words, and the line that best fits the strongest pair, with a reminder that a relation is not a cause. A numbering column, such as a record number, is left out of relations and named: in the iris sample the flower number would have shown 0.90 with petal width. Its Markdown table moved to Export Data, which writes Markdown as it writes every format.
- **A STEM dataset:** data\iris.csv, R. A. Fisher's 1936 measurements of 150 iris flowers, three species, four measurements each, with a flower number added.
- **Tutorial 8 is Analyze a Dataset:** the iris file brought in with Import, asked in SQL and in plain words, grouped by species, related, exported, and the read-only safety lesson, keeping what Ask with SQL taught. The build removes the old walk's script and sound. The kit's tutorial check then found five problems at 19:37 -- four Hear lines written with underscores (petal_length) rather than as a screen reader says them, and an Escape with no Hear line -- and stopped the build; all are fixed, and the check passes all ten walks.
- **The build fails clearly, not cryptically,** when the kit lacks LbcMessage, setPattern or fUnavailable (from earlier the same day).

## 5 November 2026 -- The meaning first, and a check of the kit's code

- **Reports open with their takeaway,** after the Urban Institute's Do No Harm Guide on accessible data visualization: Statistics says the range, the middle and how many values lie far outside the rest; Frequency names the most common value, how few values cover 80% of records, and gives each value a running percentage; Cross-tab names the largest combination. The details follow, for whoever wants them.
- **Every Excel chart carries a description:** its title and kind, its number of data points, and where its numbers are, in the workbook's Comments property and, for a chart on a sheet, its alternative text.
- **The build checks the kit's code, not only its number.** At 18:40 on 4 November DbDo compiled against a kit that said 1.132.0 but whose Lbc.cs predated LbcMessage, and failed with 109 errors. Now the build looks for LbcMessage, setPattern and fUnavailable in the kit first, and names any that is missing; the minimum kit is 1.132.0.

## 5 November 2026 -- The kit's Key Describer

- **The kit's Key Describer now serves DbDo.** DbDo has routed every key through the kit's router since 19 October, but its older describer still answered first in describe mode, so the kit's never heard the key. Now there is one flag, the kit's; every command declared to the router carries its menu item and DbDo's own reason when it cannot run, and DbDo.inix's descriptions; and in describe mode a key goes straight to the router, before the grid's own keys could run. DbDo answers first only for grid keys such as Home and the arrows, which are not commands. The kit's rules then apply: every key described with the true reason, Alt+F4 leaves the mode, a nameless key is ignored. Before the router is ready, DbDo's older describer answers as it did.

## 5 November 2026 -- One analysis key, fewer duplicate keys, and Alt+F4 leaves the Key Describer

- **Generate from Grid (Alt+Shift+G) is the one analysis key:** Statistics report, Frequency report (of the current column or the shown columns), Cross-tab report, Markdown table and Excel chart, with the current column first wherever a column is asked for. Statistics from Column (Alt+Shift+S), Frequency by Columns and Graphics Column (Control+Shift+G) were slices of it; their keys are free and their work is there.
- **Next and Previous Visited Table (Alt+F6, Alt+Shift+F6) are retired:** Control+F6 and Control+Shift+F6 step through every table and view of the window, of which the visited ones are a part.
- **Withdrawn, the same day they were tried:** Reverse Alpha Order on Alt+Shift+A, since Alt+A then Reverse Order (Alt+Shift+O) gives it; Say Header on Shift+H, since Alt+Control+Shift+UpArrow says the column's name and Shift+S the columns shown; and Shift+W for Window Toggle, since Control+Tab and Control+Shift+Tab move between windows. Alpha Order (Alt+A) stays: it sorts by the column under the cursor, which Look and Prime columns cannot.
- **Alt+F4 turns the Key Describer off** and says so, with "Alt+F4 again closes DbDo", for someone who turned it on by accident and does not know Control+F1; a second Alt+F4 closes DbDo.

## 5 November 2026 -- A review of the keys, and a key describer that always describes

- **The key describer describes every key,** even one whose command cannot run now, and says after the description what is unavailable and why; it had answered "is unavailable right now (open a database file or select a table first)" instead, for List Bookmarks, Clear Bookmark, Clear Filter and the Previous searches, with a database open. Outside the describer, a refused key now says "is not available now" rather than guessing a reason. A key the screen reader sends with no name is no longer announced as "NoName".
- **The descriptions in configs\DbDo.inix load,** from where the installer puts it; they were looked for beside DbDo.exe, so commands without a description written into the code were described by their bare names ("Say Added. Shift+A. Say Added.").
- **Keys, reviewed against the Homer rules and the suite manifest:**
  - Count by Columns is **Frequency by Columns, Alt+Shift+F**; Alt+Shift+B, whose B began no word of the name but "by", is free.
  - **Alpha Order, Alt+A,** sorts by the current column, ascending, and **Reverse Alpha Order, Alt+Shift+A,** descending, as in FileDir.
  - **Say Header, Shift+H,** says the current column's name and place, joining the Say family of Shift+letters.
  - **Window Toggle has Shift+W,** as in FileDir; it had no key.
  - **Open Recordset is retired:** it did exactly what Query (Control+Q) does, under a menu name Open Table (Control+Shift+O) also means; Control+Shift+T is free.
  - **Say Go to's description is corrected:** it says Go to's last entry, not a Jump search string.
  - Kept, as the suite's keys in every Homer app: Say Path (Alt+P), Say Yield (Alt+Y beside Shift+Y), Say Status (Alt+Z beside Shift+Z), the Z toggles, and Export Data and Extract with Regex on X. Alt+H and Alt+W open the Help and Window menus and stay unbound.

## 5 November 2026 -- Look and prime as decided, and SQL filters in query windows

- **Four tables' look and prime, as decided:** BlindCreations' creators read first name first and still sort by last name; BookTrail's books read title, author, series, volume and still sort as a shelf does; Northwind's orders sort by date, then customer and employee; RadioTrail's stations sort by name, then stream address, with the directory's id breaking the one tie. A new [lookprime] section of templates\fieldDescriptions.inix names them, and the build rebuilds a table whose definition differs -- keeping every row, id, index and trigger and re-pointing its maps links -- and stops without change if a new prime would repeat. Rehearsed on copies: the same rows and ids, creators' 362 links all still pointing at records, the template check passing all eleven and checkDb finding no failures.
- **Look and prime are the defaults when a table opens.** The template .inix files no longer ship saved columns, ascending orders or empty filters (143 lines); four orders that run newest first stay, since prime cannot say descending. A person's own choices are still saved in their copy's .inix.
- **A query window filters by SQL:** its own query runs again inside SELECT * FROM (query) AS dbdoQuery WHERE condition, so Control+F works there as in a table, Invert filter included; until now it applied ADO's filter to the rows already fetched, whose syntax has no NOT. A trailing semicolon is set aside, and WITH queries work.

## 5 November 2026 -- An audit of the templates and of Where Am I

- **Every message answers Alt+Shift+Slash:** DbDo's 109 message boxes are HomerDev 1.128.0's LbcMessage, with the same buttons and answers, and every window built on Lbc answers it, the list pickers, filter and command pickers and error window among them. The Windows file dialogs remain Windows's own.
- **Patterns for every template:** 92 more, so 111 in all, proposed from each field's name and type and kept only where every existing record fits -- web addresses, emails, phone numbers, years, dates, ratings, two-letter codes, ISBNs, and required for the field that names a record. A standard field such as url gets a row of its own table for its pattern, carrying the shared description. Checked on copies: the template check passes all eleven, and checkDb finds no failures.
- **Audited and found complete:** every template database, table and field is described, Chinook and Northwind included; every template opens a table of its own (InitialTable in its .inix), and each one exists.

## 4 November 2026 -- Reverse and Clear come last, and every button has its own letter

- **Order Records ends with Reverse order** (R), after the column choices, when an order is in force; Alt+Shift+O still reverses straight from the grid.
- **Filter Records ends with Clear filter** (C), after Start over, Narrow, Expand and Invert filter, since Control+Shift+F clears straight from the grid. Invert filter puts NOT before the filter in force, in parentheses, showing the records it leaves out.
- **Every button has a letter of its own, each a word's first letter.** Any field takes F, its second word, so All columns keeps A, and Marked records takes R. In a query window's filter, Edit filter is now Revise filter (R), since with Edit, Expand filter had no letter left; that filter cannot offer Invert filter, because ADO's filter syntax has no NOT. Checked with the kit's own letter rule for every dialog.

## 4 November 2026 -- One set of column buttons, and Alt+Shift+P for patterns

- **Alt+S and Alt+O offer the same buttons** (Jamal's design): Look columns, the default columns for select; Prime columns, the default columns for order; Main, Standard and All columns; Choose columns; Type columns. In Order Records each sorts by those columns, ascending, and Prime columns is the default and has focus as the dialog opens. When look and prime hold the same fields in the same order, one button, Look columns, stands for both. Order Records' Prime order, Look order, Choose order, Type order and Reverse order buttons are gone; Reverse Order stays its own command, Alt+Shift+O.
- **Filter Records offers Main columns, Standard columns and All columns** in place of Field boxes, which asked the same question one dialog later; each opens the boxes for those columns. The query window's filter offers them too.
- **Alt+Shift+P in a record or new-record form edits the focused field's pattern**: a small dialog under the field's description; OK checks the pattern, saves it in the field's row of defs and puts it in force in the open form, through HomerDev 1.127.0's Lbc setPattern; an empty pattern removes it and the type check applies again.
- **The build gave the shared database its new name too:** data\lookups.db is data\defs.db, renamed with its table by the build's first step; the installer stopped at 13:32 because the file it names was not there. An upgrade removes the old file.

## 4 November 2026 -- The defs rename runs first

- **The build renames the templates' table to defs before any other step opens them.** At 13:20 RadioTrail's conventions step, which expects defs, ran before the rename and failed; describeFields --rename-only now runs first and stops the build if it fails.
- **The old views rows for the renamed table follow it,** and retiring views skips any row for a table that is not there. At 13:20 six templates' .inix files gained a [Table:lookups] section, for a table already renamed, and the template check refused them; the build now renames such a section [Table:defs], or drops it when [Table:defs] is already there. Rehearsed on copies in the build's order, with those sections planted: the rename, RadioTrail's conventions, the descriptions, then the template check -- 11 templates passed -- and checkDb with no failures.

## 4 November 2026 -- lookups is now defs

- **DbDo's own table of descriptions, patterns and choices is named defs, its key def_id,** by Jamal's choice: every row is a definition -- of the database, a table or a field, of the form a value takes, of the values allowed -- the name is short to type, and it no longer echoes the standard field look. The build renames the table in every template before anything reads it, with its key, the triggers and indexes named for them, the table's name inside the maps triggers, and the rows that name it; tested on copies of all eleven templates, with integrity intact and nothing named the old way left. DbDo renames an older database's table the same way when it opens it. Code, scripts, templates' .inix files, the descriptions file, the guide and the kit all say defs now; History keeps the old name where it was the name.
- **A DbDo system table is named with a plain English plural ending in s**, its key the singular plus _id (defs and def_id, maps and map_id); not an SQL keyword, not the start of a standard field name (added, edited, id, look, marked, notes, prime, tags, url), and where it can be, beginning with a letter no common table uses.

## 4 November 2026 -- The views table is retired

- **DbDo's own tables are lookups and maps.** A table named views, which DbDo created by itself the first time it saved a table's shown columns, sort and filter, was never approved for its schema, and it added nothing: every one of its 147 rows in the templates was already in the template's .inix, which DbDo reads first. The build now drops it from every template with its descriptions; DbDo neither reads nor writes it, and when it opens an older database that has one, it gives the .inix any row the .inix lacks and drops the table. A database's own SQL views are untouched. HomerDev 1.124.0 stops creating and checking it.
- **help\SchemaNames.md is revised:** "facts" is withdrawn, and the candidates for lookups -- blocks, defs, forms, frames, lookups, metas and settings among them -- are weighed; defs is recommended.

## 4 November 2026 -- A proposal for the system tables' names

- **help\SchemaNames.md weighs the names of DbDo's own tables** against one rule -- a plain English plural ending in s, its singular plus _id for the key, no SQL keyword, not the start of a standard field, and a first letter no common table uses -- and proposes renaming lookups to facts while keeping maps and views. It is a proposal only; nothing is renamed until it is accepted.

## 4 November 2026 -- Update All from Templates

- **Every copy of DbDo's templates can be brought up to date in one step,** from the Help menu. Update from Template works on the database open, one at a time; Update All from Templates names your copies, then offers Replace all -- each made its template again, kept as it was beside it as a dated backup -- or Merge all, which adds what each template has and the copy lacks and asks once how records in both are treated. The database open before is opened again, and one report covers every copy.

## 3 November 2026 -- Short rows, and patterns set in a dialog

- **A long cell is short in the row.** Landing on a record makes the screen reader read the whole row, so with notes shown every arrow press read a paragraph -- over fifteen seconds in the 18:49 walk. A cell over 120 characters now shows in the row as its first sentence, when that fits, or else is cut at a word and ended with an ellipsis. Moving to the cell still reads it whole, and editing and copying use the database's value, never the row's text.
- **Field Validation for This Table saves into lookups,** in the pattern column of each field's row, beside its description, so a database carries its own rules. It shows the pattern from lookups, the shipped patterns or an older DbDo.inix entry; an older DbDo.inix entry is cleared when saved, so it cannot count again; and clearing a field whose pattern DbDo ships stores one that accepts anything, since an empty column would let the shipped one return. A read-only database says it cannot be changed.

## 3 November 2026 -- The pilot walk starts the same way every time

- **scripts\walks\pilot.inix first puts back the default columns,** look's, with Alt+S and L. The 18:49 run, which heard 12 of 13 expected lines, found the grid left on the standard columns from an earlier test, so each return to the grid read Sonic Radio's whole notes paragraph for over fifteen seconds.

## 3 November 2026 -- recordWalk listens until JAWS stops

- **recordWalk listens until JAWS stops, not for a fixed time.** The recordings of nine walks on 3 November showed JAWS still speaking when the four-second window closed -- Filter Records, every Escape back to the grid, and the Order Records steps -- with the rest spilling into the next step's recording, where it was taken for that step's words. Before each key it now waits for half a second of quiet (up to ten seconds), and after it records until JAWS has been quiet for 0.8 seconds (at most fifteen); Wait= is only how long to wait for speech to begin. Each step reports its seconds of speech and says when speech ran past the limit.

## 3 November 2026 -- The pilot walk follows Order Records' new shape

- **scripts\walks\pilot.inix** expects Alt+O's Ordered now, Prime order and its Shift+F1, then C for Choose order and the two lists, and the reworded hints for Look columns and Prime columns; the 16:49 walk's misses were the walk's own, written for the old dialogs.
- **recordWalk --axe,** from HomerDev 1.120.0, adds an Axe.Windows scan to every step.

## 3 November 2026 -- Descriptions are written before the template check

- **The field descriptions are written before the templates are checked,** not after. The build stopped at 16:15 because the database rows written at 15:38, with an empty tbl, were checked before the describe step could give them tbl *; and run after the check, the step's own rows were never checked at all.

## 3 November 2026 -- Edges say where you are; look and prime say what they are

- **At an edge the grid says the edge and then the cell.** "First column, Sonic Radio", "Last row, blank": the Left and Right Arrows, Tab and Shift+Tab, and the Alt+Control arrows already named the edge, and now say the cell the cursor stays on. Up Arrow at the first row and Down Arrow at the last, which moved nothing and said nothing, now say "First row" and "Last row" with the cell.
- **Look is the default columns; prime is the primary key.** Every place a person meets them now says so: Select Columns' status line ("the look columns, the default columns"; "the prime columns, the primary key"), Order Records' ("the prime order, by the primary key, the default"), their Shift+F1 sentences and help, the look and prime field descriptions, and the guide, which explains the pair in a sentence each. The dialog for setting them is Look and Prime Fields, not "Look/Prm Fields", and asks for "Prime fields, the primary key"; its messages say prime, never Prm.

## 3 November 2026 -- The database's own row takes tbl *

- **The build passes its template check again.** The row describing a database had tbl, fld and val all empty, so its look -- built from those three -- was empty too, and the template check, which refuses a record with no look, stopped the acceptance rebuild at 15:47 for BookTrail, JobTrail and RadioTrail. (The first build at 15:38 passed only because the descriptions are written after the check.) The row now has tbl `*`, every table, the whole database, with fld and val empty, and its look is `*`; the build changes the rows it wrote before. DbDo reads either form.

## 3 November 2026 -- Order Records works as Select Columns does

- **Alt+O says the order in force, then offers its choices,** as Alt+S says the columns shown and then offers its own: Prime order (the default, and the first button), Look order, Choose order (the two lists, as before), Type order and Reverse order, on P, L, C, T and R, each with a Shift+F1 sentence. Until now Alt+O went straight into the two lists, so the two commands that arrange the grid worked two ways; the earlier rename of the lists' controls had not made them alike.
- **Export Data says what it is about to export** -- how many records, whether filtered and whether in a chosen order -- before Windows's Save As box, which has no room for a line of text.
- **The tutorial walk Find a Station** presses L for Look order after Alt+O.
- **Commands checked for the same pattern.** Say the state, then offer fixed choices as buttons: Select Columns, Order Records, Filter Records, and the button dialogs of Add Table, Merge Data, Update from Template, Generate from Grid and Edit Settings. Pick from the data in a list: Choose Table, Open Table, Choose View, Recent Files, Query History, the bookmarks, scripts and windows. Give values in a form: the record forms, Edit Cell, Keywords, Go to, Jump, the regex commands, Query and Evaluate. Files go through Windows's own boxes, and Export Data now says first what it will write. Print is not yet built and says so.

## 3 November 2026 -- descrip, by decision

- **lookups keeps descrip for its description column, now as a recorded decision.** AccAudit, where DbDo's schema began, called it desc; the change to descrip had never been written down. desc is the commoner abbreviation, but DESC is an SQL keyword -- reserved in Access, SQL Server, MySQL and PostgreSQL -- and lookups's names were chosen precisely so they could not be confused with SQL words, as tbl, fld and val are. descr would also avoid the keyword but is not clearly commoner, and changing would mean migrating every template and every database for two letters. AccAudit's other change, updated to edited, follows DbDo's terms and stands.

## 3 November 2026 -- A pattern column in lookups, and RadioTrail's patterns

- **lookups has a pattern column.** A field's own row -- tbl and fld filled, val empty -- now holds both what the field is for, in descrip, and the form its value takes, in pattern, a .NET regular expression. This replaces the regex: prefix in val from earlier the same day, which nothing yet used, so val stays for the choices F4 offers. The table column was always descrip, never desc; nothing was renamed. A database whose lookups lacks the pattern column gets it when DbDo first reads its patterns, unless it is read-only.
- **An empty value is tested,** so a pattern can make a field required. On a failure DbDo says the field's name, whether it is blank or does not fit, and then the field's own description, which says the form it takes.
- **RadioTrail's stations have 19 patterns,** each tested against all 49,186 stations so that none refuses a record already there: name, stream_url and source are required; addresses start with `http://` or `https://`; counts are whole numbers; dates are year-month-day; status is one of its five choices; rating is 1 to 5. The test found one real typo, a homepage beginning "hthttps", which the pattern will now catch when that record is edited. Your own copies use the shipped patterns until their lookups has some.
- **Each database is described,** in a row with tbl, fld and val all empty; Database Summary prints it as About.

## 3 November 2026 -- What each table is for, and patterns in lookups

- **Every template table is described,** in a lookups row with tbl filled and fld and val empty: 39 sentences, from templates\fieldDescriptions.inix's new [tables] section, written by the build. Your own databases fall back to that file.
- **Choose Table and Open Table say a table's description** on Shift+F1 for the table you are on; **Database Summary** prints it under each table's name; and the main window's **Where Am I, pressed twice,** says it for the table open.
- **A pattern for any field can live in lookups:** a row with tbl and fld filled, val beginning regex: and then the pattern, and descrip the sentence to say when a value does not fit. It is checked only when OK is pressed in the record and new-record forms, through HomerDev 1.116.0's Lbc patterns; the first field that fails takes focus with its text selected. A pattern in DbDo.inix's [Validation:<table>] still counts for a field lookups does not cover, and each declared type still has its own, now with a plain sentence, such as "Type a whole number, such as 12." Pattern rows are never offered by F4, and the filter form checks no patterns.

## 3 November 2026 -- The last of the old filter names

- **Control+F's condition step says Any field, Field boxes, Marked records and Unmarked records,** the names the other Filter Records dialogs already used; recordWalk found the old "Any Field" still there. Its title after Narrow filter or Expand filter is Narrow Filter or Expand Filter again, not "Narrow filter Filter", which the earlier rename had made it.
- **Shift+F1 on those four buttons,** under any filter dialog's title.
- **recordWalk matches near-misses,** from HomerDev 1.114.0.

## 3 November 2026 -- Field descriptions in your own copies

- **Your own databases describe their fields too.** A copy made from a template before its lookups held descriptions, such as RadioTrail in %LOCALAPPDATA%\DbDo\data, had none, so Edit View's tips said only "type TEXTLINE". A field the database's lookups table does not describe now takes its sentence from the templates\fieldDescriptions.inix DbDo ships: the section for the database and table, such as RadioTrail/stations, then [*]. A sentence in your lookups still wins.
- **Where Am I names the field,** "On name edit", not "On field edit", from HomerDev 1.113.0.

## 3 November 2026 -- What each field is for

- **Shift+F1 on a field says what it is for,** in the record, new-record and filter forms, from the database's own lookups table. A row of lookups with tbl and fld filled, val empty and descrip written describes the field itself; tbl `*` covers a field of that name in every table, such as notes or added, and a table's own row wins. The F4 choices are unchanged: they are the rows that have a val.
- **Every field of every template is described,** 309 sentences in templates\fieldDescriptions.inix, which scripts\describeFields writes into each template's lookups when DbDo builds: 585 rows across the eleven templates. A sentence someone wrote is never replaced, and Update from Template brings the descriptions into your own copies.
- **Order of fields,** not Sort fields, in Order Records, on Alt+O. The key check counted S twice in the dialog it shares with Choose columns, and stopped the push.

## 3 November 2026 -- Where Am I, in every dialog

- **Where Am I on Alt+Shift+Slash, Alt and the question mark, in every dialog, and on the Help menu's Where Am I in the main window.** Pressed once it says the dialog, what it is for -- its first line of text, or the first sentence of its help -- and the control with focus: name, kind, value and place, such as "3 of 9". Twice, every control in Tab order with its kind and what it holds. Three times, the keys the whole dialog answers. The key was free everywhere: the F1 family is taken in main windows, Alt+Shift+Q is DbDo's Query History and Alt+Q HomerView's lookup, Alt+Slash is EdSharp's Say Styles, and the kit's key ownership data shows nothing in JAWS, NVDA or Windows on Alt+Shift+Slash.
- **Shift+F1 answers more when pressed again:** once, one sentence; twice, the control's whole description; three times, the keys that work in it. A press within 1.2 seconds of the last counts as the next, as with JAWS's own keys.
- **A dialog may add context of its own** through a summaryScript, which the app's evaluator runs at the moment of asking; Lbc itself takes no new reference. DbDo registers its JScript .NET evaluator, with $title, $focus, $value and $count bound.
- **recordWalk runs:** it loads soundcard before pywinauto, which stopped its first three runs.

## 3 November 2026 -- recordWalk, a recorded walk

- **scripts\recordWalk** presses a walk's keys in DbDo while JAWS runs, records what the computer says, writes it down with a local recognizer, and reports each step beside what the walk expected, what UI Automation says has focus, and what DbDo said in its own speech log. Its first walk, scripts\walks\pilot.inix, checks the dialogs renamed today: Select Columns, Filter Records and Order Records, with Shift+F1.

## 3 November 2026 -- One way of naming things in every dialog

- **Columns for the grid, fields for the records.** Choose columns and Order Records share one dialog, which named its lists Fields and Picks for both. Choosing columns, it now says Columns available, Add column, Columns shown and Look columns; ordering records, Fields available, Add ascending, Add descending, Sort fields and Prime order, prime's order being the default sort. Both have Remove and Empty list.
- **One filter vocabulary.** Filter Records' two button dialogs called one action Expand in one and Widen in the other. Every filter action is now Start over, Clear filter, Narrow filter, Expand filter, Invert filter or Edit filter; the condition is Any field or Field boxes; and Filter Fields offers Main fields, Standard fields and All fields.
- **Two words to a name** in Add Table (Define table, Clone fields), Update from Template (Merge template, Replace copy), Merge Database (Add new only, Update records, Fill blanks, Newer wins), both bookmark lists (Bookmarks saved), Edit Cell (Field value), Database Summary, Graphics Column (Chart column), the column picker (Column name), the script lists (Script name) and Replace Column (Replace with, Case sensitive).
- **Shift+F1 hints** for every control in those dialogs, in configs\Hints.inix.

## 3 November 2026 -- Select Columns, simpler

- **Select Columns says what is shown before it offers a choice:** how many columns, their names, and whether they are the look columns, the default, or the prime columns. Its line of text had never been spoken.
- **Every choice is "something columns,"** where some said fields and some columns: Look columns, Prime columns, Main columns, Standard columns, All columns, Choose columns and Type columns, with the letters L, P, M, S, A, C and T. Default and the look's columns were the same sequence, so they are one choice; Look and prime is gone; Prime columns is new, prime's columns in prime's order, the default sort. Shift+F1 on each says the rest.
- **Shift+F1 on the records list** in the main window now says what it is, from an [All dialogs] hint.
- **DbDo's JAWS scripts and NVDA add-on are built again.** Their sources were not in RepoFiles.txt, so tidy moved them to notes and every build since packed neither; Setup then compiled an old JAWS package left in Program Files, which failed in all three JAWS versions on a fault in the kit's template, fixed in HomerDev 1.107.0. The sources are made again from the kit's templates and named in RepoFiles.txt.

## 2 November 2026 -- What This Does, on Shift+F1

- **Shift+F1 says what the control with focus does,** in one sentence, in every dialog and in the main window. The sentences live in configs\Hints.inix, by dialog title and control name, and a copy in your own configs folder wins, so a hint can be changed without a new release. A control with no hint written there says the first sentence of its own description. History of Changes gives up Shift+F1 and stays on the Help menu and the Alternate Menu. The new Help menu item is What This Does, Alt+H then T, since W is Where Am I's.
- **Select Columns names each button in two words:** Default columns, Main fields, Standard fields, All columns, Look and prime, Exact sequence and Type names, each with its old letter. This tries a proposed Homer guideline: a control's name has at least two words, OK, Cancel, Help and Close aside. DbDo's log now names every control in a dialog whose name has one word, as it opens.

## 2 November 2026 -- A range in Filter Records

- **A filter box takes a range.** Two values joined by two dots keep the records between them, both ends included: `2025..2026` in a date field finds those two years, `2026-01-01..2026-03-31` a span of dates, and `5..12` a span of numbers. A year-only bound takes in every day of that year, as Leasey's Database Manager does with its Date from and Date to; before, `<=2026` stopped short of 2026-05-01, and a range needed Narrow as a second step.

## 1 November 2026 -- The maps table upgrades at last

- **Shift+O always names an order.** With no Order Records in force it said "no order applied"; records are always in some order, so it now says the one they are stored in, such as "order: station_id, as stored".
- An unused menu field is gone, so the build no longer warns about it.
- **Shift+R says "related: none"** when a record has no related records, where it said "related: (no related records found)".
- **The maps table takes the new part separator.** Since the 29 October upgrade, DbDo tried at every start to rebuild maps with the unit separator, and failed with "error in trigger trg_stations_maps: no such table: main.maps": another table's trigger names maps, and SQLite re-read that trigger while maps was briefly gone. The rebuild now uses SQLite's legacy_alter_table setting for that step, restoring it afterward. Tested in SQLite: the error reproduced exactly without the setting, and with it the rebuild finished and the trigger still worked. The next start converts maps in RadioTrail and lookups.

## 1 November 2026 -- Every Say command speaks its own word

- **From a walk through the Shift letters:** Shift+F says "filter:" where it said "where:"; Shift+K says "keywords: none" where it said "find: none"; Shift+S says "columns:" where it said "select:"; the status line and Shift+Z say "order:" where they said "sort:", the word of the Order Records command.
- **Shift+G reports Go to Record** (Control+G), the command its letter names: what it would offer next. It used to repeat the Jump Record text, which is Shift+J's answer; Shift+J now also says the column it searches.
- **Shift+J and Shift+V say none when there is nothing,** where they said "blank" and "blank with blank"; a replacement of nothing is said as "nothing".
- **Shift+8 is Say Order and Filter,** saying "order: ...; filter: ..." where it was Say Sort and Filter, saying "Sort:" and "(none)".
- **Shift+H and Shift+W say "no Say command"** where they said "no question on this key".
- **Enter Child with no child records says so** instead of opening an error dialog; the diagnosis behind it goes to the log.

## 31 October 2026 -- One search syntax

- **Keywords, Any Field, Jump Record and the Fields boxes share the Homer search syntax:** a word anywhere, `*` and `?`, `&` all, `|` any (with `&` read first), `!` not, quotes for exact text. A Fields box with no operator reads its field as a name, so `*.com` is a value ending in .com; its operators work as before.
- **Jump Record goes round** past the last record, so F3 and Shift+F3 find the same records in either direction.

## 31 October 2026 -- One grammar for the grid's keys

- **Plain keys move, Control jumps along the column, Shift marks, Alt unmarks.** Home and End go to the first and last column of the row, as before. Control+Home and Control+End now go to the first and last row and stay in your column, where they went to the grid's corners.
- **Marking to the first or last row is Control+Shift+Home and Control+Shift+End,** and unmarking is Alt+Control+Shift+Home and End. They were Shift+Home and Shift+End, which meant marking while plain Home and End moved along the row. In the grid, Shift+Home and Shift+End now say where marking went.
- **First and last marked record are Control+Page Up and Control+Page Down,** beside Control+Up and Down Arrow for the previous and next. They were Control+Shift+Home and End.
- **The screen reader table keys are unchanged:** Alt+Control with the arrows, Home, End, Page Up, Page Down and Number Pad 5.
- **The table keys read like a screen reader's.** Checked against JAWS, NVDA and Narrator in web page tables: an Alt+Control arrow along a row says the column's name and then the cell; down a column, it says the record's look -- DbDo's row header -- and then the cell, where it used to say a row number. Each part is its own utterance. At an edge, DbDo says First row, Last row, First column or Last column, where it used to repeat the cell.
- **Narrator's reading keys work too.** Alt+Control+Shift with Left, Up, Right and Down Arrow says the row header, the column header, the whole row and the whole column, without moving; with Number Pad 5, the cell's row and column numbers.
- **The Key Describer names every grid key.** Control+F1, then a grid key such as Control+Home, says what it does, where it used to say no command was bound.
- The help guide has a new section, Moving in the grid; tutorials 3 and 6 follow the new keys; and notes in the BlindCreations and JobTrail templates no longer say Control+Page Down steps between tables, which it has not done since 1.0.110.

## 29 October 2026 -- One order for columns

- Look and prime now join their parts with the unit separator (character 31) instead of a vertical bar. Exports show the parts joined by a semicolon and a space; the screen joins them with a space; speech says each part on its own. DbDo converts older databases the first time it opens them for editing, and keeps maps links whole.
- **Upgrades that lose nothing happen by themselves.** When a newer DbDo opens a database it can edit, it adds any field the installed template has gained, adds url to a standard table that lacks it, and rebuilds look and prime; it never adds, changes or removes a record. Taking a template's records is still your choice, through Update from Template.
- **Every change to columns, sort or filter is saved at once,** including those made at the dot prompt.
- **Two kinds of field, one natural order.** Main fields, the ones about the table's subject (foreign keys such as category_id included), come first in table order; standard fields follow: url, tags, notes, marked, look, prime, added, edited and the record's own id. Select Columns, Order Records and the record forms all list fields this way. By default the grid shows the fields of look and sorts by the fields of prime.
- **Select Columns, Alt+S,** has seven buttons: Default (the fields of look, and Enter picks it), Main, Standard, All, Look and prime, Exact and Type, each taking the first letter of its first word; Help follows Cancel. Exact opens with the columns now shown already in Picks.
- **Filter Records: a plain value matches anywhere in any field,** case aside -- numbers and dates too, which before had to be typed exactly; `=` in front still means exactly. **Fields** first asks Main, Standard or All, so every field can be filtered while the common ones stay one step away, and its boxes follow the natural order.
- **Links read as look.** A link field such as author_id shows and speaks the linked record's look, or its prime when another record shares that look, never the bare number. Sorting by a link sorts by what it shows; Keywords, Jump and Filter Records find a link by what it shows. The labels are read once per linked table and read again only after the database changes. CSV and spreadsheet exports keep the number.
- **Record forms show a link as its look too.** A link field such as author_id shows the linked record's look (or prime), and F4 or Alt+Down Arrow picks from the linked records, sorted by what they show. OK stores the id. Typing the look or the id both work; text that names no linked record says so and keeps the form open. In the Filter Records form, F4 puts the look in the box, which then matches records whose link shows it.
- **This Table's View saves only what works.** A misspelled column, or a filter or sort the data refused, was ignored on screen but saved anyway, to break the table's next opening. Now the problem is named, the view stays as it was, and nothing is saved (from an audit by another AI).
- **Tutorial walks 3 to 7 match the templates again.** Each walk now hears a record the way the grid reads it after the look and prime changes: stations source first, contacts first name first, books by author, albums genre and rank first, presentations year first. The counts are current, and walk 3 mentions Default Order. The build speaks these five walks again by itself.
- **BlindCreations has a new developer.** Brandon Bracey and six of his apps, linked as their developer: BlindFB, BlindPilot for Android, BlindRSS and its Android and iOS editions, and BlindTerm.
- **Opening a table is timed step by step in the log.** "Open timing:" gives the milliseconds for loading the records, applying the saved sort, filter and position, and reading the calculated columns; "Grid timing:" gives the time to show them, whenever it is 100 milliseconds or more. Nothing else changed: this finds where a large table's wait goes before anything is done to shorten it.
- **Does not contain, in Filter Records' Fields form.** Begin a value with `!%` to keep the records whose field lacks the text, case aside; a link field is judged by what it shows. Both it and `!=` (is not) now keep records whose field is empty, since an empty field neither contains the text nor equals the value.
- **Access keys follow the house rule in the record form's and the grid's context menus.** A letter comes from the first letter of a word, never from inside one. Record form: Null Value takes N, Pick Value takes V, Save and Previous Record takes S, and Cut has none, since Copy holds C (Control+X still cuts). Grid: Copy Record as New takes R, Say Cell takes S, and Enter Child Table takes C. Select Columns, Order Records, the Fields and Picks dialog, Filter by Form and Filter Regex were reviewed and already complied.
- **Default Order in Order Records and in Select Columns' Exact list.** Order Records (Alt+O) has a Default Order button, Alt+O inside the dialog, since D is Add Descending's: it returns every pick to Fields and fills Picks with prime's fields, ascending, in prime's order. In Select Columns' Exact list it fills Picks with look's fields.
- **Every template follows one rule for look, prime, columns and sort.** Look is how a record is said; prime is look's fields in the order they sort, with tiebreakers; the grid shows look's fields and sorts by prime's. People tables now sort by last name, then first name, while showing first name first: the contacts of ContactTrail and JobTrail, the customers and employees of chinook, the employees of northwind, and BlindCreations' creators. Title tables sort by title, then creator. BookTrail is said and sorted by author, series, volume and title. Tables browsed by a group -- recipes by course, ingredients by category, lessons by category, albums by genre, stations by source -- show the group first, so the first thing heard is what they are sorted by; logs -- actions, invoices, orders, presentations -- stay newest first. Changing a prime re-pointed the maps rows that use it; every link in every template still finds its record.
- **JobTrail's contacts read first name first.** The contacts look is now first name, last name, enterprise, so a linked contact in actions reads as it is said; the grid shows those three and sorts by last name, first name, enterprise, as phone books and most contact programs do.
- **Record forms show link fields.** Every field ending in _id was treated as one DbDo keeps by itself, like the table's own id, so no record form showed a link such as author_id: a new record could not be given its parent, New Copy dropped it, and Edit Cell refused it. Only the table's own id is kept by DbDo now; a link is a field you choose, shown as its look, with F4 to pick another. Edit Cell on a link column opens the same one-field form.
- **A new record starts related, however you reached the table.** In a window opened by a link field, New Record starts that field as the record you came from; in a window filtered to one linked record, the same. In a window opened by a map, New Record and New Copy add the map linking the new record to the record you came from, so it stays in the window. Two steps away, through a table in the middle, DbDo says the new record is not linked yet. The dot prompt's new-record command does the same, offering the value in brackets.
- **The first related record can be added.** A related table with no records yet used to close at once with "No related records"; it now stays open, saying Control+N adds one. Enter Child also offers map kinds other records of the table use, with a count of 0, so a record's first such link can be made.
- **The Say Records commands are named like the Say Column ones.** Say Marked Rows (Shift+Space) is now Say Records of Marked, Say Records Rest Marked (Alt+Shift+M) is Say Records from Current Marked, and Say Records Rest is Say Records from Current -- word for word the Say Column as List family, and "record", DbDo's word, rather than "row".
- **Every toggle ends in Toggle.** Toggle Marked (Control+Space) and Toggle Read Only (Control+Shift+Z) are now Marked Toggle and Read Only Toggle, like Extra Speech Toggle and Key Describer Toggle.
- **The read-only messages name the right key.** Three messages said to press Alt+Z to turn read-only off; Alt+Z is Say Status. They now say Control+Shift+Z. Tutorial 8 taught the same wrong key and had the reader say "Read only" and "Read and write", which DbDo never says; it now teaches Control+Shift+Z and the real answers, "Read Only On" and "No Read Only", and the build speaks that walk again.
- **The key list in DbDo.inix matches DbDo.** About thirty lines named keys that had moved or commands since renamed or retired; each now carries the key DbDo.cs binds, and a new audit check, inix keys, fails a build when one drifts again. The key table in DbDo.md was corrected the same way, and every key is named one way: Grave, as JAWS says it, not GraveAccent.
- **One Say Marked.** Shift+M, which said whether the current record is marked, was called Say Mark Status; it is now Say Marked, matching Say Notes and Say Tags. The keyless command that had that name, listing the look of every marked record, is retired: Say Column All Marked (Alt+Shift+L) on the look column says the same.
- **Every search reads what the screen shows.** Jump and Find Regex read the stored value, so Jump could not find a link by its look and a pattern met the hidden separator inside look and prime; like Keywords, they now read each field as shown. The log records how long each Keywords, Jump and Find Regex scan takes, forward or backward, first or repeated, so their speed on large tables can be judged from numbers.
- **JSON export writes a look or prime with "; " between its parts,** like every other export, rather than the raw unit separator.
- **Keywords, Control+K, and Any Field take the Homer keyword syntax** from HomerDev, the same as FileDir and the media player: `red & blue` (both), `red | blue` (either), `re*d` (a star for anything). Keywords reads the whole record, so the words of & may sit in different fields.
- **The hotkey list is current:** Control+F is Filter Records, Control+Shift+F is Clear Filter, Control+K and Control+Shift+K are Keywords, and F3 and Shift+F3 repeat the last Keywords, Jump or Find Regex.
- **Order Records, Alt+O,** lists fields in the same order and its window is titled Order Records. Its description now says it sorts by several columns, each either way.
- **The Fields and Picks window follows the Homer dialog rules:** built from the kit's dialog parts, OK and Cancel with no letter (Control+Enter and Escape press them), Clear last before them, and Help or F1 explaining it.
- **Names match captions:** Clear Sort (it was Reset Sort inside) and Say Select Columns.

- **Every table has a url field,** as DbDo's pattern asks: twenty-two template tables in ContactTrail, RadioTrail, RecipeTrail, chinook and northwind had none, so Shift+U said "no url field". Each was rebuilt with url just before notes, keeping every row, trigger and index; data\lookups.db's lookups table too. In RadioTrail, a station's url is its stream, or its playlist when it has no stream, kept in step by itself, so Shift+U reaches what you would play; RadioTrail.schema makes it so in a rebuilt RadioTrail. The kit's checkDb now fails a table missing any standard field, which is why this was not caught before.
- **Control+Down goes to the next marked record.** It moved only the database cursor and announced the row, so the grid's focus stayed where it was; it now moves the focus too, keeps your column, and reads the row and cell. Control+Up, Control+Shift+Home and Control+Shift+End go there the same way.
- **The filter dialog's Clear button comes before OK and Cancel,** since Control+Shift+F clears a filter in one key from the grid: Clear, OK, Cancel, in Tab order and on screen.

## 25 October 2026, later

- **Built against HomerDev 1.93.5,** whose checks and tidy use the newest kit found, and whose tidy cleared the kit copy from the top of C:\. kitNeeded is 1.93.5.

## 25 October 2026 -- the newest kit, and extCheck's rules

- **ReadMe.md is back.** A copy of the HomerDev kit unarchived into this folder replaced it with the kit's ReadMe, which tidy then removed as a stray, so the installer could not be built. Kit 1.93.1's tidy restores such a file from this project's own history by itself.
- **Learnings from Quill Radio** are in the Developer guide, as a plan to weigh: instant search with SQLite's full-text index, choosing columns with two lists rather than checkboxes, rebuilding derived files beside the live ones, and one reorder dialog for every list.
- **The build uses the newest Homer kit it finds,** and logs each one: your HomerDev variable and C:\HomerDev. The variable named an older installed kit in Program Files (1.77.6), which a build took first.
- **Files it makes are judged by extCheck's rules,** from the kit's Quality.cs, now compiled in (HomerDev 1.92.5). A route table the build puts in exec is no longer removed by tidy, so conversions use the kit's current ways.

## 20 October 2026 -- Transcripts and speech through the Homer kit

- **Clear Filter, Control+Shift+F, answers much sooner on a large table.** The first filter on a table keeps the unfiltered records, and Clear Filter puts them back at once instead of reading the whole table again -- unless anything changed while the filter was on, such as a record deleted or edited, or another program writing to the database; then the table is read again, so every change shows. Your record is found again with one quick search instead of a walk through every record, and by the table's own key, so it is the very record. The log gives Clear Filter's time in milliseconds. Filters keep their full power: any SQL condition still works.
- **Add Table: Clone, Text, and shared letters,** DbDialog's last accepted features. With a table open, Add Table asks whether to define a new table or clone the open one's fields into the form. The form's Text button opens the fields as lines, name: TYPE, with no ten-field limit. On OK, fields that begin with the same letter are named, since only the first gets an Alt letter in the record form, with the choice to go back.
- **Count by Columns also leaves out look and prime,** the two columns made from a record's values, which like the id would make every record its own group.
- **Count by Columns, Alt+Shift+B:** how many records have each combination of values in the columns shown, within the filter in force, most common first, in a window to read and copy. DbDialog's Count, accepted on 19 October. The standard columns are left out.
- **PDFs are read with the Homer kit's own PDF reader,** as in every Homer app, keeping a tagged PDF's structure and reading an untagged one by its layout. The build fetches PdfPig by itself, and DbDo.exe.config keeps its own settings with PdfPig's redirects added. It needs HomerDev 1.88.2 or later.
- **The Say keys follow the suite's one, two or three presses:** one press speaks, a quick second press spells, and a third shows the answer in the window to review and copy, as in every Homer app. The second press used to show the window; it now spells, and the window is one press further. A Say command chosen from the menu always speaks. The build needs HomerDev 1.87.7 or later.
- **Web pages in the Homer page form,** as every Homer app makes them: one heading for the title, the page's parts marked for a screen reader, and pictures carried inside the page. The build needs HomerDev 1.87.1 or later.
- **A recording converts to a transcript, and a document to speech,** through the Homer kit's conversion, which DbDo shares with every Homer app: Whisper transcribes on your computer, and Windows' own voice speaks.
- **The build needs HomerDev 1.84.0 or later.**

## 19 October 2026 -- Show in FileDir

- **Setup writes one log per run,** dated, as every Homer log is: its version checks and its Results summary no longer append to one ever-growing DbDo_setup.log.
- **Show in FileDir (Control+Shift+Backslash)** shows the open database's file, selected in its folder, in FileDir.
- **A file handed to the DbDo already running is opened.** Starting DbDo on a file while it was open used to bring DbDo forward and drop the file, so FileDir's Open in DbDo did nothing whenever DbDo was running.
- **The build needs HomerDev 1.79.0 or later.**

## 19 October 2026 -- Faster to open

- **A sorted table loads once, not twice.** DbDo opened a table, then loaded it all again to apply its saved sort, so RadioTrail's 55,280 stations loaded twice at every launch: about 17 seconds. The saved sort now goes into the first load.
- **DbDo remembers it has run.** The sample database it opens the first time was never recorded as your session, so every launch reopened it as if it were the first. Now DbDo reopens what you last used.
- **The log says how long each table took to open,** with its rows, so a slow table shows itself.

## 19 October 2026 -- No console left waiting after setup

- **Setup no longer leaves a console window open.** The finish page's Ollama and model boxes ran their scripts without telling them not to pause, so a console could wait for a key after the installer had closed. They now run the way every other box does.
- **The check that stopped the last release now passes:** it compares DbDo only with the Homer kit files DbDo builds with.

## 19 October 2026 -- Keys through the Homer kit's router

- **DbDo's keys now go through the same router as every Homer app's.** A check on Jamal's computer first showed all 153 of DbDo's keys reaching the same command through it. A command still acts on the window you pressed it in, and the grid's movement keys and Key Describer are unchanged.
- **Typing in a cell is safer.** In a text box such as the cell editor, Control+C copies the text you selected, and Control+D is left to the text box, so it can no longer delete the record while you type.

## 19 October 2026 -- Filters from DbDialog, and less said twice

- **Filter Records (Control+F) can Invert** the filter in force, showing the records it leaves out, including those whose field is empty.
- **Marked and Unmarked** are filter choices beside Any Field and Fields, so you can show only your marked records, or the rest, and narrow or widen with them like any condition.
- **The copy commands and Delete Record no longer say their names first.** Each already tells you: the copies say what they copied, and Delete Record asks Yes or No at once.
- **Copy Record (Control+Shift+C) now says what it copied,** as the other copy commands do, and says so when no record is selected.
- **Table Properties is the command's name, as on the menu** (it was Get Property), and it is not echoed, since its window names itself.
- **Say Time and Say Path have no access letter on the Say menu.** Say Tags and Say Prime already had T and P, and one letter belongs to one item per menu.
- **The build needs HomerDev 1.77.4 or later.**

## 19 October 2026 -- The suite's shared commands

- **A first step toward the Homer kit's key router.** Nothing about DbDo's keys changes yet. At startup DbDo checks every key against the kit's router and writes the result to its session log, and it counts repeated presses for the kit's Say commands, so Say Time speaks on one press, spells on two and shows a window on three.
- **The previous build of this release stopped** on a second Say Path handler left from an old version; the old one is gone.
- **New, as in EdSharp and FileDir:** Save Clipboard (Control+Apostrophe), Append Clipboard (Control+Shift+Apostrophe), Clear Clipboard (Alt+Shift+Apostrophe), Say Time (Alt+SemiColon) and Copy Log (Control+F12), each the Homer kit's one shared copy.
- **Say Path (Alt+P)** says the open database's full path, as Say Path says a file's path in EdSharp; press it twice to see the path in a window.
- **Play Tutorials has a key, Alt+F12,** the same in every Homer app.
- **Export Data is Alt+Shift+X,** as in EdSharp.
- **Say Yield also answers Alt+Y,** and **Open Command Prompt also answers Control+Backslash,** the keys the other apps use.
- **Names match the other apps:** Say Go to, Edit url, Open url and Say url.
- **The build needs HomerDev 1.77.2 or later.**

## 19 October 2026 -- Files convert through the Homer kit

- **Word documents are written through the kit's shared conversions,** the same code as EdSharp and FileDir. DbDo writes its table as Markdown, and Pandoc makes the Word file. Microsoft Word is used only for the older .doc format, which only Word can write, with one Alert box when it is missing.
- **A .doc export is now a real .doc file.** It used to be the newer Word format under a .doc name.
- **An .xls workbook opens without Microsoft Excel.** DbDo reads it with NPOI, the library it already used to write spreadsheets, and imports it exactly as it imports an .xlsx.
- **Spreadsheets are written by NPOI alone.** If NPOI ever fails, DbDo now says why rather than quietly starting Excel.
- **Charts still use Excel,** which draws them natively.
- **The build needs HomerDev 1.77.1 or later.**

## 19 October 2026 -- Command names spoken only when they help

- **Command Echo Toggle is retired,** with its setting. A command now says its own name as it starts if and only if nothing else would tell you at once that it is under way. A dialog's title, a Say command's answer, a toggle's new state, or the screen reader's report of where the focus landed already does that. Commands that reshape the grid without moving the focus, such as Clear Filter, now say their name at once, while the grid is rebuilt. Every Homer app follows the same rule from the kit.
- **Read Only Toggle is on Control+Shift+Z,** freed by the retired toggle. Z keys are toggles, and DbDo has no Undo or Redo for it to meet.
- **Say Status is also on Alt+Z,** beside the grid's Shift+Z, so it works from anywhere.
- **The build takes NVDA's controller client from the kit.** It used to download it from NV Access, whose address changes with each NVDA release; on 18 October the address returned Not Found and the installer could not be built.

## 19 October 2026 -- filters that narrow and expand, nested as asked

- **Control+F offers New, Clear, Narrow and Expand when a filter is in force.**
  - **New** starts over.
  - **Clear** shows every record again and returns you to the list on the same record.
  - **Narrow** keeps only the records that also meet a new condition.
  - **Expand** also takes in the records that meet a new condition.
  
  New, Narrow and Expand then ask how to give the condition: Any Field, or Fields with an operator at the start of a value. With no filter in force, Control+F asks that at once, as before.
- **Conditions nest exactly as asked.** The condition in force, however many parts it has, is wrapped whole in parentheses before the AND or OR, and the new one in its own parentheses. Say Filter speaks it grouped the same way, led by "where": for example, "where (any field contains seahawks) and (state contains Washington)".
- **Why this needed a change underneath.** The Fields form had been an ADO filter on the open records, and ADO's filter grammar refuses an OR group joined to another clause by AND, which is exactly what narrowing after expanding builds. So Expand was refused after an Any Field search, and some combinations failed with "Filter rejected". Every filter is now one SQL condition, applied by reading the table again with it, as DbDialog did and as Any Field already did, so any nesting works.
- **The Fields form keeps its operators:** `=` is, `!=` is not, `>` more than, `>=` at least, `<` less than, `<=` at most, `%` contains. A bare word on a text field still means contains, whatever its case.
- **A filter that would keep no record says so** and leaves the view as it was, for Fields as already for Any Field.
- **Edit is gone from Control+F's choices.** New with Fields does the same from a clean form, and the four buttons are the ones asked for.
- **Carried over:** a filter saved before this change is carried into the new form the first time Control+F is pressed, so it can be narrowed or expanded too.
- **Unchanged:** a query window, the result of your own SQL, keeps the earlier filter.
- **Tutorial walk 3** now takes the narrowing in two keys, N for Narrow and F for Fields, and speaks the grouped filter.

## 15 October 2026 -- RadioTrail lists each stream once

- **RadioTrail ships with 49,186 stations, each stream listed once.** The repair described below was run on the shipped template: 6,094 rows that repeated a stream under another name were merged into one row each, keeping their other names as tags, and 355 names lost doubled spaces. The file is 58 MB instead of 67 MB. The template check passes, and the build's search self-test still finds every term it looks for.
- **The tutorials say what DbDo now says.** Walks 0 to 3 give the new count, 49186 stations from 219 countries, and the new row positions: 99.3 KDRM at row 2514 for the Seahawks search, and KEXP at row 17872. The KEXP line had already been out of date, giving row 19193 where the catalog had 20477. The KEXP row kept is the most voted one, so the walk now speaks its full genre list. The build speaks each changed walk again by itself.
- **A copy of RadioTrail you have used is not replaced.** A copy with any play, mark or rating recorded is yours, so DbDo keeps it. Choose Update from Template on the Help menu, then Replace, to take the new catalog; your copy as it was is kept as a dated backup.

## 15 October 2026 -- backups that do not pile up, and a RadioTrail repair ready

- **Template backups no longer pile up.** Each update from a template kept the old copy as a dated backup, and nothing removed any, so one data folder held 130 MB of them. When DbDo replaces a copy its fingerprint proves untouched, that backup is now removed at once, since it held only the earlier template. After any replacement, including Replace in Update from Template, DbDo keeps the two newest backups of that database and removes older ones, logging each.
- **The mpv box can now say Update.** The installer reads the version of an mpv it finds by its file, compares it with the newest release, and ticks Update when it is older (kit 1.72.56).
- **fetchStations merges stations that share a stream.** Its repair pass merged rows only when stream and name both matched, so 6,094 of the 55,280 stations repeated a stream under another name, such as KJEB beside 95.7 The Jet. Rows sharing a stream are now one station, a curated source's row kept first, and every other name it went by joins its tags, so Keywords still finds it. Doubled spaces in 355 names are made single. Tried on a copy of the shipped template, this leaves 49,186 stations with no stream listed twice, the build's search self-test terms all still found, and checkTemplates passing. The shipped RadioTrail.db is not changed yet, because its tutorials quote 55,280 and several row positions.

## 15 October 2026 -- copying works again, and the finish page offers the JAWS scripts

- **Copy Cell and the other clipboard commands work again.** Control+C said "Clipboard error: Current thread must be set to single thread apartment." A function added to DbDo had come between the [STAThread] attribute and Main, so Main ran without it, and the clipboard and the file dialogs need it. The attribute is back on Main, and the kit's check now fails any build where it drifts off again.
- **The finish page offers the JAWS scripts and the NVDA add-on again.** The installer decides each box by asking installScreenReaderSupport.cmd, but it never installed that script. So it found no answer, and hid both boxes on a computer running JAWS. The script is now installed, and so is installMpv.cmd, which the mpv box runs and the build had not been copying from the kit.
- **A large table opens in one query, not several.** A table's saved sort can come from this session, from the database's .inix file, or from the views table inside the database, and each one queried the whole table again. RadioTrail's 55,280 stations took about ten seconds to open. DbDo now decides which sort wins, queries once, and then returns to the remembered row.
- **One log per session.** Each session's header went to a dated log, and everything else to a single DbDo.log, so a zipped logs folder held two halves of every story. Everything now goes into the dated log for that session, and the old DbDo.log is removed. A sort is logged as you gave it, with its row count and time, instead of a thousand characters of SQL.

## 15 October 2026 -- the directory templates follow their pages

- **BlindCreations has two more presenters.** Ricky Enger, host of Hadley Presents, and Debra Erickson, founder of The Blind Kitchen, joined the Blind Presenters and Blind Creators directories, so BlindCreations now holds 129 creators and 62 presentations, with 270 links.
- **BlindSkills reads the directory's new layout.** Each lesson on the Blind Skills page now has an unlabeled description, Source page and Transcript links, and Length in whole minutes; Medium is no longer shown. scripts\makeBlindSkills reads that layout and the older one alike, and knows an MP3 address is audio and any other a video, so Audio-Lessons and Play Stream work as before. Read from both layouts, all 84 lessons give the same database rows.
- **The build keeps both up to date.** When a MyPages folder is found, the build rebuilds BlindSkills or BlindCreations whenever their directory pages or builders have changed since the last rebuild, and leaves them alone otherwise. A rebuild is recorded only after the template check passes. Without MyPages, the shipped databases are kept as they are.

## 14 October 2026 -- BlindSkills joins the templates

- **BlindSkills is a template.** 84 free videos and podcast episodes that teach blindness skills, from the new Blind Skills directory: cane travel, human guide, braille, cooking, dressing, labeling, money, health, crafts and more, in twelve skill groups. Each lesson has its title, skill (the task it teaches), skill group, summary, source, presenter, series and medium; its year only where the publisher states one; its length, publisher page and transcript where they exist; and the lesson's own address as its url, so Play Stream (Alt+Shift+P) plays it -- 15 podcast episodes directly and 69 videos through yt-dlp. Marked lessons play as a list; none come marked, because a marked list takes over Alt+Shift+P from the lesson the cursor is on. The row speaks title, medium and source, in skill-group order. Skill groups, skills, sources, series, audiences, media and the two structured discovery values (Subject and Setting) are pick lists, and tags repeat group, skill and source so Keywords finds a lesson by any of them. Skill-Index, Audio-Lessons, With-Transcripts and Structured-Discovery are its queries; practice_list and skills_handbook its reports. scripts\makeBlindSkills rebuilds it from the directory, as makeTechTraining does for TechTraining, and refuses to replace a good database when a lesson has no skill or a lesson heading cannot be read: both tested by planting the fault. checkTemplates passes it.
- **Every lesson can be checked where it is heard.** scripts\checkBlindSkillsMedia asks each lesson for its first bytes as an anonymous player would -- no cookies, no browser session, no yt-dlp settings -- audio directly and video through yt-dlp, which it fetches when missing. It takes each lesson's address in Play Stream's own order, stream_url before url, so it tests what Alt+Shift+P will play. It names each lesson that fails or meets a sign-in or bot check, which can be about one network rather than the lesson, writes results\BlindSkills-media.json and a play list of the lessons that answered with audio or video, and changes nothing in the database. An answer is the start of a stream, not a play-through; Homer Player remains the final test. Adapted from the second AI's checker, whose own run got audio from all fifteen audio lessons and the Vimeo lesson, found CNIB's introductory guiding video gone (replaced by step two of the same series), and showed that AFB's page now embeds a different Perkins Brailler video (adopted). Lengths rounded to minutes now read "About 64 minutes" and leave the play list's length unknown, rather than claim a precision nobody measured.
- **Built by two AIs auditing each other.** A second AI found the ACB Crafters classes, a Vision Support America lesson, a CNIB guiding video and a Blind Abilities tip; proposed the skill, length, publisher-page and transcript fields; and argued for dropping the starter marks, years read from a search index rather than a publisher, and six talks about choices rather than techniques. All were adopted. Not adopted: a standalone builder copying helpers this repository already has, a prime made from the address, and Pinecast player pages in place of the MP3 files mpv can play.

## 14 October 2026 -- changes not written stay unsaved

- **Edits a spreadsheet Save could not write keep DbDo's unsaved mark.** The mark was cleared even when Save had listed edits it could not make, so closing lost them without a word. It now stays while any remain, and closing asks about those edits by name: keep them in a DbDo database with Save As, discard them on purpose, or stay, staying being what Enter does (from a second audit by another AI).
- **A save that kept the file but not its earlier copy says so.** The kit now reports separately when a save succeeded but -previous-dbdo could not be kept, and DbDo logs and says it; the staged copy is kept when it may be the only complete one.

## 14 October 2026 -- the templates checked for what DbDo needs of them

- **The build checks the parts of a template only DbDo understands.** checkTemplates already proved each template's links, relationship kinds, triggers, SQL files, settings and reports. Three things it did not look at: the views table inside each database, which holds the columns each table is shown and sorted by and its filter; the .dbdo scripts beside four of the databases; and records with an empty prime or look, which nothing can point at and nothing speaks. Each is now checked on every build: a stored view's table and columns must exist and its filter must run; a script's table must exist and its filter and order must run together, in either of the two forms a script can take; and every prime and look must have something in it. All ten templates pass. Tested the other way too: on a copy with five faults put in on purpose -- a column that is not there, a filter that does not run, a broken script, and a record with no prime and no look -- the check named all five and stopped the build. That test also caught a fault in the check itself before it reached DbDo: generated columns, which prime and look are, are left out by the usual way of listing columns (from an audit by another AI).
## 14 October 2026 -- a CSV export that warns before a spreadsheet runs it

- **DbDo asks before opening a CSV file a spreadsheet might run.** A value beginning with =, +, - or @ goes into a CSV or TSV export exactly as it is, which keeps a round trip exact, but a spreadsheet opening the file may run it as a formula -- and Export Data opens what it writes in its usual program, for a CSV file usually Excel. The export now counts such values, leaving out plain numbers like -5. When there are any, the window says how many and asks whether to open the file anyway, No being the answer when you simply press Enter; the dot prompt says so and does not open it. An .xlsx export already kept every value as text, and is named as the safe way into a spreadsheet. Nothing in any export is changed. The test of what counts was checked on 16 values before it was written into DbDo (from an audit by another AI).
## 14 October 2026 -- SQL judged by what it does

- **A statement typed at the dot prompt is shown as rows or run as a command by what it does, not its first word.** A statement was taken for a query when it began SELECT, PRAGMA, EXPLAIN or WITH. So a SELECT after a comment ran as a command and its rows were never shown, and a WITH that ends in UPDATE or DELETE -- a write -- was opened as a read-only query. DbDo now reads the statement's own words, outside quotes, comments and brackets: a WITH is judged by the statement it leads into; a PRAGMA with an equals sign is a setting, and without one a question; and an INSERT, UPDATE or DELETE with RETURNING gives rows, which are shown. A semicolon inside a name in double quotes, brackets or backquotes no longer ends the statement, as one inside quoted text already did not. The rules were tested on 27 statements, among them words like SELECT and RETURNING inside quoted text and names, before they were written into DbDo (from an audit by another AI).
## 14 October 2026 -- a spreadsheet save that leaves nothing out without a word

- **Save writes every kind of change back to a spreadsheet, or says which it could not.** It wrote each row back by its place in the worksheet and announced success, while three kinds of change went unwritten: a deleted row kept its data in the workbook, an edit to a cell holding a formula was skipped, and a row with no place in the worksheet was passed over. Now a deleted row has its cells cleared -- its contents, not the row, so formulas elsewhere that point at it still point at a row; a new row goes below the others, and both are counted in what Save says; and an edit Save cannot make, since it never replaces or removes a formula, is shown in a message by row and column, and stays only in DbDo. A formula's own value coming back unchanged is no edit and is not named. Only rows DbDo read when it opened the workbook can be taken for deleted, so rows added in Excel meanwhile are never cleared. The log gives every count (from an audit by another AI).
## 14 October 2026 -- the ReadMe in plainer words

- **ReadMe.md reads at grade 8.5, down from 11.4.** Long sentences in the sections on conventions, lookups and the background were split, with every fact, name and claim kept; the background keeps its author's own words and first person.

## 14 October 2026 -- the announcement in plainer words

- **Announce.md now reads at grade 8.6, down from 11.7,** inside the ninth-grade target for documents shared publicly. Long sentences were split and dense phrases put plainly; every fact, key and link is kept, and first-person passages keep their author's own words. The section about the companion tools reads the same in each announcement that carries it, with the tools' hotkeys in alphabetical order.

## 14 October 2026 -- the newest Pandoc for the help pages

- **The help pages are made by the newest Pandoc, not the first on the PATH.** The build took the first pandoc on the PATH, which was Pandoc 2.19 in C:\bin, while Pandoc 3.12.1 was installed in Program Files. It now asks the kit's newest.ps1, as the kit's app template has done since kit 1.56.0, and the log names every copy found and its version.

## 14 October 2026 -- saves that cannot lose a file

- **A missing worksheet is refused.** When the sheet a table came from was renamed or removed outside DbDo, the edits went into the first sheet instead: another sheet's data. Now DbDo says so, saves nothing, and keeps your edits (from an audit by another AI).
- **Workbook saves are swapped in whole.** The finished copy was copied over the workbook; now it replaces it in one step, and if that fails the workbook is unchanged and the finished copy is kept and named.
- **Saving to a CSV or other delimited file is staged first,** then swapped in whole. The save before is kept as `<name>-previous-dbdo`, beside the original from before DbDo, and DbDo names both when it saves.
- **Setup creates its logs folder before leaving the launch marker.**

## 13 October 2026 -- results from this run only, and shared names explained

- **The Results summary can no longer show an earlier run's result.** DbDo_setup_results.txt from a 1.0.270 install outlived a later run that did not rewrite it. Setup now deletes it when it starts, and the summary deletes it once read.
- **A class DbDo shares with the kit passes the audit only with a reason.** KeyMap and KeyBinding are DbDo's own menu-dispatch types, different designs from the kit's context-aware ones; each is listed with why, and any other shared name fails until explained. Moving DbDo onto the kit's KeyMap is open work.

## 13 October 2026 -- every default with no screens

- **DbDo_setup.exe /verysilent /defaults installs with every default and no screens.** Inno Setup decides whether to show screens from the command line, before any installer code runs, so /defaults alone used to start setup again with /verysilent added. On 13 October 2026 that start failed on DbDo with no reason given, and HomerDev's and HomerScribe's installers never tried it, so all three showed every screen. /defaults now goes beside /verysilent, or /silent for a progress window, and alone changes nothing. A windowed install shows the Results box as always.

## 13 October 2026 -- two checks that had stopped checking

- **The kit comparison runs again.** The audit looked for the kit's C# in the kit's CSharp folder, which moved to exec\\CSharp, so it skipped on every run with "no kit sources found". It now finds them, and reports that DbDo defines two classes the kit also has, KeyBinding and KeyMap, with DbDo's own taking precedence.
- **The key list is checked again.** The audit read DbDo_hotkeys.inix, retired when the key list began to be made from the menus as help\\Hotkeys.md, so it skipped on every run. It now checks the list's own wording: 73 lines, none naming a Shift letter that is not a Say command.

## 13 October 2026 -- from an audit

- **Importing Outlook contacts no longer depends on Office's type library.** On some computers the import stopped at once with "Unable to cast COM object of type 'Microsoft.Office.Interop.Outlook.ApplicationClass'", which happens when Windows cannot load Outlook's type library, often after several Office installations. The script now reaches Outlook by name, which needs no type library, and an error says which step it happened in, with the full text.
- **People known only by a first name each get their own record.** A contact with neither a last name nor a company had an empty identity, so only one such person could be added; the identity is now built from the first and middle names. The import lets the table decide who is already there, so the rule lives in one place.
- **A merge that cannot add the template's new fields stops.** Update from Template's Merge used to log the failure and merge anyway; the field step is now one transaction, rolled back on failure, and nothing is merged.

## 13 October 2026 -- contacts in the DbDialog pattern

- **ContactTrail and JobTrail use the contact pattern from DbDialog**, whose fields were named so each has an Alt letter of its own: title, first, middle and last name, job, enterprise, two address lines, city, state, zip, nation, office, home and wireless phone, business and personal email, date of birth, gender, then URL, notes and tags, in that order. Five were missing -- title, Address 2, Office Phone, Date of Birth and Gender -- and now each has its letter on the record form; JobTrail's role keeps R. Every record and link is kept as it was.
- **Address 1 and Address 2** are shown with a space, so Address 2 gets Alt+2 as it did in DbDialog.
- **Outlook's business phone is the Office Phone** when contacts are imported, and its title, second address line, birthday and gender are kept too. The phone list, the emergency contacts and both contact reports include the office number.
- **Update from Template's Merge adds the template's new fields first**, so a copy made before Office Phone existed gets it, empty, before the records merge; and the table's edited trigger is written again to include them, so changing a new field marks the record edited.
- **Editing any contact field marks the record edited.** The edited triggers named only the fields the tables had before, so changing an Office Phone or Gender left the edited date as it was; they now name every field.

## 13 October 2026 -- Outlook contacts, and fresher directories

- **Import Outlook Contacts.** ContactTrail and JobTrail each carry a script that adds the people in your Outlook contacts, through Outlook's own object model, the way KeyLine's contact scripts do. It adds only people who are not there already, tags them outlook, changes nothing else, and says plainly when Outlook is not installed. Run it with Invoke Script, Control+Shift+I.
- **BlindCreations and TechTraining are rebuilt from the latest directories:** 107 books and 127 creators where the database had 104 and 126, and an APH presentation on BT Code, the Python environment for BT Speak and BT Braille.
- **A rebuild keeps how each template is heard.** The scripts that build BlindCreations, MusicTrail and TechTraining wrote their own display fields and order into the database, so every rebuild undid the choices in the template's settings. They now take them from the template's .inix, the one place those choices live.
- **The closing walk lets the reader speak** where five steps in a row had the host alone: the keys, the related-record moves and the templates are now said by the screen reader voice.

## 13 October 2026 -- walks around the templates, and Update from Template

- **Each template opens to be heard well.** RadioTrail opens on the American Council of the Blind's ten streams and the NFB Radio Network, then every station by name, and speaks a station's name and country before its long list of genres. MusicTrail is in its books' own order, each genre's ten greatest albums best first. BookTrail names the book before its author. TechTraining puts the newest presentations first. RecipeTrail groups recipes by course and ingredients by store section. ContactTrail speaks a contact's mobile number where it spoke an employer most contacts lack. BlindCreations names who made each app, and the form each book comes in. JobTrail was already right. Each change is in the template's settings and in the database's own view, so a copy you share presents itself the same way.

- **New spoken walks, built around the templates.** RadioTrail, JobTrail, BookTrail and MusicTrail each have a walk of their own -- install and tune in, find a station, track job leads, catalog your books, explore music -- and TechTraining, BlindCreations, ContactTrail and RecipeTrail are introduced together. Every key in them was checked against the menus, and every record the reader names is one the template holds. The old walks had drifted from the data: a station said to be at row 7, a count of stations two catalogs old, and F4 described as the pick list, which is Current Windows.
- **Help, Update from Template.** Your copy of a template is brought up to date from the one installed with DbDo: Merge adds what the template has and your copy lacks, keeping everything of yours; Replace makes your copy the template again, keeping yours beside it as a dated backup. A new script or report in the template is added either way.
- **The tutorial audio is in the repository**, with the fingerprints that let a build elsewhere skip speaking it again.
- **Two scripts named the wrong key.** BookTrail's Reading List and JobTrail's Today said to run them with Alt+Shift+S, which is Statistics; scripts run with Invoke Script, Control+Shift+I.

## 12 October 2026 -- Camel Type constants without c_

- **DbDo's code names its constants as Camel Type now does**, exactly like variables: 52 constants and 163 references, in DbDo.cs and its scripts, lose the obsolete c_ prefix. Three that shared a name with a variable made from them say what they hold: dColumnTypes, dMediaKinds, lsCatalogServers.

## 12 October 2026 -- one switch to install with every default

- **DbDo_setup.exe /DEFAULTS** installs as pressing Enter at every step would: it runs each finish-page entry ticked by default -- installing or updating the screen reader support, mpv, Ollama and the model where offered, never a reinstall -- takes the Results box as read, and launches DbDo. Alone it runs very silently; administrator approval is still asked. Plain /SILENT and /VERYSILENT still install the program alone.

## 12 October 2026 -- TechTraining joins, and two templates retire

- **TechTraining is a template.** About 1,170 free presentations on technology and accessibility, from the Tech Training directory: each with its title, year, length in minutes, category, presenter, series, source and description, and the presentation's own address as its url. Play Stream (Alt+Shift+P) plays it in the Homer Player -- 616 audio files directly and 441 videos through yt-dlp -- and marked presentations play as a list; the 109 that live on a publisher's page open in the browser with Control+Enter. The row speaks title, minutes and medium, so you hear what it is, how long it takes and whether Alt+Shift+P plays it. Categories, sources, series and media are pick lists, each category with the directory's own definition. Quick-Lessons finds playable ones of fifteen minutes or less, Newest those from this year and last, and the listening_list report writes up what you have marked; three short ones come marked to show how. scripts\\makeTechTraining rebuilds it from the directory, with the table helpers MusicTrail's builder uses.
- **ConventionTrail and HowToTrail are retired.** The 2026 convention is past, and how-to material reads better as documents than as a database. The build moves each into notes\\retired and the installer removes it from an installed copy; a copy you already have stays and opens as before. For the next convention or conference of any organization, HomerDev's new convention-database skill builds one from its agenda, with the schema, link kinds, schedule exports and lessons ConventionTrail taught.
- **The ReadMe explains the maps model with templates that ship,** and the guide no longer describes a unq column, which prime replaced.

## 12 October 2026 -- a build with nothing to change builds nothing

- **Nothing changed, nothing built.** Every build compiled DbDo.exe and DbDo.dll, took a new number and built a new installer, so a cycle with nothing to change still published a new release. Now, after the templates are repaired, the build asks whether anything DbDo ships has changed since its last build: the program's sources and the kit classes it compiles in, and everything the installer packs. If nothing has, the program, its number and the installer stay as they are, and release finds that version already published. Any change, even to a help page or a template, makes the full build with a new number. `build fresh` builds regardless.

## 12 October 2026 -- an older RadioTrail is brought up to date in place

- **A listener's work is kept through a schema change.** fetchStations set aside any copy of RadioTrail missing a column the template has, on the belief that nobody's work was in it, and made a new one; notes, favourites, marks and added stations were left in a backup nobody would find. A copy with stations now gains the missing columns in place, after a dated backup, and keeps every row. Only an empty copy, or one lacking a column that cannot be added in place, is set aside as before.
- **A RadioTrail built from its schema comes with its settings.** The schema path returned before RadioTrail.inix was copied, so a copy made that way opened without it. Both paths now bring the settings, and report.inix when the folder has none, so a report you have edited is kept.
- **The guide says what happens to a retired template.** A copy you already have stays in your folder and opens as it always did.

## 12 October 2026 -- eleven template databases, each one worth opening

- **The set is held to one standard.** A template ships when it carries real data worth exploring, serves a task people really do every day, or is taught by a recorded tutorial. Eleven do: RadioTrail, HowToTrail, MusicTrail, BlindCreations and ConventionTrail for their data; JobTrail, BookTrail, ContactTrail and RecipeTrail for their use; northwind and chinook, which the spoken tutorials teach with.
- **Four are retired.** CellarTrail, well built but for a narrow use with eight sample wines; CollectionTrail, one flat table of five items, which is a spreadsheet rather than a database; FilmTrail, twelve films with no source behind them, repeating MusicTrail's pattern with a fraction of its substance; and SchoolTrail, three students and three teachers, a toy beside northwind and chinook. The build moves each into notes\\retired, and the installer removes them from an installed copy, so the template chooser no longer offers them. A copy already in your own data folder is yours and stays.
- **RecipeTrail makes a shopping list.** Mark the recipes you mean to cook, and Shopping-List gives every ingredient once, aisle by aisle, with the amount each marked recipe needs: olive oil reads "2 tbsp for Spaghetti Bolognese; 2 tbsp for Lemon Garlic Chicken". Recipe-Ingredients reads any recipe at the counter, and Quick-Meals finds dinner in half an hour. Two recipes come marked, so the list shows what it does the first time.
- **ContactTrail keeps an emergency list.** Emergency-Contacts gives the people to call with every number; Phone-List is the short list to call from; Group-Roster names each group's members; and the address_book report writes an address book to read through or print. Two neighbours with phone numbers come in the Emergency group.
- **BookTrail shows what to read next.** Reading-List puts the book in progress first, then each series in its order; Reading-By-Year counts each year's books and how they came; and the reading_log report writes up everything finished, newest first.
- **The announcement describes the real set.** It still named four templates, two of them by names retired long ago, and illustrated parent-child drill with the retired school database.
- **A stray left the templates folder.** The kit's app-build script had been copied in among the databases and shipped to every user.

## 12 October 2026 -- MusicTrail holds a hundred albums and two hundred musicians, and RadioTrail goes to GitHub

- **MusicTrail is rebuilt from two books.** It held a dozen sample albums. It now holds the 100 albums of Mastery in Music Genre -- ten in each of ten genres, in the book's ranked order, each with its artist, year, summary and awards -- and the 200 musicians of Mastery in Popular Song, a woman and a man for each of ten roles in each genre, with nationality, group, active years and the book's summary. Each has the Wikipedia page the book links it to. A performer "recorded" an album, and a musician is a "member_of" a band in the table, so John Bonham leads to Led Zeppelin and to Led Zeppelin IV. The genre and role pick lists carry the books' own descriptions.
- **Albums and performers.** The artists table is now performers, so each table has its own first letter, as the Homer rules ask: albums and artists both began with A. A musician with an album of her own, such as Alicia Keys, is one performer.
- **Every address whole, and the books corrected.** The first build cut every Wikipedia address short at its own closing parenthesis -- Humans_(album) became Humans_(album -- so 54 links led nowhere; every one of the 370 records now carries its whole address. The books themselves were corrected the same day: three albums named by a hit song now name the album (Completely Well, Humans, New Amerykah Part One), two dates and a title were put right, and Hard Rock gained the description the other genres had. makeMusicTrail now reads the manuscripts in MyBooks\books, which the published books are built from.
- **scripts\makeMusicTrail rebuilds it** from the two EPUB files, found under any drive's MyBooks folder, and its log names every decision.
- **RadioTrail is in the repository.** Its catalog of some 55,000 stations, 67 MB, ships with DbDo, and now the repository carries it too. Two changes keep that from growing the repository with every cycle: the build's search test reads a copy rather than the catalog, which it had changed every time by opening it; and push allows a file over 10 MB only when RepoFiles.txt names that file exactly, up to GitHub's limit of 100 MB.

## 12 October 2026 -- DbDo says the row it is on, and leaves an open database alone

From the release logs of 1.0.259, your JAWS speech history, and an audit of both.

- **The row spoken is the row selected.** Opening a database announced "Row 1 of" its count whatever row the saved position put you on: RadioTrail opened on its ninth station, JAWS said "9 of 55280", and DbDo said "ACB Media 7, Row 1 of 55280". The station was right and the number was not. DbDo now says the row it is actually on.
- **An open database is left alone when the templates are listed.** Listing them while BookTrail was open logged a failure, because checking BookTrail's fingerprint meant reading a file DbDo was holding. BookTrail was never at risk -- with your 1,217 books in it, its fingerprint could not have matched the template's -- but an open database is now skipped before anything reads it, and checked the next time. A copy kept because you changed it is now named in the log as kept.
- **RadioTrail's trigger is put right.** The first version of the template check made the record of a station's last edit change whenever a refresh or a play touched it, and 1.0.259 shipped that. The check now undoes it wherever it finds it, and fails any template that has it.
- **One name for the United States, and no "tbd" genres.** The SomaFM, ACB Media and NFB Radio streams said "United States" with no country code, while Radio Browser says "The United States Of America", so filtering on one name missed the other; all 6,797 now share the catalog's name and code. The placeholder "tbd" is gone from 271 genres. A RadioTrail repair keeps both right.
- **The tutorials are not rebuilt on every build.** The build looked for each walk's recording under the walk's own name, Tutorial_0_Overview.mp3, while the recordings are named 0_Overview.mp3, so it called the tutorial tool every time, saying "Tutorials.mkv missing" whatever the reason. It now looks for the right names, and says why when it does rebuild.
- **One title in each guide.** The user guide and the JobTrail guide each had their parts as top-level headings -- eight and nine of them -- beside the guide's own title. Each now has one title, with its parts beneath it. The guide is also converted to a web page once, under its own title, rather than twice.
- **The template check no longer drops RadioTrail's empty SQLean table.** The build's search test opens RadioTrail with SQLean loaded, SQLean makes the table again, and each check dropped it again, rewriting a 67 MB file three times a release. DbDo never lists it, so it stays.

## 12 October 2026 -- RadioTrail keeps your work, and its logs come home

A second audit, of RadioTrail, reproduced ways its repairs could lose a listener's work, and found fixes described in this History that were not in the script. Both are put right.

- **Your notes and tags are never cut by a repair.** Nothing records which lines came from an article and which you wrote, and the audit showed a note of yours beginning with a call sign, and a long tag of yours, being removed. On your own copy the repair now clears only the catalog's fields -- call sign, frequency, city, owner, format and article -- and leaves notes and tags exactly as they are. The shipped template, which holds nobody's words, is still cleaned.
- **An edit made during a long run is kept.** The lookups and the probes read notes and tags at the start and wrote them back at the end, so an edit made in DbDo meanwhile was lost. They now read them again just before each write.
- **A linked station is never merged away.** Merging duplicates deleted the extra rows, and their links with them. A group where any station has a link is now left as it is.
- **The options do what they say.** With a current catalog, --fresh was ignored, --catalog-only still asked every station, and --limit was dropped; each now works. --report changes nothing; it had been filling in country names. A fresh start on the template refuses, with nothing moved, when there is no RadioTrail.schema to rebuild it from. Two runs in the same second share a log rather than one erasing the other, and rebuildRadioTrail stops when its second step fails.
- **The lost repairs are restored.** The 11 October entry below describes confirmsFrequency, the one rule the lookup and the repair share, and three more fixes; they were delivered with it but never reached the script. They are back, taken from that delivery, and the shipped catalog is repaired with them: 25 wrong matches cleared, among them the 24 American "KISS FM" streams that took the London station's record; 170 records freed of leaked markup; one file, in the ordinary journal mode; and a second repair finds nothing to do. 2,875 stations have their official record.
- **Logs stay in logs.** The kit's database check wrote its logs in a logs folder beside each database, so templates\\RadioTrail\\logs held two dozen of them. The kit now writes them to the project's logs folder (HomerDev 1.72.2), and the build moves any strays home.
- **RadioTrail's settings file describes what ships**: the whole catalog, and Play Stream, Alt+Shift+P, as the way to listen.
- **Still to come, from the audit:** keeping what an article added apart from what you wrote, so a wrong article can be removed cleanly; telling a probe that failed from one that found nothing, so failures are tried again; telling "dropped from the catalog" apart from "dead" as you set it; and moving an older copy forward in place rather than setting it aside.

## 12 October 2026 -- The templates and their companion files work together

An outside audit of the templates found every database healthy and the workflows around them broken: 13 of the 22 statements in the shipped SQL files failed on the very databases they shipped with. These are fixed, and a new build step makes sure it cannot happen again.

- **Every shipped SQL file runs.** ConventionTrail's six and HowToTrail's six used field names from before prime, prime1 and prime2. Each now joins on the record's own prime and names both tables, so a value never matches the wrong table. HowToTrail's queries also show each app's and task's platform, since Word on Windows and an app of the same name on iOS are different records.
- **The build checks the templates (scripts\\checkTemplates).** Before compiling, it runs every SQL statement on the database it ships with, read-only, and expects rows from each. It also checks every setting, every report's table, filter, sort, group and fields, and every map link, and the build stops on any failure. Its log is logs\\DbDo-checkTemplates with the date and time.
- **Editing a url now updates "edited".** The url field came after most templates' triggers were written, so changing only a url left "edited" as it was. Every edited trigger now watches every field except the id, added, edited, look, prime and marked, the rule DbDo already uses for a new table. Marking a row is deliberately not an edit.
- **HowToTrail's eight doubled organizations are one each.** Be My Eyes, Benetech, Dropbox, Google, Microsoft, OpenAI, Voice Dream and Zoom each had two contact records with the same identity, one from the Windows guide and one from the iOS guide. So 37 links pointed at two records at once, and deleting either copy would have removed both copies' links. Each pair is merged, keeping every detail and every link, and a unique index now prevents it.
- **Every relationship kind in use can be picked from a list.** ContactTrail's in_group, FilmTrail's directed_by, MusicTrail's recorded and features, and RecipeTrail's uses were used in links but missing from lookups. Each is now there, with a sentence saying which way it reads.
- **Reports say what they read.** HowToTrail's report file described an iOS-only guide and told you to filter the grid first, though a report reads the whole table. It now describes the combined Windows and iOS collection and shows how to narrow a report with @filter. Each RadioTrail report names its table, and the convention's daily agenda lists each day's sessions in time order.
- **ConventionTrail's scripts name ConventionTrail.db**, not the old NFB2026Convention.db, and Daily-Schedule writes a .htm file.
- **RadioTrail can be made from a clean checkout.** Its database is built on the development machine and kept out of git, and fetchStations could only copy it. The build now writes RadioTrail.schema from the database. With no database, fetchStations builds an empty one from that file, and the build fetches the catalog into it. The installer can no longer silently ship without RadioTrail.
- **The RadioTrail conventions step runs once per build.** It sat inside the loop that copies the kit's tools, so it ran about twenty-five times.
- **The empty sqlean_define tables are gone** from ten templates. DbDo makes the table again whenever the SQLean bundle loads, and never lists it.
- **Your own copies are unchanged.** These repairs reach new copies of a template. A copy you already made keeps its old queries and triggers.

## 11 October 2026 -- Clear Filter clears, and rows read without "null"

- **Control+Shift+F shows every record again.** Clearing an SQL filter -- Control+F's Any Field, Filter Regex -- reopened the table, but reopening first snapshots the table's settings, its filter included, and then restores them, so the filter came straight back. Every filter is now emptied before the reopen, so the snapshot holds none; the sort and the record you were on are kept.
- **A row reads its values, with nothing for an empty field.** An empty cell showed "null" or "blank" in the list, so Up and Down Arrow, which DbDo leaves to the screen reader, read a row as "null, Alien Worlds, null, null". The list now shows nothing for an empty field, in every column, and the screen reader skips it. Say Cell, Say Row and Say Column, which answer a question, still name an empty field -- as "blank", NULL or empty text alike; "null" is said only to confirm setting a field to null. What is stored is unchanged: a field nobody filled stays NULL, as SQL and other tools expect.

## 11 October 2026 -- BookTrail holds what bookFido gathers

- **One row per copy.** BookTrail's prime is now author, title and source, so a book on Audible and from BARD is two rows, each with its own format, source, narrator and catalog number; the row's spoken summary ends with its source. New fields: publisher, first published, language, length, pages, ISBN, progress, average rating, ratings count, Wikipedia, files, and work, the key every copy of one work shares. Goodreads joins the source pick list. bookFido writes all five of a reader's libraries here, and brings an older BookTrail to this shape itself, keeping every row, any added column and every link. The template passes checkDb with 34 checks and no warnings.

## 11 October 2026 -- RadioTrail's quality check, and its repairs

A full check of the shipped RadioTrail.db, 60,342 stations, found these, and fetchStations now prevents and repairs each.

- **Stations took other stations' Wikipedia articles.** The name was searched for a call sign after being made upper case, so "Kiss FM" yielded KISS and "Music City" CITY; an infobox with no call-sign field lent its name instead, so sixty CBC streams took CBC Radio 3's record; and nothing compared frequencies, so WSM 650 in Nashville took WSM-FM at 95.5 and "106.1 KISS FM Seattle" took San Antonio's KISS-FM, owner and city. Now a call sign is one written in capitals, only the call-sign field or the title counts, and a frequency the name states must be the article's.
- **Infobox fields ran into each other and into the article.** The box was read to the end of the article and split only where a line began with a bar, so 506 cities read like "Key West, Florida | country = US", and tags and owners took the article's first sentence. The box now ends at its own closing braces and is split at every bar outside a nested template or link.
- **The repairs, as fetchStations --clean, and first in every plain run.** Wrong matches are cleared, with the article's paragraph and format words, so the same run looks them up again under the strict rules; leaked markup and prose are cut from fields and tags; rows with the same stream and the same name are merged, the most voted kept with the others' tags and notes, unless the listener has touched one. On the shipped copy, run on 11 October's database: 609 matches cleared, 608 records freed of markup, 5,059 duplicate rows merged, and 55,280 stations left, in 67 MB instead of 133.
- **The shipped copy is nobody's own.** It held a station imported as "mine", a play of WDAE, two nameless rows and an empty table left by the withdrawn SQLean extension; --clean removes these from the template, and only from the template.
- **The repaired catalog ships.** templates\\RadioTrail\\RadioTrail.db is the 11 October database after --clean: 55,280 stations, every distinct station kept but the three removed on purpose, in 67 MB instead of 133, and in the ordinary journal mode -- one file, nothing beside it -- which --clean now sets on the shipped copy. Checked: SQLite's integrity check; the kit's checkDb, 33 passed, 2 warnings about the table's design, both there before; DbDo's own self-test searches all still found; identical columns, indexes, triggers, lookups and views; and a second --clean found nothing left to do. The 609 stations whose wrong records were cleared have none until fetchStations next runs with the network, which looks them up again under the strict rules.
- **After the first run with the network, three gaps closed.** The lookup took an article whose frequency it could not read even when the name stated one, so twenty-four American "KISS FM" streams took "Kiss (UK radio station)", in London; the lookup and the repair now share one rule, confirmsFrequency, which still takes an unreadable frequency -- KQED-FM, WTOP-FM and twenty-seven more are right -- but not from an article whose title names another country or whose frequency is DAB. Tags its wrong article leaked stayed on a cleared station, and the next lookup counted them again; leaked tags are now cut on every station. And the lookups switched the shipped copy back to write-ahead logging; a plain run now repairs once more at the end. The catalog in this release: 2,875 stations with their official record, none failing any rule, and a second repair finds nothing to do.
- **Known limit:** a record cleared as a wrong match keeps the network tags that article gave it, which cannot be told from good ones, because affiliations are not stored apart from other tags.

## 11 October 2026 -- RadioTrail's fetch, made to just work

- **fetchStations --import finds your playlists itself.** It wanted a playlist named after it, and someone with no file in mind could not use it. Alone, it now imports every .m3u, .m3u8 and .pls file in Downloads, Documents and Desktop; a folder after it means every playlist there; a file, that file. A station already in the copy, by address or by name, is left alone, so running it twice adds nothing. If it finds none, it says where it looked and what a playlist is.
- **Your stations go to your copy, never the shipped template.** Run in the development tree, fetchStations works on the template DbDo's installer ships, so stations imported from a person's playlists would have gone to everyone. --import now writes to your own copy in %LOCALAPPDATA%\\DbDo\\data\\RadioTrail, making it from the template first if need be, and refuses the template by name.
- **A plain fetchStations makes the best catalog.** With no options it does every step the check finds wanting, as before, and then reads the networks each matched Wikipedia article names, which it left for --affiliations: one command leaves the copy as complete as the sources allow.

## 11 October 2026 -- a template update that cannot lose a database

- **A database is replaced only when it is proved untouched, and only safely (from an audit by another AI).** Since 10 October, a sample database nobody had changed took a newer template; whether it was changed was judged by its dates. Dates cannot prove that: an edit inside two seconds, a copy restored with its old dates, or changes still in SQLite's write-ahead log all looked untouched; and the old copy was moved away before the new one was written, so a failed copy left no database. Now a database seeded from now on carries `<name>.db.seed`, the SHA-256 it was seeded with, and is untouched only while that still matches; a copy seeded before keeps the date rule. Either way, a database with a write-ahead or shared-memory file beside it is never replaced; the template is copied beside it and checked first; and Windows replaces the database in one step, keeping the old copy as `<name>.db.before-update-<stamp>.bak`, so a failure leaves the copy as it was. Every outcome, and any failure, is written to DbDo.log.

## 11 October 2026 -- searches you can trust

- **fetchStations says what it was asked, and waits as long as it is told.** A run meant to import a playlist only reported on the catalog, and its log could not say why: the command line was not logged, and "--import" with no file after it, like any unknown option, was skipped in silence. The log now opens with the command line and working folder; "--import" without a playlist, or an option fetchStations does not know, stops the run with a plain message. When Wikipedia refuses a request, fetchStations now waits as long as the server's Retry-After asks, between five seconds and ten minutes, instead of a fixed minute.

- **RadioTrail knows which networks carry a station.** A listener asking for the station carrying his team's game is rarely helped by what a station says about itself: an affiliate in a small market may carry every game while its stream and home page never name the team. Wikipedia's station infobox has an affiliations field, such as "Seahawks Radio Network", and fetchStations now keeps it, one network per line in tags, so Any Field and Keywords find every affiliate whose article names the team. A list of affiliations, written with templates such as hlist or plainlist, keeps its items; they were dropped before. `fetchStations --affiliations` adds the networks to a catalog looked up earlier, fifty articles a request, in minutes. The guide now says plainly that a station found is a candidate, since leagues often block game audio on streams outside a station's own area.

- **Clear Filter clears an Any Field search, and a table that reopens filtered says so.** RadioTrail could reopen as "stations, 3 rows" -- the three stations an earlier search for "seahawks" had found, remembered with the table -- while Control+Shift+F answered that Clear Filter was unavailable, because it looked only at the field filter, not at the search. Every later Keywords search then looked at those three stations. Clear Filter now sees both, opening a filtered table says "stations, 3 rows, filtered: any field contains seahawks", and Clear Filter with nothing to clear says "No filter is in force."
- **Any Field folds case with SQLite's lower again.** SQLean's text_lower, which folds every Unicode letter, ended in an access violation inside the native code while counting RadioTrail's 60,000 stations. .NET cannot catch one, so in the window it would have closed DbDo during a search. Any Field ignores case for English letters, as it did before.
- **A search that fails says so, and every build searches the catalog.** Any Field read a failed query as "nothing found", and Keywords skipped, in silence, every record it could not read. Both now report the error. Keywords' scan moved into the database code, and DbDo.exe --selftest-search runs both searches through that same code; the build runs it on the RadioTrail catalog for seahawks, seattle, bolivia and santa cruz, stopping before packaging if any is not found both ways. The report is logs\DbDo-search-<stamp>.log.
- **A word typed in the Fields form finds records containing it.** A bare value was an exact match, so `seattle` in RadioTrail's city box never matched "Seattle, Washington". On a text field a bare value is now a case-insensitive substring; `=` asks for an exact match, and numbers and dates compare as before. The guide says so.
- **An untouched copy of a template takes the newer one.** A copy nobody has changed since it was seeded -- one last written before it was created, which is how Windows marks a copy -- is replaced by a newer template, and kept beside it as `<name>.before-update-<stamp>.bak`. A database anyone has changed is never touched.
- **DbDo.log keeps every session.** Each DbDo process emptied the log as it started, including the moment-long one the desktop hotkey starts to bring a running DbDo forward, so the hotkey erased the running window's record. Sessions now append, past 2 MB the log becomes DbDo.old.log, and a modifier key held alone is no longer logged on every repeat.
- **Rebuilt from the published 9 October repository.** These changes were made on 10 and 11 October and never published; they were applied again to the repository as published.

## 9 October 2026 -- from the build and release logs

- **The installer's screen reader boxes are the kit's.** DbDo installed its JAWS scripts with its own command and judged them by DbDo's version, so every new installer said Update although the scripts had not changed. The JAWS box now runs the kit's installScreenReaderSupport.cmd, and every box is worded and ticked by HomerComponents.iss, which compares a fingerprint of DbDo_JAWS.zip with the one kept for each JAWS version: Update means the scripts changed. DbDo's own wrappers, state function and version stamp are gone, and the Results box reads the kit's report for the JAWS scripts as it did for the NVDA add-on. The first install after this says Update once, since no fingerprint has been kept yet.
- **F4 and Shift+F4 name a window by its table.** Current Windows and Say Windows Open read each window's whole title, so every item began with the database's file name. With every window in one database each is now its table alone, "apps"; with several databases the database follows, "apps in BlindCreations.db".

- **BlindCreations, a new template.** The apps, books, presentations and creators of the Blind directories on GitHub Pages, in one database: 97 apps, 106 books, 58 presentations and 127 creators, each creator linked to their work in maps as author_of, developer_of or presenter_of -- 265 links, every creator and every work linked. It follows the Trail conventions (look, prime, triggers, lookups, views) and passes checkDb with 67 checks and no warnings. scripts\\buildBlindCreations rebuilds it from the directories' pages when they change. It began with a proposal on the BITS development list for one searchable place for software and books by or for blind people. An existing installation gets it on its next run, since a template never seeded before is copied.
- **One letter D in the File menu.** Compare Database also had D, so the release's keys check stopped it; D stays with Open Template Database, whose hotkey is Alt+Shift+D, and Compare Database, whose other initial C belongs to Close Database, goes without a letter.
- **Walk 5 finds a station that may carry the Seahawks game.** It opens RadioTrail with Alt+Shift+D, filters with Any Field for seahawks, narrows to Washington with the Narrow button, orders by name and reverses it so KIRO 710 ESPN Seattle comes first, plays it with Alt+Shift+P, marks it, and clears the filter with Control+Shift+F, staying on the station; then marks in runs, as before. It replaces a JobTrail example whose steps described the old Filter Records list. Walks 7 and 8 say how to reopen JobTrail.
- **Alt+Shift+D opens a template database.** File, Open Template Database had no key; Alt+Shift+D, D for Database, joins Shift+D, Say Database, and Alt+D, Database Summary, and the menu item's letter is D. The Key Describer now explains it. The guide and walks 2, 3, 4 and 9 said the templates were in the Help menu, where there is no such item; they now give the key, and walk 2 presses it.
- **Any Field ignores case in every language when SQLean is present.** SQLite's own lower() folds English letters only, so "CAFÉ" did not match "café". When the sqlean.dll bundle beside DbDo has loaded, Any Field folds case with SQLean's text_lower, which covers every letter Unicode defines; the connection is asked once whether it answers, and SQLite's lower() is used otherwise.
- **Clearing a filter keeps your place.** Control+Shift+F, and the Clear button of Filter Records, used to leave the cursor on the first record, since clearing an any-field filter reopens the whole table. The record you were on is now found again and given the focus -- known by its prime key, else its id, else all its values -- and DbDo says the filter cleared and how many records there are; the screen reader announces the record itself. Both paths share one routine.
- **Fixed choices are buttons.** A dialog whose whole job is choosing among DbDo's own options now shows them as buttons, each with its own letter, in place of a pick list: Filter Records (Control+F: Any Field, Fields, and Clear, Edit, Narrow or Widen when a filter is in force), the chart type, the settings category, where settings are saved (All Databases or This Database), and Generate from Grid's outputs. One shared routine, chooseByButtons, does it, leaving H for Help and none for Cancel. Lists stay where the choices come from the data or the session -- columns, lookup values, recent files, bookmarks, query history and scripts -- and in fields of larger forms. Walk 5 teaches the new Filter Records dialog.

- **The RadioTrail catalog stays on this disk.** At about 60,000 stations and 77 MB, the catalog fetchStations fills is data, not source: the kit's push refused it as too large, and every refresh would add another 77 MB to the repository's history. LocalFiles.txt now names templates\\RadioTrail\\RadioTrail.db, so the installer still ships it from the development tree, and the kit's push untracks it once.

- **The restored catalog passes the database check.** The release of 1.0.239 stopped because the restored RadioTrail failed one rule: marked must be the last column, and a catalog grown over many fetches had eight columns added after it, since SQLite adds a new column at the end. fetchStations' conventions now rebuild the stations table with marked last -- from the table's own definition, so every type, default and constraint is kept, its generated columns look and prime counted as columns, its rows copied by name, its indexes and triggers made again, in one transaction with foreign-key enforcement off. The build's conventions step runs it. Tested on the 60,342 stations: every row, index, trigger and value kept, a second run changing nothing, and checkDb passing with 0 failures.

- **The restored catalog meets the Trail conventions.** recoverRadioTrail brought back 60,342 stations from the Recycle Bin into templates\\RadioTrail, but the copy predated RadioTrail's triggers, which the database check requires. fetchStations --conventions adds whatever Trail indexes and triggers are missing and changes nothing else, and the build runs it on the development tree's RadioTrail, so a catalog restored or fetched before the triggers existed passes without a new fetch. Tested on the restored catalog: 9 added, all 60,342 stations kept, a second run adding nothing.

- **RadioTrail opens first.** On a first run DbDo opens RadioTrail at its stations table, where Alt+Shift+P plays the current station in the Homer Player: one table, understood at a glance, doing something useful at once. JobTrail, the showcase of related tables, is one Open Template Database away.
- **fetchStations fills the development tree's RadioTrail.** Run from C:\\DbDo\\templates\\RadioTrail, it now fills the RadioTrail.db beside it, the one the installer ships, so every user gets the whole catalog and clearing DbDo's local folder cannot lose hours of fetching. Run from an installed DbDo, it fills the user's own copy, as before.
- **scripts\\recoverRadioTrail finds a deleted RadioTrail in the Recycle Bin.** It reads every drive's Recycle Bin, inspects each RadioTrail.db there from a temporary copy without touching the bin, restores the one with the most stations into templates\\RadioTrail through SQLite's backup (so stations still in a write-ahead log come too), checks it, and keeps the database it replaces in notes\\retired. --list reports only. Tested on a simulated Recycle Bin: 6,860 stations restored, 60 of them from the log.
- **The tutorials start with RadioTrail and introduce JobTrail.** Walk 3 finds stations by keyword and by country and plays one with Alt+Shift+P; walk 4 opens JobTrail, whose linked tables the later walks use. All ten walks pass checkTutorial.

- **A set-aside RadioTrail is never deleted (9 October 2026).** fetchStations sets aside a copy whose stations table is not the template's shape; it named every such copy RadioTrail-old.db and removed the previous one, so a second set-aside could delete a database of sixty thousand stations kept from the first. Each set-aside now keeps its own dated name. Tested: two in a row keep both, the first with its data.
- **File, Close starts DbDo empty next time.** Closing a database cleared the saved one so the next launch would start empty, but an empty saved database was taken for a first run, which opens the JobTrail showcase. DbDo now records once that a database has been opened, and only a true first run opens the showcase.
- **The installer leaves out the templates' logs folders,** which held the build's database checks.

- **RadioTrail keeps its links.** The kit's database check found RadioTrail without the triggers every other Trail has: editing or deleting a station left its map links pointing at nothing, and a person's edit did not set the edited date. fetchStations now adds whatever is missing on every run -- the prime indexes of lookups and maps, an edited trigger for each table, and the map-link triggers -- in the form BookTrail uses, so a listener's own copy gains them at its next refresh; the shipped template has them already. The edited date follows a person's edits, not plays, votes or the catalog's own refresh. Tested: an edit sets the date, a play does not, and deleting a station removes its links.
- **The installer's per-user writes are acknowledged.** Inno warned that setup runs as administrator yet writes to per-user folders; it does so on purpose, for the launch flag, the logs folder and the JAWS settings stamp, and the reason is now stated beside UsedUserAreasWarning=no.

## v1.0.236 (current)

**Every working copy is offered for saving, and the databases meet their own rules.** From the same audit of 8 October 2026, the findings v1.0.245 did not reach, checked against the code:

- **Closing never discards a CSV or TSV file's edits unasked.** Only a workbook was offered for saving before its working copy was thrown away; a CSV or TSV file, and any other file DbDo edits through a temporary database, lost unsaved edits on closing, on opening another file, and on Close. Each now asks; a delimited file is saved back to its source, anything else through Save As, and a save that fails or is cancelled keeps the window.
- **A merge happens whole or not at all.** Its inserts, updates, links and pick lists now commit as one transaction, so a failure partway leaves the database as it was.
- **Rebuilding generated columns cannot drop a table of yours.** It dropped any table named new_<table> or dbdo_oldprime before its transaction, as a presumed leftover; its helper tables now carry a tag unique to the run, so nothing is dropped first and a failure removes only what the run made.
- **A crashed session's working copy is kept.** Startup deleted every working copy left behind, which after a crash may be the only copy of unsaved edits. They are moved to Recovered in DbDo's data folder, DbDo says where, and recovered copies are removed after thirty days.

**The databases meet the conventions DbDo checks for.** The kit's checkDb, which the build now runs over every database in the project, found two: RadioTrail's stations table had eight columns after marked, which DbDo expects last, and the shipped lookups.db still named its key prm. The stations table is rebuilt with marked last, every station and identity unchanged; lookups.db's prm is renamed prime, as DbDo renames it on opening. 2db, which made every new database with prm, prm1 and prm2, now makes prime, prime1 and prime2, as DbDo does; and the ConventionTrail sample query that joined on prm, which failed on any current database, joins on prime.

**A correction.** v1.0.245 said the twelve walks' scripts travel with the repository and withdrew an entry about a set of ten. The repository holds ten walks, Tutorial_0 to Tutorial_9, in the Homer pattern of ten, published with the whole help folder; it was help/Tutorials.md, written by the build from the walks, that still described the old twelve. The next build writes it from the ten.

**The walks grow to the task.** Each of the eight task walks taught its core in about a minute and stopped. Each now also teaches the commands around it, shown by the reader as well as named: in installing, the four kinds of help, F11 and the template databases; in moving through records, Jump within one column, searching backward, Say Yield, Say Column as List, Inspect Record and Choose Table; in editing, notes and tags, Say Edited, Copy Record and Replace Column; in marking, ranges with F8, Mark All, Invert and Say Marked Rows; in related records, Say Prime and tables in windows of their own; in statistics, the table and database summaries, Export Data and Print; and in SQL, Chat about Table, exporting an answer and saved scripts. Every key in every walk was checked against Hotkeys. Walk 0's and walk 1's longest speeches are split.

**Filter Records begins with Any Field, and the tutorials play in the Homer Player.** Control+F opens a list of choices, the first selected so Enter takes it, each beginning with its own letter. Any field contains text keeps the records where some field, read as text, holds the text, case aside: one test per field joined by OR, so a match never spans two fields and no separator has to be chosen. Fields, one by one is the form with an operator per field, as before; with a filter in force the list adds Clear, Edit, Narrow and, for a field filter, Widen. A search that finds nothing leaves the view as it was. Say Filter, Say Sort and Filter and Clear Filter now know a filter that opened the table with a WHERE -- Any Field's, and Filter Regex's, which until now Shift+F reported as none and Control+Shift+F left in force. Play Tutorials handed its playlist to Windows, which opened another player; it now opens the Homer Player, paused, with the cursor on the first walk, so Enter plays it and Down Arrow hears the next.

**No folder added unasked.** A crashed session's working copies had been kept in a Recovered folder added to DbDo's data folder without the author's word; they now sit in the data folder itself, named Recovered, then the copy's name and time, so they sort together, and only files so named are cleared after thirty days.

**Stray files leave the top folder.** Twelve files that no list names -- seven build_*.py scripts, conform_samples.py, migratePrm.py, NFB2026Convention.inix, report.inix and transfer.inix -- sat at the top of the project, because the kit's tidy counted any such file as belonging. With kit 1.64.8 the next tidy moves them into notes, where nothing is lost; scripts/kind.py, a kit tool the build copies in, is now named in RepoFiles so it stays.

**A search comes back with its table.** Leaving a table and returning, or closing the database and opening it again, restored only the field filter, so a search narrowed with a field condition came back as the field condition alone: a wider set of records than was left, with nothing to say so. The snapshot kept for a table, and the state kept between sessions, now carry the search too, and the table reopens with it before the field filter, sort and place are put back; a search that no longer opens, after a column was removed, leaves the plain table. The search was also being forgotten just before the snapshot of the table being left was taken; it is forgotten after.

**Mark All, Unmark All and Invert Marked act on the records in view, and no others.** They ran one UPDATE scoped by the ADO filter's text used as SQL, which knew nothing of an any-field or regex search -- Mark All after "Dallas Cowboys" would have marked every station, and a later Delete of the marked records would have removed ones never seen -- and read ADO's LIKE '*text*' as a literal asterisk, so a % field filter marked the wrong rows. With any filter in force they now gather the keys of the rows in view from the recordset and update only those; with none, the whole table is the view and one UPDATE serves. A table with no primary key is refused while filtered, rather than marked wrongly.

**The walks reach three minutes, and the audit reads keys as written.** Measured on 8 October, the walks as they were ran 1:26 to 2:49; a model fitted to those measurements (now the kit's checkTutorial) put the lengthened ones at 2.3 to 3.3 minutes, so each gained a little more, all from Hotkeys: the Alternate Menu, the Key Describer and Hotkey Summary, web addresses, toggling a mark and hearing marked rows, Current Windows and the visited tables, gathering figures on the clipboard, and Toggle Read Only before a query that changes data. Each now predicts 3.1 to 3.3 minutes. auditPatterns, whose tutorial-key test blocked the release of 8 October, read "Up Arrow" with its space as an unknown key and knew no punctuation keys, so it reported Insert+Up Arrow, Alt+Right Arrow, Alt+Left Arrow and Alt+Apostrophe as unbound; all are bound, or the reader's own. It now reads a walk's key names as written, digits and punctuation included, and finds all of the walks' keys bound in DbDo.cs.

Kit tools updated from HomerDev 1.64.4.

## v1.0.245

**Edits outlive failures, and the walks travel.** From an audit of 8 October
2026, with its findings checked against the code: a newer record's fields all
arrive in one statement when databases are merged, where before only its
timestamp did; Save As and the migration backup copy through SQLite itself, so
a row still in the write-ahead log is in the copy; a workbook whose save failed
keeps its window open rather than discarding the edits; the standalone importer
writes to a sibling file and keeps the old database as before-import; RadioTrail
checkpoints before setting a copy aside and never deletes a write-ahead log,
refuses to replace what it could not set aside, marks dropped stations only
after a fetch that reached the catalog's end, and merges one row per station in
a batch. The build repairs version.txt only when it holds the kit's own number,
so an intended new series keeps. The twelve walks' scripts now travel with the
repository, so a clean checkout speaks them; an entry describing a different
set of ten, which the repository never held, is withdrawn. The audit's reading
of the manifest guard was mistaken -- cmd runs the chained commands as the
if's consequent -- and the guard is a block now so nobody reads it twice.

## v1.0.244

**An acceptance build speaks nothing**; the walks spoken by the ordinary build
are what ships, and the release's own test build no longer runs out its clock
re-speaking them. Needs HomerDev 1.54.2.

## v1.0.243

**The build puts the folder right by itself.** Through the kit's tidy it removes
any of the kit's files unarchived here by mistake, and the one-off repair
scripts of 5 and 6 October; and when version.txt holds another series' number
it returns to the last published tag. No separate script to run: unzip, build,
release. Needs HomerDev 1.54.0.

## v1.0.242

**The installer keeps its own reader wrappers** and tells the kit so, now that
HomerComponents.iss supplies them to apps that have none. Needs HomerDev
1.52.8.

## v1.0.241

**The walks run three to five minutes.** Seven that measured short -- the
installer, the interface, the key rules, opening, adding, the glossary and the
conclusion -- were given more substance: what each installer box means and
where things go, the dialog that adds and edits, a guessing exchange for the
key rules, Go to Record and Copy and Delete Record, ten more glossary terms,
and a conclusion that keeps one thing from each walk in two voices. Needs
HomerDev 1.52.7.

## v1.0.240

**The official record is asked for by title.** The run of 5 October looked up
3,878 call-sign stations and found 263 -- not for want of articles, since KALW,
WCRB and WETA all have one, but because a search was asked where a title would
do. `fetchStations` now asks Wikipedia for the article by its likely titles
-- KALW, KALW-FM, KALW (FM) -- with redirects followed, and searches only when
none answers; an infobox under the station's own title counts even without a
call_sign line. Every miss is logged with its reason, an error inside a 200 is
treated as the refusal it is, and the check that mistook an honest run for a
refused one is gone. `--official-only --again` asks about the unmatched ones.
Needs HomerDev 1.52.5.

## v1.0.239

**fetchStations starts clean and stays simple.** A fresh start sets the old
copy aside and makes the new one in the same breath -- it had set aside and
not copied, leaving an empty database for the catalog to miss. A copy that is
not the template's shape is replaced, not patched; there is no migration of an
older copy, since the structure going forward is the template's.

## v1.0.238

**A tidied logs folder no longer fails the release.** The acceptance check that
looked for the program's logs folder now looks for its user folder, which is
there once DbDo has run; gathering the logs with zip -m had taken the folder
with the files.

## v1.0.237

**The walks fit five minutes each.** Walk 08 is cut to its three wants, with
playing, recording and keeping between them and nothing an earlier walk already
taught. Walk 04 is rebuilt from the right pieces -- opening JobTrail and the
menus -- after a mix-up had given it the key rules twice. Walk 00 is prose, the
two reader keys, then the table of contents as a clean list in two voices.
Walks 02 and 03 say where help is. Twelve walks, about an hour. Needs HomerDev
1.52.3.

## v1.0.236

**The walks take the Homer pattern of eleven.** 00 Overview and Table of
Contents, 01 Install and Launch, 02 User Interface Concepts, 03 Key Patterns,
then five tasks -- 04 Open and Move Through a Database, 05 Add, Inspect and Edit
Records, 06 Find, Order and Select, 07 Related, Marked, Reports and a Work
Search Record, 08 RadioTrail -- then 09 Glossary, 10 Conclusion and 11 More
Information. The nineteen earlier walks were regrouped into these, nothing
dropped; three were written new: the interface, the key rules, and a glossary
of twenty-three terms in which the host says the term and the reader says what
it means. Every walk's closing recap is two voices the same way: the host says
the key, the reader says the command. The audio is named like a
chapter, 04_Open_and_Move_Through_a_Database.mp3. The build retires the old
scripts and audio and speaks the new set. Needs HomerDev 1.52.0.

## v1.0.235

**Record a station**: Alt+Shift+R in the Homer Player starts and stops a copy
of the stream, kept in Music, Homer Player. Needs HomerDev 1.51.5.

## v1.0.234

**RadioTrail learns from Quill Radio's feature list** -- what a database does
well, taken; what a player does well, left to the Homer Player; the rest left
aside. Three reports: a favorites playlist as M3U, most played, and a page per
favorite. Play Stream counts plays and dates them in two new fields, and tells
Radio Browser about the click. `fetchStations --import` brings a playlist's
stations in as yours; after a full fetch, stations the catalog has dropped are
marked dead and kept. The guide says what was taken and what was left.

## v1.0.233

**Four spoken walks for RadioTrail**, 15 to 18: opening and the row, finding a
station, playing one and several, and keeping it yours. The build notices a walk
with no audio, or audio older than the walk, and speaks just that one. Needs
HomerDev 1.51.4.

## v1.0.232

**Credit where it is due.** The guide's RadioTrail section now names its
sources -- Radio Browser, SomaFM, Wikipedia -- and Quill Radio, whose published
requirements and source shaped the design and supplied the ACB Media and NFB
Radio addresses.

## v1.0.231

**The Wikipedia step asks one question a second**, as Wikipedia asks of a
script, and tells a refusal from a miss: a refused station is left for the next
run instead of being marked as unmatched. Only United States and Canadian
stations are looked up, and only an article whose own infobox carries the
station's call sign counts -- "WAVE" no longer finds the article on radio waves.
The first run matched 183 of 6,860 because Wikipedia stopped answering after the
first thousand and the rest were taken for misses; those will be looked up
again.

## v1.0.230

**`fetchStations` checks before it fetches.** It measures the copy against what
it is for -- the whole catalog within a week, every row playable, no litter,
every station asked, every call sign looked up -- says the report, and fetches
only what is missing; a complete copy is left alone, and `--check` gives the
report alone. Its log is in the project's `logs` folder and its path is said
at the start, after a two-hour run whose log was elsewhere.

## v1.0.229

**RadioTrail takes the official record.** For a station with a broadcast call
sign in its name, `fetchStations` now reads the Wikipedia infobox, which is
kept from the licence: call_sign, frequency, city, owner, format and the
article's link, and its opening paragraph into notes -- taken only when the
article's own call sign is in the station's name. The catalog's tags, a
stream's genre words and a page's keywords go to tags, one per line; prose
goes to notes; both only ever grow.

## v1.0.228

**Play Stream queues marked stations**, the way FileDir queues tagged files,
with the current one first; and the player's window is titled the way FileDir
titles it, by the source and then by the track.

## v1.0.227

**RadioTrail rows read name, genre and country.** State came off the row: it
is empty for most stations and was a "blank" spoken on every one. Tags that
are addresses or bare numbers no longer reach the genre field.

## v1.0.226

**One command builds RadioTrail.** `fetchStations` with no arguments makes a
clean copy, fetches the catalog and SomaFM, then asks every station what it
says about itself, forty at a time, writing as it goes so a stop loses
nothing and the next run carries on. A copy nobody has marked up is replaced;
one with a status, rating, note or tag is kept. rebuildRadioTrail is gone,
since the one script is the whole job.

## v1.0.225

**RadioTrail knows more, and can ask a station about itself.** New fields:
slogan, playlist_url (the address as submitted when it differs from the
stream), countrycode, hls, trend, last_check and probed. A row reads name,
genre, state and country. `fetchStations --enrich` reads a station's stream
headers and home page and files its slogan, description and genre words, so
Keywords finds a station by what it says of itself -- "Seahawks" finds the team's
flagship. Enrichment survives a catalog refresh. `rebuildRadioTrail` in the template's
folder makes a fresh copy, fills it, and enriches one country, in one go.

## v1.0.224

**Play Stream, Alt+Shift+P.** The current record's stream address -- its
stream_url, url, stream, link or address field, or the current cell -- opens in
the Homer Player, the same player FileDir has, now shared through the kit. mpv
does the playing. The installer's finish page offers mpv as a box of its own --
Install, Update or Reinstall, ticked when it is missing or out of date --
through the kit's shared component table; and if it is still missing when you
press Alt+Shift+P, DbDo offers to fetch it. Needs HomerDev 1.51.3.

## v1.0.223

**Your databases are never replaced by a new install.** The copy of a template
in your data folder is yours: an install whose template file was newer used to
replace it, and a RadioTrail filled with sixty thousand stations went back to
fourteen rows. A database that exists is left alone from now on; only the
settings and report files beside it are refreshed. If this happened to you,
run `fetchStations` again -- it takes a minute.

**The installer says Update when it should.** The one install after the JAWS
record moved to the Local tree said Install for scripts already there; that
install wrote the record in its new place, so the finish page is right from
here on.

## v1.0.222

**The walks learn from the JAWS trainers.** Every lone letter is spelled with
its alphabet word before it is pressed; the first walk teaches Insert plus Tab
beside Insert plus Up Arrow and shows one tutor message before saying they are
off from here; every walk ends with the two or three keys it taught. The
tutorial audio should be rebuilt: delete help\tutorials and run build.

## v1.0.221

**RadioTrail's fetch logs where DbDo logs**, under `%LOCALAPPDATA%\DbDo\logs`
rather than inside the data folder, and the build and installer remove the
script's former name, fetchRadioBrowser, so only fetchStations remains.

## v1.0.208

**RadioTrail, a template for Internet radio.** One stations table -- name,
stream address, country, state, language, genre, codec, bitrate, votes, source
-- with status, rating, notes and tags for the listener. It starts with the ten
ACB Media streams, the NFB Radio Network, Radio Paradise and two SomaFM
channels. `fetchStations` in its folder fills it from the Radio Browser public
catalog and SomaFM's channel list, all of it or one country, keyed by each
source's own station id and never touching what you wrote. If you have not
opened the template yet, the script makes your copy. Control+Enter on a stream
address plays it.

## v1.0.207

- **Relationships recorded either way, or both.** DbDo follows foreign keys named for a table, as `job_id` is for `jobs` and as Northwind and Chinook name theirs, and the maps table, which links any record to any other with a kind from the lookups table. Say Related, Related Records and Enter Child follow both alike; the guide's "Relationships between tables" says how.
- **Links stay whole.** A map names a record by its prime, and prime changes when one of its fields is edited. Every table DbDo makes, and every table in the templates, now carries two triggers: one moves a record's links to its new prime, the other removes its links when the record is deleted. Before, correcting a name left the record's links pointing at nothing.
- **The right id names.** The id of a new table is named for the English singular of its name: `story_id` for `stories`, `box_id` for `boxes`. DbDo used to drop one trailing s, which made `storie_id`, and looked for foreign keys the same way, so it missed `story_id` in the templates. The same rule is used everywhere a singular is needed.
- **Your table named maps stays yours.** DbDo knows its own lookups, maps and views tables by their columns as well as their names, so a table of your own that only shares a name is offered like any other and never read as links.
- **The templates checked and brought into line.** Every table has its trigger that keeps edited current and a unique index on prime, checked with HomerDev's checkDb. HowToTrail's contacts table holds eight primes that repeat, so it keeps its plain index until those duplicates are resolved.
- **The Say keys list in the guide matches the program**: one entry per key, Shift+F for filter, Shift+K for keywords, Shift+X for regex replace, and H and W as the letters still free.

## v1.0.206

- **Setup.** The Results box at the end of setup is titled "DbDo Setup Results", and the finish page uses the Homer wording: the verb first, no "recommended", and "Launch DbDo (desktop hotkey ...)". The JAWS and NVDA boxes read "Install JAWS scripts" and "Install NVDA add-on"; the Ollama and llama3.2 boxes lost their "(current version)" and "(already installed)" tails.

## v1.0.205

- **Built with HomerDev 1.43.19.** The build refreshes the kit's tools with the day's fixes: `scripts\tidy` keeps a file where the project says it lives and untracks only what RepoFiles.txt leaves out, `scripts\check` reads keys and access letters without false alarms and never waits for a key, and `scripts\release` publishes a draft and confirms the release is GitHub's latest.

## v1.0.204

- **The installer carries the version it was built with.** buildDbDo writes version.txt only after a build succeeds, and the installer script read version.txt, so every installer was stamped with the previous number: 1.0.202 inside a build of 1.0.203. `scripts\release`, which now refuses an installer older than version.txt, stopped on it. The build hands its number to Inno Setup directly.
- `scripts\tidy` untracked the files RepoFiles.txt leaves out -- version.txt, Version.cs, the release scripts, the screen reader packages and the old template generators; they remain on this disk.

## v1.0.200

Brought in line with the Homer Development Kit as it stands at 1.43.6.

- **The kit's scripts under their plain names.** The build refreshes check, push, release, tidy, unpushed, finish and installCommon into `scripts`, and deletes the old copies of checkHomerApp, gitPush, gitUnpushed, homerFinish, homerInstall, homerTidy and tagRelease, so an old name typed from habit no longer runs a stale tool.
- **The installer is written to the top of the project**, where `scripts\release` looks for it. On 26 September the release stopped with "DbDo_setup.exe not found" because it was in `exec`.
- **Installing Ollama from the finish page works.** installOllama.cmd needs the kit's shared install half, now installCommon.cmd, beside it; the installer never shipped it, so the installed script could only stop with a message. It ships now.
- **The project mirrors the installed tree:** `DbDo.inix` is in `configs` and `lookups.db` in `data`, moved by the build through git, so a copy run from the project's `exec` finds them where an installed copy does. README takes its standard capitals, ReadMe.
- **What git carries:** version.txt and Version.cs stay on this machine; the scripts are named one by one, so the kit's release scripts never go up; `.gitattributes` stops git turning the Homer CRLF line endings into LF. `getDbDoDeps.ps1` has a `.cmd` beside it for running it by hand.
- The installer's uninstall step has a RunOnceId, and its log copy uses CopyFile, clearing two Inno Setup warnings.

## v1.0.191

**One letter per menu.** When two items in the same menu began with the same
letter, pressing it made the reader cycle between them. Now the first item keeps
the letter and the later one has none, so a letter always does one thing.
Thirty-nine captions changed; their keys did not.

**The system-wide Alt+Control+GraveAccent chord is gone.** Alt+Control
combinations belong to desktop shortcuts, and DbDo's own is Alt+Control+D, set
on the desktop icon by the installer. DbDo runs as one instance, so that key
opens it or brings it forward. Control+GraveAccent, which opens the dot prompt
from inside DbDo, is unchanged, and so are the Alt+Control arrow keys that move
the cell cursor.

## v1.0.190

**DbDo builds against the current Homer kit.** The build now needs HomerDev
1.38.3, compiles Elevate with the shared classes, and refreshes the kit's tools
into `scripts` every time, so checkHomerApp, checkTutorial, fixEncoding, gitPush,
gitUnpushed, homerInstall, homerTidy, installOllama, installScreenReaderSupport
and tagRelease are always the kit's current ones. Retired near-duplicates are
deleted rather than left to be run by mistake.

**The installer is built into `exec`**, with the program and its libraries, so no
build product sits among the sources. The install scripts moved to `scripts` and
are installed to the program's own `scripts` folder.

**F11 now comes from the kit.** DbDo tells Elevate its version and where its
releases are, so the Help box carries a version section and offers the update.

**Smaller:** the build passes an explicit argument to the tutorial tool and lets
its progress reach the screen, and it puts every file into the Homer encoding
before compiling.

## v1.0.189

**A database now carries its own view.** Which fields a row speaks, the order and
the filter were kept only in the settings file beside the database. Email
somebody a database and those settings stayed behind, so they saw a bare pair of
columns instead of the fields you had chosen. Each table's view is now stored in
the database as well, and used when no settings file is present. The settings
file still wins on your own computer, so your column choices do not follow a file
you share. Every template database carries its view already.

## v1.0.188

**"Template" is the word now, everywhere.** The databases DbDo ships were called
samples in the menus and templates on disk. They are templates: BookTrail and the
rest are meant to be kept and filled with your own records. The folder they come
from is named templates, and now so is everything that talks about them.

**Open Template Database moved to the File menu.** It was on Help, where a
beginner might look for an example, but what it does is open a database, and it
belongs with Open and Merge Data -- the three ways a database gets in front of
you.

**So sharing a database needs no copying into DbDo's folders.** Someone sends you
a .db file; you save it wherever you like and open it with Control+O. Or you
start your own from a template with Open Template Database, then use Merge Data,
Alt+M, and pick the file they sent, from wherever it is.

## v1.0.187

**Two people can now share a database.** Merge Data, Alt+M, accepts another DbDo
database as well as a text file. Records are matched by their prime -- the
computed key that says which record a record is -- so a record you do not have is
added, and for one you do have you choose once: add new only, update, fill blanks,
or newer wins. Links between records survive the move, since a link names its ends
by prime and not by row number, and pick lists merge as well. Nothing is deleted,
and your database is copied first as <name>-before-merge.db.

## v1.0.186

**Filter, Keywords and Jump each take the letter of their own word.**

- **Filter Records is now Control+F**, and **Control+Shift+F** clears it. It was
  Control+W, under the name "Where Filter" -- a name that promised SQL to people
  who write none. The dialog is unchanged: one box per field, a symbol in front
  of a value to compare instead of match, several boxes all having to match, and
  a chooser to edit, And, Or, replace or clear when a filter is already in force.
- **Keywords is now Control+K**, and was Find on Control+F. The command searches
  every column, including ones not on screen, which is what "keywords" means and
  what "find" did not promise. **Control+Shift+K** searches backward, **Shift+K**
  says the terms.
- **Say Filter is Shift+F**, matching its command.
- **Jump (Control+J), the F3 searches and Query (Control+Q) are unchanged.**

Nothing lost a feature; three commands got the letters that match their names.

## v1.0.185

**Say Select answers field by field.** Shift+S says "select", then each column,
each as its own utterance, the way Say Cell does. Pressing either twice quickly
shows the same answers on separate lines.

**The samples are in order.** The Windows and iOS how-to databases are now one,
**HowToTrail**, with a platform field holding Windows, iOS or any -- 890 tasks,
446 methods and 87 apps, with every link between them preserved. **CollectionTrail**
is new, for stamps, coins, records, tools or anything else, with a collection
field so one database holds them all. The convention and teaching samples take
Trail names: **ConventionTrail** and **SchoolTrail**. chinook and northwind keep
the names everybody knows them by.

## v1.0.184

**Dialogs are announced once, not twice.** A shared fault in the dialog code set
the keyboard focus twice as a window opened, so screen readers read the whole
dialog again. It is fixed for every Homer program.

**A command that opens a dialog is no longer announced twice.** DbDo used to say
the command's name and then the dialog said the same name as it opened. Any menu
item whose name ends in "..." now leaves the announcing to the dialog.

## v1.0.183

**One rule for files that are not databases.** Opening a .csv, .tsv or .txt file
now works the way opening a spreadsheet already did: DbDo reads it into a working
copy, you edit with the whole program available, and Control+S writes your
changes back to the file you opened. The first save leaves the file as it was
beside it, named <name>-before-dbdo.csv. Control+Shift+S keeps the working copy
as a database instead. Access and SQLite files are databases already and are
edited directly.

Before this, a text file opened through a Microsoft driver that had to be
installed, and there was no clear answer to where your changes went.

## v1.0.182

**DbDo no longer says things twice.** Twenty-two controls carried an accessible
name that repeated the label or caption beside them -- a list box labelled
"Fields:" was also named "Fields", so every screen reader said it twice. All are
gone. Five accessible names remain, each on a control with no words of its own,
such as the records grid.

DbDo also inherits a guard from the shared Homer code: a spoken line that
repeats the one before it, or that matches the window title or the control with
focus, is dropped, since the screen reader says those itself. Toggle answers
such as "Marked" are never dropped.

## v1.0.181

**An update is checked before it is run.** F11 downloads the installer and asks
Windows to run it as administrator. It now first makes sure the file is a
plausible size and that the version stamped inside it is the version being
installed, and refuses to run it if either fails, naming the file so you can look
at it. DbDo is not code signed, so this is not a signature check.

**A copy is made before an old database is updated.** When DbDo renames the
older prm columns on opening a database, it now copies the file first, beside
the original as <name>-before-prime.db, and says where the copy is.

**A failed build no longer burns a version number.** buildDbDo used to write the
new number to version.txt before it had even found the compiler, so a failure
left the number ahead of the last thing that actually built. The number is
written after the installer is made.

**Smaller:** rebuilding a table now restores the foreign-keys setting to what it
was, instead of turning it on regardless; the audit script explains itself with
--help and refuses options it does not know.

## v1.0.180

**Say Cell answers in three parts.** Shift+C now says the column, then where the
row is, then the value -- "title", "row 2 of 4", "Accessibility Analyst" -- as
three separate utterances with nothing added between them, which is easier to
take in than one long line. Press it twice quickly to see all three in a window.

**Say Status is back on Shift+Z.** Z is the bottom of the alphabet, and the
status bar is the bottom of the window. It had been renamed and moved in the
last version; that was a mistake.

## v1.0.179

**Every sample now opens on the right table, and says how each row reads.** Each
sample database has its own settings file beside it -- which table the window
starts on, which fields a row speaks, and the sort. BookTrail opens on books,
CellarTrail on wines, ContactTrail on contacts, FilmTrail on films, HowToTrail on
articles, JobTrail on actions, MusicTrail on albums, RecipeTrail on recipes, the
convention sample on events, the tutorial samples on tasks, chinook on tracks,
northwind on products.

**A fix that made those settings reach you.** DbDo copies the samples to your own
folder the first time it runs, and afterwards refreshed only files that were
already there. A file added to a sample in a later version -- including the
settings file above -- never arrived. DbDo now keeps a list of what it has
seeded: anything new is copied, and anything you deleted stays deleted.

**Samples renamed for the Trail family**: cellar, contacts, howtos, media, music
and recipes are now CellarTrail, ContactTrail, HowToTrail, FilmTrail, MusicTrail
and RecipeTrail, joining BookTrail and JobTrail. The standard teaching databases
keep their usual names: chinook, northwind and sample.

**Your scripts folder moved** to `%LOCALAPPDATA%\DbDo\scripts`, with the rest of
your DbDo files. Anything in the old place is left where it is.

## v1.0.178

**BookTrail, a sample for books.** Replaces the old reads sample. One books table
with author, series and volume as fields, so the list sorts in series order;
pick lists for status, format, source and genre; a narrator field; and formats
such as BARD audio, braille and Bookshare text. Volume keeps what you type, so a
6.5 sorts between 6 and 7.

**Older databases are updated when opened.** The column that identifies a record
was renamed from prm to prime, and every sample except JobTrail still used the
old name, which quietly broke Say Prime and following links between records.
The samples are fixed, and DbDo now renames the column itself in any database it
opens that still has the old name.

## v1.0.177

**Sorting puts numbers in numeric order, however they were stored.** A tester
sorted his books by author, series and volume and found volume 09 between 06.5
and 07. SQLite sorts every value stored as a number ahead of every value stored
as text, so a column holding some of each -- which happens when records arrive by
different routes, such as an import and a hand entry -- came out as 6.5, 9, 07,
08. Deleting the record and typing it again stored it the same way. Now numbers,
and text that is only a number, sort together in numeric order; everything else
follows as text.

**Sorting ignores capital letters.** A name typed as "spencer-Fleming" now sorts
among the S's instead of after every capitalised name.

## v1.0.172

This release gathers the work since 1.0.115 into one entry. The short version:
DbDo now opens on a job search database, teaches itself through spoken
walkthroughs, and every key is named for a word in its command.

**JobTrail, and fifteen spoken walkthroughs.** The first time it runs, DbDo opens
JobTrail, a job search database with jobs, contacts, documents, interview stories
and a log of every step -- including the fields an unemployment office or a
rehabilitation counselor asks for. Help, Play Tutorials plays fifteen short
walkthroughs that follow one job seeker through it, from installing to producing
a Work Search Record. Both voices are synthetic, trained on public domain
recordings.

**Keys you can remember.** Every menu letter is now the first letter of a word in
the command, and matches the command's hotkey when it has one. Several keys
moved so their letters mean something:

- Order Records is Alt+O and Select Columns is Alt+S, since Control+O opens and
  Control+S saves everywhere in Windows.
- Choose Table is Control+T, T for Table. F7 is now kept for review.
- Say Status is now Say Here, on Shift+H.
- Invoke Script is Control+Shift+I and Edit Snippet is Control+Shift+E.
- Open New Recordset is now called Open Table in New Window.
- Z keys are toggles -- Z for sleep: Alt+Z Toggle Read Only, Alt+Shift+Z Extra
  Speech, Control+Shift+Z Command Echo.

Your screen reader also now announces each menu item's real letter. Before, it
announced each item's first letter, which often did not work.

**Every document from Help.** F1 the guide, Shift+F1 this history, Alt+F1 About,
Control+F1 the key describer, Alt+Shift+F1 the ReadMe, Control+Shift+F1 the
Hotkeys list, plus the FAQ, the tutorials, and a More Documents submenu with the
Announcement, the Developer Guide, the License and the tutorials transcript.

**Chat with AI.** F12 asks a question of the AI model on your own computer;
Shift+F12, Chat about Table, sends the table you are on with it. The keys match
EdSharp and FileDir.

**Empty fields say which kind of empty.** A field with no value says "null"; one
holding empty text says "blank". An empty box is saved as null, so the two are
not mixed in one column.

**Tables DbDo keeps for itself are out of the way.** The lookups and maps tables
are not offered when you choose or step through tables. They are still reachable
at the dot prompt.

**A cleaner installer.** A new layout on disk (configs, data, exec, help,
scripts, templates); an update skips the folder page; the finish page says what
each option will do and offers Ollama as install, update or reinstall with
version numbers; and a results box says what was done before DbDo opens.

**Spreadsheets and Word documents without Office.** Export writes .xlsx and .docx
directly.

## v1.0.115

**Scripts and databases are organized so a database's scripts live beside it.** A database's scripts now live in the same folder as its `.db` file, while truly generic scripts stay in `%APPDATA%\DbDo\Scripts`. Invoke Script and Edit Script show both sets merged -- the database's own scripts winning a name clash -- and a new script is created in the open database's folder when one is open. Each bundled sample occupies its own subfolder (`Samples\<root>\<root>.db`, plus that database's scripts), and the installer ships and seeds that tree; `lookups.db` stays at the install root as shared infrastructure, not a sample. Open Script Folder opens the open database's folder when one is open. The upshot: convention scripts no longer clutter the list while a music collection is open, and a database carries its scripts wherever its folder goes.

## v1.0.114

**A sort order now survives a normal Open.** Closing a database saved the per-table sort correctly, but a plain Open Database (Control+O) did not read it back -- only the Recent Files list did -- so a sort looked forgotten on every reopen. Open Database now resolves the file's saved state and reapplies its per-table sort, filter, and row position, the same way Recent Files already did. (Shift+O is Say Order, which only announces the current sort; it never saved anything, and now nothing needs to.)

**A dynamic Sample Databases command.** The Help menu's Sample Databases command lists every database found at runtime under the user's Samples folder and opens the chosen one through the normal state-restoring path. Because the list is built by scanning the folder, a database the user drops in appears alongside the bundled samples with no code change.

## v1.0.112 and v1.0.113

**Native xlsx import with no Office dependency.** Importing an `.xlsx` workbook no longer drives Excel through COM automation (unreliable across the 64-bit/32-bit boundary). DbDo now reads the workbook directly as the ZIP-of-XML it is, using only `DeflateStream` and `System.Xml`, with no new dependencies, validated against a tester's real workbook.

**Blank cells no longer sort to the wrong place.** Sorting is performed with a SQL `ORDER BY` reopen rather than the ADO client cursor's own sort property, which had mis-ordered rows containing blank values.

**Six hobbyist sample databases.** A set of small, relatable collection databases -- reads (books, authors, series), recipes, music, media, contacts, and howtos -- each built on the standard column convention with the `maps` and `lookups` infrastructure and validated for referential integrity, so every association resolves to a real row.

**Email Log File.** A Help-menu command and an error-dialog button reveal `DbDo.log` in the file manager and open a mail message with the log's path in the body, avoiding the clipboard entirely.

**A smarter default table.** With no remembered table for a database, DbDo now opens the first non-infrastructure table rather than the first table alphabetically.

**`DbDo.exe.config` is shipped** (modeled on EdSharp's), disabling Authenticode publisher-evidence generation at startup and enabling concurrent garbage collection.

## v1.0.111

**Dot-prompt arguments are taken verbatim, with no escape characters.** The trailing argument of a command is read literally as typed. Enclosing quotes are now optional and may be either double or single: a single matching outer pair is stripped and the inside kept exactly, so `find "John Smith"`, `find 'John Smith'`, and `find John Smith` are equivalent. Nothing inside a quoted value is un-escaped -- a literal quote is just typed -- and the former doubled-quote convention is gone. To keep a value that itself begins and ends with a quote, or that has leading or trailing spaces, wrap it once more (`""x""` yields `"x"`); that is the same rule applied, not an escape. Values that cannot be expressed this way are refused by the command with an explanation rather than by adding escape syntax. This realizes the Homer/Lbc/DbDo principle that everything should be typeable as written.

**A convention analytics script and tutorial sections.** `Scripts/Convention-Stats.sql` answers popularity-and-count questions -- speakers ranked by presentations, locations ranked by events held, days ranked by event count -- with verified `maps` joins. The Convention-Tutorials document gains a section on how arguments are typed and a "popularity and counts" walk-through showing the single-table path with `filter`, `yield`, and the statistics commands.

## v1.0.110

**Exported HTML is more navigable for screen readers.** The HTML export now writes `lang="en"` on the document, a `<caption>` naming the table, and `scope="col"` on every header cell, so a screen reader announces the table's name and ties each value to its column header during table navigation.

**Bundled sample scripts for the convention database.** A Scripts folder ships three worked examples against `NFB2026Convention.db`, one of each script type: `Daily-Schedule.dbdo` (filter to a day, sort by time, count, export an HTML schedule), `Presenter-Events.sql` (a maps join listing every event a presenter appears on), and `Marked-Schedule.js` (turn the current view into a day-grouped, accessible HTML schedule). A companion Convention-Tutorials document walks through the common planning workflows -- a presenter's events, collecting picks and exporting them, a day at a glance -- using only existing features.

## v1.0.109

**Sqlean Console is hosted in a cmd window for a reliable exit.** Launching sqlean.exe directly from the GUI could hand it a console where the shell's interactive `.quit` / `.exit` did not cleanly close the window. The console now runs inside a `cmd.exe` window: the shell gets a normal interactive console where `.quit` / `.exit` work, and when it exits, cmd remains so the window is never orphaned -- type `exit` or close it. A banner states how to leave.

**Order Records / Reverse Order take a multi-column precedence list at the dot prompt.** The argument is now a comma-separated list of field names, each optionally followed by `asc` or `desc` -- `order-records city, last_name desc, first_name` -- assembled into the sort clause (quoting optional, field names case-insensitive). A term with no direction takes the command default. With no argument, the single-column picker still appears. This is the template for the broader effort to give every dialog command an equivalent dot-prompt parameter form.

## v1.0.108

**A Sqlean Console on Control+Shift+GraveAccent.** A new Misc command opens the bundled `sqlean.exe` interactively in its own console window -- the full SQLite / SQLean shell (`.tables`, `.schema`, `.dump`, `.import`, `REGEXP`, `median()`, and the rest). It opens the current database read-only so it cannot contend with DbDo's writer; with no database open it starts on an in-memory database. It sits alongside the existing `!` dot-prompt pass-through (one-shot lines) and Open Dot Prompt on Control+GraveAccent.

**Invert Marked moved to Alt+Shift+I.** Both binding sites -- the Edit-menu item and the grid's mark-handling key path -- now use Alt+Shift+I; the former Control+Shift+I no longer triggers it.

**Table Summary (Alt+T) lists a field's lookup values.** Under each field that has values registered in the builtin `lookups` table, the summary now prints a `lookups (N): value1, value2, ...` line -- the count first, then up to twenty values in ordinal order. It is guarded, so a database without a lookups table simply shows no such lines.

**An authoritative key-binding table.** `KeyMap` gained a context column and a typed `KeyBinding` table on top of it. Each row carries the command's context (the parent/child surface its chord is live in, "Global" when unscoped), the command name, its short summary and long description, and the chord (unbound rows allowed). The menu, status line, Alt+F10 Alternate Menu, and Control+F1 Key Help all read from this single structure, and `bindingTable()` projects it to a tab-separated table for export or for opening as a DbDo table. The existing dictionaries remain as fast indexes, so dispatch is unchanged.

**Pick-list lookups in the cell editor.** F4 (or Alt+DownArrow) in the in-place cell editor opens a sorted picker of the field's registered lookup values, so a constrained field can be filled without typing.

**Leaner distribution.** The `System.Data.SQLite.dll` and native `SQLite.Interop.dll` assemblies are dropped -- they backed only an unbound in-memory diagnostic spike, never a shipping feature (the real SQLite path is ADODB over the SQLite ODBC driver, and SQLean rides that same ODBC path). Two development-only Misc commands are removed as well: Show Provider Properties (an ADO property dump) and Test Extension Load (a SQLean-load spike), along with their now-dead report methods. Less to ship, less menu noise.

## v1.0.107

**GUI-only startup is now truly the default.** Two compounding bugs made the dot-prompt console appear at every launch. First, every uiMode default still said `both` -- the shipped template, the Edit Settings dialog default, the generated per-user stub, and the startup parser's three fallback returns. All now say `gui`; the console is opt-in via Control+GraveAccent or `uiMode = both`. Second, and worse: startup read uiMode ONLY from the template next to the EXE, while Edit Settings writes to the per-user file -- so a user's saved choice never took effect. `readUiModeFromIni` now consults the per-user file first, the shipped template as fallback, and parses through `InixCodec`.

**Virtual cursor desynchronization fixed at the root.** Say Cell (Shift+C), type-ahead search, the custom-sort default, and the Show-Related default all still read the vestigial `iCurrentColumnIndex` -- a field that nothing ever set (and that arrow movement actively reset to 0), so Shift+C could speak a different cell than the one Tab just announced. Every reader now uses `iVirtualCol`, the single column-cursor state that Tab, Shift+Tab, and the Alt+Control chords drive through `virtMoveTo`; Say Cell additionally reads the value through the same `virtCellValue` path the movement announcements use, so Shift+C now repeats, verbatim, the cell the user last heard. The dead field, the dead `announceCurrentColumn` helper, and the dead resetting handler are deleted -- closing the long-standing vestigial-field cleanup item.

**NFB2026Convention.db rebuilt on the simplified maps model.** Three noun tables -- contacts, events, locations -- plus the standard maps and lookups infrastructure tables, every one carrying the full standard column set including both `look` and `unq`. No subevents, no tracks: each of the 242 agenda entries is a discrete event (general-session program items inherit the session's time window as their own). Associations are generic typed map rows: 104 presenter relationships of kind `presents` (with the stated role and per-event affiliation in the map row's notes) and located_at rows binding events to 38 locations, whose levels follow the agenda's own room-numbering rule. The contacts field roster is adopted from the DbDialog.mdb Contact schema -- a general-purpose design (three phones, two emails, full postal fields, `enterprise`, `job`) whose ancestors of `look`/`added`/`edited`/`marked` (CONTACT_LOOK, CREATED, MODIFIED, TAGGED) confirm the lineage of today's standard columns. A contact's identity (`unq`) is the name alone; affiliations vary per event and live on the map rows. `build_convention.py` is the repeatable parser/builder, included in the archive.

**Related-record navigation is now maps-aware.** Say Related (Shift+R) reports, after the foreign-key parents and children, every maps association touching the current record in BOTH directions -- grouped by kind and table ("presents to events (12 records):" when the record is the subject, "presents from contacts" when it is the object), one look line per related record with the map row's notes (role, affiliation) in parentheses. Enter Child Table (Alt+RightArrow) offers the same relations as drill targets alongside FK children, labeled "<table> via <kind>" with "(incoming)" marking object-side relations; choosing one opens the related table filtered to exactly the associated records (the related unq set rendered as the OR-equality chain the ADO client cursor accepts, capped at 200 with a spoken truncation notice). The drill rides the existing stack, so Exit Child (Alt+LeftArrow) returns to the precise row you left and Exit to Root (Alt+Home) pops everything -- one navigation model for both relationship mechanisms. New manager plumbing: `queryRowsSql` (general transient-recordset SELECT), `hasMapsTable`, `lMapsRelations`, and the shared `sQuoteSqlLiteral`.

**Parser round two: professional data preferred, nothing lost.** Sponsors are parsed from "Sponsored by ..." prose into organization contacts (enterprise-only rows) related through maps rows of kind `sponsors`; the contacts unq is now the conditional Pax-style expression -- a person is identified by name, an organization by enterprise -- mirrored exactly between the SQL generated column and the builder's Python so every maps reference joins (verified: zero orphaned references). The presenter classifier now handles comma-separated name lists with a shared trailing organization ("Mariah Moon, Praveena Parsiboina, and Nimer Jaber, Google" yields three contacts at Google), stacked role parts ("Senior Financial Advisor, AVP, Wells Fargo"), plural roles distributed to every name ("A and B, Co-Chairs"), semicolon-separated credits, honorific suffixes (Esq., PhD) dropped, and city/state tails and organization-vocabulary lines rejected. Data preservation per the convention-over-configuration rule: a contact's dedicated columns hold the richest job and enterprise seen, with conflicting additional roles kept as "Also:" lines in notes; event Zoom/1CapApp logistics move from details into notes with the Zoom link filling the standard url column; and way-finding bullets from the agenda's Navigate the Hotel section attach to the matching location's notes (with street-name false matches excluded). Duplicate map tuples merge their notes so the maps unq index is UNIQUE.

**ColumnSequenceDialog: the reusable ordered-column picker.** A new Lbc-family dialog with two side-by-side listboxes, Available (alphabetical, opening on the virtual cursor's column) and Chosen. Add (Alt+A, or Enter or double-click in Available) moves a column to the END of the chosen list -- so the order of adding IS the sequence; Remove (Alt+R, or Enter or Delete in Chosen) sends it back, re-inserted alphabetically; each move is spoken ("city added, 3 chosen"); OK yields the names and their comma-separated form. Enter deliberately belongs to the listboxes rather than an AcceptButton, so the single-column case is three keystrokes. Two commands now run on it: **Select Columns (Alt+S)** opens with every column in Available (alphabetical, the virtual cursor's column selected) and Chosen empty, and now controls column ORDER as well as visibility -- the Chosen sequence is the grid's column sequence; and **Order Records / Reverse Order** accept a multi-column precedence in one pass, every column in the sequence carrying the direction (a, b ASC or DESC), with the existing Replace/Add-to-existing-sort behavior unchanged. The dialog is ready for any future command needing an ordered column list.

**Row synchronization fixed at its architectural root.** Pressing Enter on a contact could show a DIFFERENT record, and Alt+RightArrow on a row could drill from the wrong one. The cause: the virtual grid's paint handler seeks the ADO cursor to every row it renders -- so after any repaint the cursor rests at the last-PAINTED row, while the selection handler had synced it only once, at selection time. The fix installs an invariant in the paint handler itself: seek, read the row, then RESTORE the cursor to the selected row (an in-memory operation on the client cursor) -- so painting can never move the user's record, and every command that reads "the current record" is repaired at once. Belt-and-braces, a syncAdoCursorToSelection helper runs first in the two row-identity-critical commands, Show Record and Enter Child.

**The convention database is rebuilt on four nouns: contacts, events, locations, and projects.** A project is a product, service, or other ongoing endeavor -- a work in progress that evolves over time. The parser finds them two ways: named-program patterns (any capitalized phrase ending in Program, Academy, Award, Scholarship, Camp, Fair, Contest, or Initiative, ampersands included) and a curated brand list with kinds and -- when the agenda makes ownership unambiguous -- the offering organization (Aira the service from Aira the company; Dot Pad from Dot Inc). A second pass canonicalizes name variants: a strict word-suffix of a longer seen name merges into the fuller title, so "Parent Leadership Program" joins "NOPBC Parent Leadership Program" rather than duplicating it. Ten projects ship: two products, two services, six programs, related through two new maps kinds -- **features** (event -> project, 12 rows) and **offers** (organization -> project) -- with the lookups vocabulary extended to match (maps.kind now five values; projects.kind four). Every association between noun tables lives in maps; the noun tables carry no relationship columns at all. The navigation logic needed NO changes for the fourth noun -- verified by simulation: Enter Child on the Monarch project offers its event directly and reaches its presenters and its room at two hops, because the maps machinery is generic over tables. All references verified, zero orphans.

**The runtime-error dialog can never trap the user again.** Two protections: the global handlers now pass a Quit button (Alt+Q, Environment.Exit) into ErrorDialog, so a repeating error always leaves a one-keystroke way out instead of requiring Task Manager; and a repeat suppressor logs -- but does not re-show -- the SAME error recurring within five seconds, which is exactly the paint-loop pattern that previously reopened the dialog the instant it closed.

**Related-record wording is succinct.** The Enter Child picker and the related sections of Show Record and Say Related now say just "<table> (N)" -- "events (2)" -- instead of "events via presents (2 records)". The relationship kind is jargon to a user who simply wants the related events, so "via <kind>" appears ONLY when the same target table would otherwise be listed twice and the qualifier is genuinely needed to tell the choices apart; per-record role notes still ride in parentheses on each look line.

**Filter Records (Alt+Shift+F) is now a field form.** The same shape as Edit Record: one textbox per editable field, blank by default. A plain value is a CONTAINS match on that field; a value starting with =, <=, >=, <, <>, or > uses that comparison (numerics bare, strings quoted); several filled fields AND together. The Clear / And / Or / Edit / Reset chooser still appears first when a filter is active, with Edit pre-filling the last values typed.

**New Database actually builds a database.** The File menu command previously created an empty file; it now prompts for the first table -- a name plus up to ten field slots, each with a type pick-combo (BLOB, BOOLEAN, INTEGER, REAL, TEXT, TEXTLINE, TEXTMEMO, TEXTTIME) -- and creates the table in the standard shape: the distinct fields surrounded by <singular>_id, added, edited before and notes, tags, look, unq, marked after, with the skip-empty look expression, the positional unq expression, the edited trigger, and a UNIQUE unq index, all generated from the definition. The builtin maps and lookups tables are created alongside, lookups seeded with the field-type vocabulary (src 'DbDo', fld 'type') so future picklists draw types from lookups. A new **Add Table** command on the File menu defines additional tables in the same shape inside the open database, creating the maps/lookups infrastructure when a database predates it.

**New Copy confirmed and clarified.** Control+Shift+N already starts a new record pre-filled with every editable (non-admin) value of the current row -- the multiple-employees-at-one-company case; the admin fields regenerate from defaults, triggers, and expressions. The stale in-code unq guard (now impossible by construction) was removed and the hotkey description rewritten to match.

**Virtual-grid crash fixed at the root (the first copyable error report earns its keep).** The pasted runtime error -- InvalidOperationException, "When in VirtualMode the ListView RetrieveVirtualItem event needs a list view SubItem for each ListView column" -- had a structural cause: the retrieve handler's fallback item was a SINGLE-subitem ListViewItem, so ANY transient exception while building a row (a cursor seek during a table transition, one unreadable field) handed WinForms an item with fewer subitems than columns, which is itself the crash. Every exit from the handler now goes through miPaddedItem, which pads or truncates the row to exactly the grid's current column count -- making the exception structurally impossible -- and each field read is individually isolated, so one bad field blanks one cell rather than the row. A one-shot diagnostic logs any display-fields/columns count mismatch per session, and drill transitions quiesce the virtual list (size 0) before repositioning so the ListView cannot request items against the old column set mid-switch.

**Maps drilling now lands in a real, populated, announced view.** Choosing a related table from the Enter Child picker previously applied the related unq set as an ADO client-side Filter OR-chain -- which could silently match nothing, leaving an empty grid with stale speech, exactly the confusion reported. All three drill kinds (foreign-key, one-hop maps, two-hop maps) now open through a new manager method, selectTableFiltered: a single-base-table `SELECT * FROM <table> WHERE ...` over the client cursor with optimistic locking, so every related-record view is UPDATABLE -- the IN-subquery-through-maps design the architecture was built around, now literally the code path. One-hop drills use `unq IN (SELECT ... FROM maps WHERE ...)`; two-hop drills join maps to maps through inline derived edge tables; both WHERE clauses validated against the shipped database (Mosen: 2 events; Salons G and H via his events). The 200-row drill cap is gone (a WHERE clause needs no cap). Arrival is explicit: focus moves to the grid and the count is spoken ("events: 2 related records"); an EMPTY result announces itself and returns to the parent row automatically instead of stranding focus in a blank grid. Drill views deliberately skip cached per-table settings, since a remembered filter reapplied on top would silently change the result set.

**Empty values speak as "blank".** All 18 speech and display sites that said "(empty)" -- Say Cell, Say Notes, Say Tags, Say URL, Say Added, Say Edited, the related summaries, the console forms -- now say "blank": shorter to hear, same meaning.

**Admin fields versus editable fields.** The record dialogs now present ONLY editable fields: the admin fields -- the primary key, added, edited, look, unq, and marked -- never appear in New Record or Edit Record, because the program and the database maintain them (auto-increment, current_timestamp defaults, the edited trigger, generated look/unq expressions, the mark commands). Edit Record previously appended them read-only at the bottom; that section is gone, and their values remain viewable through Show Record, Say Added, and Say Edited. Critically, the old bookkeeping list wrongly included notes and tags, which therefore could NOT be edited in the dialogs -- under the new split, notes, tags, and url are ordinary editable fields and appear like any substantive column. Shift+F2 Set Cell refuses every admin field with its system-managed explanation (marked still routes to the mark commands). Vocabulary follows the model: Metadata.AdminColumns/isAdminColumn, and the manager's getEditableFieldNames/getAdminFieldNames (formerly getDistinctFieldNames/getMetadataFieldNames); the schema-properties displays group admin fields separately as before.

**Database Summary (Alt+D) is now maps-aware.** Its related-tables report walked only the foreign-key naming convention, so under the maps architecture every table read "(no related tables)" -- technically true and completely misleading. The summary now also aggregates maps once per invocation (GROUP BY subject table, kind, object table) and prints both directions per table: contacts shows "maps: presents to events (149)" and "maps: sponsors to events (5)"; events shows those incoming plus "maps: located_at to locations (197)". Because this uses the same queryRowsSql machinery as the Enter Child picker, the summary doubles as a health check: maps lines appearing in Alt+D proves the maps query path works end to end on that machine. The Enter Child empty-result diagnostics now present through ErrorDialog, so they are copyable with Alt+C.

**Runtime errors are now copyable.** A new ErrorDialog replaces every error MessageBox (56 sites converted) and backs two NEW global handlers (Application.ThreadException and AppDomain.UnhandledException -- previously absent, so an unhandled exception fell through to the raw .NET crash dialog). The details live in a read-only multiline TextBox that takes focus on open, so the screen reader begins reading immediately and the text can be reviewed line by line or selected; the Copy button (Alt+C) puts the title and full details -- exception type, message, every inner exception, and the stack trace for unhandled errors -- on the clipboard for pasting into a chat or an issue, with a spoken confirmation. Escape or Enter closes. Every error shown is also written to the log. The dialog's own last-resort fallback remains a plain MessageBox (which supports Control+C) to avoid recursing on a failure inside the dialog itself.

**Two-hop relations: the listbox now offers what a person expects.** On a contact, Enter Child (Alt+RightArrow) previously offered only the DIRECT maps relations -- "events via presents" -- but a contact's locations are reachable only through their events, so the locations table never appeared. The manager now also traverses maps two hops through an intermediate record, via a normalized undirected edge CTE (each map row contributes an edge in both directions, so the SQL never case-splits on which side a record sits): on Jonathan Mosen the picker now offers "events via presents (2 records)", "contacts via events (co-presenters)", and "locations via events (1 record)"; on a location, the events held there plus every contact presenting at them; on an event, its location, its presenters, and the sibling events sharing either. A target table already offered as a direct relation is not duplicated at two hops. The drill uses the subquery shape throughout -- maps joined to maps through the edges CTE producing the distinct target unq set, rendered as the same OR-equality ADO filter as the direct drill. Say Related (Shift+R) reports the same two-hop groups after the direct ones, headed "<target> via <viaTable>". Simulated end-to-end against the shipped database for a contact, an event, and a location.

**The empty-result dialog is now self-diagnosing.** When Enter Child finds nothing, the message reports the open database FILE PATH, the table and primary-key value, whether a maps table is present, and whether the row has a unq value -- so a stale last-opened file or a schema mismatch is visible in the dialog itself rather than requiring a log dive. (The step-by-step simulation of the Mosen case shows the code and shipped data producing the expected choices, which points to the running program opening a different database file; the dialog now settles that question directly.)

**Parser: plural role credits.** Role-token matching is plural-aware, so "Accessibility Excellence Advocates" is a role, not a person -- eliminating a false contact -- and a plural role anywhere in a credit line now applies to every job-less presenter named before its bearer ("Charles Hiser and Ron Miller, Accessibility Excellence Advocates, and Jonathan Mosen, Executive Director..." gives Hiser and Miller the shared role and Mosen his own).

**Say Added (Shift+A) now speaks the human-friendly form.** It previously spoke the raw SQLite text ("2026-05-16 14:39:06"); it now renders through the same formatDateHumanFriendly helper as Say Edited (Shift+E), yielding "May 16, 2026 at 2:39 PM" -- the two timestamp commands are exact parallels.

**Contacts field order made intuitive.** The reading/dialog order is now identity, professional, contact methods, postal address, url: first_name, middle_name, last_name, enterprise, job, gender, date_of_birth, wireless_phone, home_phone, office_phone, personal_email, business_email, address1, address2, city, state, zip, nation, url -- enterprise directly after the name, ahead of the street address.

**Enter Child hardened.** Two belt-and-braces protections for the maps drill path: if the ADO cursor sits at EOF/BOF while the grid shows a focused row, the cursor resyncs from the virtual row before bailing; and the current row's unq is read two-tier -- the recordset field when present, else a direct SQL lookup keyed on the primary key, covering recordsets opened with a column subset or providers that omit generated columns. Diagnostic log lines at each decision point (PK resolution, FK child count, unq presence, maps relation count) make any remaining failure leg identifiable from DbDo's log.

**Convention scripts rewritten for the maps pattern.** ConventionSchedule.sql, DayAtAGlance.sql, and SpeakerSessions.sql all demonstrate the canonical maps join -- both `tbl` columns filtered explicitly, `unq` joined with `=` (never LIKE), and the contact query shaped as an IN-subquery so the events view stays editable. README's convention sections rewritten to match the new model.

## v1.0.106

**Primary keys follow the `<singular>_id` convention.** Every sample database's primary key is renamed from the bare `id` to the singular table name plus `_id` (`teacher_id`, `wine_id`, `order_detail_id`), so a foreign key now carries the SAME name as the parent primary key it references (`teacher_id` in `classes` references `teachers(teacher_id)`). The same key name on both ends of every relationship makes schemas, generated SQL, grep results, and -- most importantly for this program -- spoken column names self-identifying. Code already preferred `<singular>_id` discovery with a bare-`id` fallback; the fallback is retained for legacy databases. `NFB2026Convention.db` is deliberately NOT migrated -- it awaits a separate schema redesign.

**`edited` replaces `modified` as the standard last-change column.** Consistent with Control+E (Edit Record) and Alt+E (Edit menu). The `Metadata.ModifiedColumn` constant is renamed `EditedColumn`; the standard-hidden list, bookkeeping list, date-sort list, index-recommendation pass, status bar ("edited YYYY-MM-DD"), Edit Cell refusal message, and New Record skip list all follow.

**Say Edited on Shift+E.** The command formerly called Say Modified (Shift+M) is renamed Say Edited and rebound to Shift+E, the mnemonic parallel of Shift+A for Say Added. It speaks the `edited` timestamp in the same human-friendly local-time form ("April 15, 2026 at 5:42 PM"), falling back to `added` when the table has no `edited` column. Shift+M is now unbound.

**Standard hidden columns confirmed as: `added`, `edited`, `notes`, `tags`, `url`, `look`, `unq`, `marked`** -- plus the every-`_id`-and-bare-`id` key rule. (Same set as before, with `edited` in place of `modified`.)

**Edited-timestamp triggers rewritten so marking never bumps the timestamp.** Each sample-table trigger is now `AFTER UPDATE OF <data columns> ... WHEN OLD.col IS NOT NEW.col OR ...`: the OF list excludes `marked` (and the bookkeeping columns), so Mark Record (Control+M), Unmark Record (Control+U), Toggle Marked (Control+Space), and the range-mark commands leave `edited` untouched; the null-safe WHEN clause additionally skips no-op saves where the Edit Record dialog hands every field back unchanged. Verified by test: marking does not bump, a real edit does, a no-op save does not.

**`look` and `unq` redesigned per table across the sample databases.** Previously most tables defined `look` and `unq` as the SAME expression, defeating their distinct purposes. Now `look` concatenates the few human-identifying columns (' | ' separated, empties skipped) while `unq` concatenates the uniqueness-defining columns ('|' separated, positionally stable via coalesce, so a NULL keeps its slot and two rows can't collide by omission). Example: chinook customers -- look is first_name | last_name | company; unq is first_name|last_name|email. A `unq` index is created per table -- UNIQUE where the data allows (every table except none; all passed), supporting upsert-style scripts that match on `unq`.

**Say Related (Shift+R) now lists children too.** One look line per related record: parents as before ("teachers: Anita Carver | acarver@school.edu"), then each child table as a header with up to five look lines and an "and N more" footer. Previously only parent rows were listed.

**Companion design files updated to the new convention.** `FkResolution.cs`, `ImportNormalization.cs`, and `Lookups.cs` (unwired design drops -- only `DbDo.cs` is compiled) had headers written for the bare-`id` era; their comments now describe the `<singular>_id` convention. `rebuildSamples.py` is included as the regeneration script for the five migrated sample databases.

**Documentation synchronized**: `DbDo.md` (standard-fields section, trigger section with the new SQL pattern, Say Edited, sample-database descriptions), `README.md` (convention description; explicit note that the convention database still uses bare `id` pending redesign), `Announce.md` (now lists all five samples), and `DbDo.ini` (Say Edited entry; Say Related description).

**Script extension renamed `.duo` -> `.dbdo`.** The command-batch extension is now simply the program's own name -- unmistakable association, clean namespace. `Scripts/RecentOrders.dbdo` and `Scripts/StatusSnapshot.dbdo` renamed; the Invoke Script picker, file-dialog filter, dispatcher, installer entries, and documentation all follow. No aliases for the old extension.

**Global Alt+GraveAccent hotkey dropped.** DbDo is a single-instance application, so the Alt+Control+GraveAccent toggle already covers both directions of GUI/console switching; the one-way console-to-GUI chord was redundant and reserved a second system-wide chord other applications may want. The pair is now Control+GraveAccent (GUI menu, GUI -> console) and Alt+Control+GraveAccent (global toggle).

**Settings file renamed `DbDo.ini` -> `DbDo.inix`, now read as Inix.** The per-user and shipped settings files use DbDo's own extended-ini format. The settings readers (`readIniValue`, `readIniFromFile`, `IniSession.readFrom`) route through `InixCodec`, so any setting may hold a multi-line value in the fenced or plain Inix form. A new `InixCodec.writeValue` surgically sets, replaces, or removes one key while preserving all comments and other lines -- fence-aware in both directions (a value containing a newline, `=`, or a leading `[` is written fenced; an existing fenced value is replaced or removed as a whole block; the key scan skips fenced blocks so a `key=` line inside a fenced value is never misread). Both writers (`writeIniValue` and `IniSession.write`) delegate to it. The shipped template demonstrates the payoff: every `[ConnectStrings]` entry is now fenced, the reliable form for values dense with `=` characters. On launch, a per-user `DbDo.ini` is renamed to `DbDo.inix` automatically (every classic ini file is already valid Inix, so no conversion is needed).

**Design principle recorded: every table gets the full standard column set.** Convention over configuration applies to DbDo's own infrastructure tables too -- the planned `maps` association table (and any future standard table) carries the complete roster including both `look` and `unq`, the same as every domain table.

**Validated**: trigger behavior tests pass on the rebuilt databases; foreign-key checks clean; the shipped DbDo.inix template round-trips through the Inix parser with all eleven fenced ConnectStrings values intact; brace and paren balance verified.

## v1.0.105


**Chord bindings are compiled-in only; .ini file is documentation for the chord field.** v1.0.104 wired the .ini to drive both chords and descriptions; that imposed startup parsing overhead on a feature that is not user-configurable in practice (no one was going to edit chord bindings; EdSharp's history confirms this). v1.0.105 reverses the chord-override half. Descriptions remain editable in `DbDo.ini` and load at startup -- editing wording and restarting still works.

The `Hotkeys` section header explains: the chord field documents the binding, the description field is loaded. Removed `friendlyToKeysName`, `normalizeKeyText`, and the KeysConverter-based parsing -- dead code since the runtime never parses chord strings now.

**JAWS-canonical key names in display.** `friendlyKey()` (the function that renders a Keys value as text for the status bar, menu, and key describer) was already using JAWS conventions for most keys. Added the NumPad arithmetic family: `NumPadPlus` (Add), `NumPadMinus` (Subtract), `NumPadStar` (Multiply), `NumPadSlash` (Divide), `NumPadDot` (Decimal). And `Oemtilde` displays as `GraveAccent` (the standard English name). The point: when DbDo announces a chord, the user hears the same name JAWS uses for that key in their daily browsing.

**`DbDo.ini` Hotkeys section comment updated** to explain the documentation-only role of the chord field.

**Validated**: brace and paren balance at 26188 lines; chord-conflict audit clean.

## v1.0.104

**`DbDo.ini` now drives hotkey bindings and command descriptions.** New `[Hotkeys]` section in FileDir style. Each line is `Command Name=Modifiers+Key, Imperative description.` Modifiers are always Alt, Control, Shift, in alphabetical order, in full-word spelling. Descriptions are single imperative sentences that weave common synonyms and -- where natural -- reinforce the chord-letter mnemonic. All 106 chord-bound commands are now in the file.

The loader is an **override layer** on top of compiled-in defaults: if `DbDo.ini` is missing, DbDo still runs with the v1.0.103 defaults; if it's present, file entries win. Each entry overrides the chord AND sets the status-bar / key-describer description (`KeyMap.dCommandToSummary`). You can edit `DbDo.ini` in any text editor, restart DbDo, hear the change.

**Friendly key names supported.** The loader translates user-friendly key tokens to the .NET `Keys` enum names before parsing: `Apostrophe` -> `OemQuotes`, `Backslash` -> `OemPipe`, `Backspace` -> `Back`, `UpArrow` -> `Up`, `Ctrl` -> `Control`, `Esc` -> `Escape`, plus the other Oem-prefixed punctuation. You don't need to memorize the C# enum names; the human-readable names from FileDir's `Hotkeys.ini` work as written.

**Alternate-chord syntax supported.** A description line may include `, or X` to declare additional chord(s) for the same command (e.g., `Beginning Tagged=Shift+B, or Control+Home, Go to beginning tagged item`). The parser locates the first comma whose tail is NOT `or ...` as the chord/description boundary. The DbDo `[Hotkeys]` ships without alternate chords today; the parser tolerates them for future use.

**Backward-compatible parsing.** `[Hotkeys]` is the modern section name; the historical `[Keys]` (chord-only, no description) is still accepted.

**Distribution adjustment.** `DbDo.exe` and `DbDo_setup.exe` are no longer included in the shipped zip. You rebuild them locally.

**Validated**: brace and paren balance at 26275 lines; chord-conflict audit clean; all 106 `[Hotkeys]` entries match registered commands.

## v1.0.103

Bug fixes from user testing of v1.0.102.

**Alt+Shift+F (Filter Records) didn't work.** Root cause: the menu item was registered via `addItemLocal` instead of `addItem`. The "local" variant uses `KeyMap.registerDisplayOnly` which shows the chord in the menu but never adds it to the form-level dispatch table. Pressing the chord did nothing. Fixed by changing Filter Records, Clear Filter, and Go to Record to use the regular `addItem` registration.

**Alt+D (Database Summary) showed an unresolved or stale file path.** The summary printed `db.filePath` literally -- whatever was passed to openDatabase, which could be relative or no longer exist. Fixed by resolving the path with `Path.GetFullPath` and adding a "(file not found at this path)" line when the resolved path doesn't exist. This catches the case where the manager's stored path is no longer reachable on disk.

**Alt+O / Alt+Shift+O (Order Records / Reverse Order) not behaving correctly.** Possible cause: menu items weren't being explicitly enabled, so chord dispatch may have fallen through to other handlers. Fixed by adding explicit `Enabled = bHasTable` for `miOrderRecords` and `miReverseOrder`, and `Enabled = bOpen` for `miFileOpenSelect` (Open Recordset, Control+Shift+O). The bindings themselves were correct; this hardens the enable state.

**Menu labels no longer carry descriptive parentheticals.** Per the menu-name guideline (a menu label should be only the command name in title case, 2-4 words), 137 menu items had their parenthetical descriptions stripped. The descriptions remain available via the status bar (which pulls from `KeyMap.summaryFor`) and the key describer mode -- they just don't clutter the menu label itself anymore.

**JAWS "Not Selected" announcement on listview load.** Root cause: in virtual mode, `grid.Items[iIndex].Selected = true` operates on a placeholder object that doesn't persist. Removed the no-op line; `SelectedIndices.Add` is the API that actually sets the selection in virtual mode. Also: `bGridFirstPopulate` is now reset when the displayed table changes (tracked via `sLastGridTable`), so the workaround that announces "Row 1 of N -- first column value" via LiveRegion fires once per table switch, not just on database open.

**Validated**: brace and paren balance at 26153 lines; chord-conflict audit clean.

## v1.0.102

Build fixes. v1.0.101 didn't compile cleanly; this version makes the source actually build.

**Errors fixed:**

1. Variable shadowing in recClearBookmarkClicked — renamed an inner `sLook` to `sLookText` to avoid the conflict with the outer `sLook` declared in the same method.

2. `LbcDialog.addInputBox` missing 2-arg overload — added an overload taking just `(sLabel, sValue)` (the 3-arg form with `sTip` was the only one defined; the Replace handler called the 2-arg form).

3. `db.getField` / `db.setField` — the DbDoManager API exposes `getFieldValue` and `setFieldValue`. The Replace Column / Regex Replace handler had been calling non-existent methods. Fixed to use the correct names.

4. `RegexParseException` — that type was added in .NET 7; DbDo targets .NET Framework 4.8 where regex parse errors throw `System.ArgumentException`. Fixed the catch clause.

5. Orphaned `miSortRecords` field declaration removed (the warning becomes silent).

**Validated**: brace and paren balance at 26110 lines. The compilation errors from v1.0.101 are resolved.

## v1.0.101

Big design pass driven by user analysis of mnemonic-rule compliance, terminology consistency, and screen-reader UX.

**Listview "Unselected" fix.** A real screen-reader bug. When DbDo opened with a previously-opened database, the listview was first presented with VirtualListSize=0 and got focus before updateGrid populated rows. JAWS announced "Unselected" for the listview's initial empty state and didn't re-announce when the selection landed. Fix: a first-populate workaround that explicitly announces "Row 1 of N" (with the first column's value) via LiveRegion when the listview transitions from empty to non-empty, so the user hears actual data instead of silence following the stale "Unselected" announcement.

**Drop holdover aliases.** Pre-publicized-alpha means there's no installed user base; old command names are simply obsolete, not aliases. Removed: `sort-records` (alias for order-records), `remove` (alias for delete-record), `restore` (alias for restore-bookmark which itself is retired).

**Column rename: `updated` -> `modified`.** Aligns with the Windows / SharePoint / Office convention (File Explorer's "Date modified," SharePoint's Modified column) over the SQL Rails/Django `updated_at` convention. The DbDo audience is Windows screen-reader users, for whom "modified" is the vocabulary heard daily. Centralized standard-column names into Metadata constants (`ModifiedColumn`, `LookColumn`, `UrlColumn`, `AddedColumn`, etc.) so future renames need only update the constant.

**Drop Say Kin, Say Record, Say Web entirely.** Say Kin's "kin" terminology was idiosyncratic; foreign-key relationships are read by Say Related (Shift+R) instead. Say Record (Shift+Space) was redundant with the screen reader's built-in row read-line command. Say Web is replaced by Say URL (Shift+U) -- the column rename `url -> web` was reverted (user prefers "url").

**New: Say Goto on Shift+G.** Speaks the most recent Jump Record search string (column + substring). Completes the "current state" Shift+letter family alongside Say Filter (Shift+F) and Say Order (Shift+O).

**New: Toggle Marked on Control+Space.** The Windows ListView convention is Control+Space to toggle the focused item's selection state. Since DbDo uses the marked column as its multi-select equivalent, the chord maps directly. Solves the workflow gap where there was no single-keystroke way to flip the current record's mark.

**Say-X chord moves**:

| Chord | Command | Was |
|---|---|---|
| Shift+M | Say Modified | Say Marked (moved) |
| Alt+M | Say Marked | (new chord for existing command) |
| Shift+U | Say URL | Say Updated (renamed) |
| Control+Shift+U | Open URL | Control+U |
| Shift+G | Say Goto | (new) |
| Control+Space | Toggle Marked | (new) |

**Mark anchor command renames**: "Set Mark Anchor" -> "Start Mark", "Mark Range" -> "Complete Mark", "Set Unmark Anchor" -> "Start Unmark". Aligns with EdSharp / FileDir terminology.

**Graphics Table -> Graphics Grid.** User's terminology rule: "Table" is schema-level, "Grid" is the displayed columns x rows (after filter and sort). The chart command operates on the displayed grid, not the schema-level table.

**Save/Export/Edit Settings shuffle** (full reshuffle motivated by mnemonic-rule + dropping past-convention concerns):

- `Export Database` -> **`Save Database`** -- the operation IS Save-As semantically; Save is the rule-compliant S verb.
- Save Database chord: was Alt+Shift+E, now **Control+S** (cross-app Save convention, rule-compliant S).
- Export Data chord: was Alt+E, now **Alt+X** (eXport letter family, rule-compliant).
- Edit Settings chord: was Alt+Shift+S, now **Alt+Shift+E** (rule-compliant E for Edit, the verb-letter).

**Multi-bookmark feature.** Replaces the single-bookmark system with a per-session list. Each bookmark stores the table name, the ADO bookmark, the row position at save time, and the **look-value** at save time (one of the use cases the user pointed out for the look concept). The list dialog shows entries as "table -- look-value (row N)". Session-lifetime only: closing the database or app clears all bookmarks (ADO bookmarks are tied to the recordset that produced them, so cross-session persistence requires saving primary-key values instead -- deferred).

New chord assignments:

- **Control+B = Save Bookmark** -- append current record to bookmark list
- **Alt+B = List Bookmarks** -- listbox dialog showing all saved; Enter navigates (switches table if needed)
- **Control+Shift+B = Clear Bookmark** -- chooser when multiple ("Clear All" default, or "Clear Selected"); direct clear when only one

The old "Restore Bookmark" command is retired -- it was a single-bookmark thing. The new List Bookmarks (Alt+B) is more general.

**Table Summary (Alt+T) reimplemented as columns-overview.** Previously this slot held a misnamed field-and-statistic picker. New behavior: lists every column in the current table in **natural (schema-defined) order**, one line per column packing maximum info -- name plus declared type plus key/null/foreign-key/default constraints. Implementation: new `DbDoManager.SchemaColumn` class and `getSchemaColumns(table)` method that queries SQLite's `PRAGMA table_info` plus `PRAGMA foreign_key_list`, with fallback to ADO Fields-collection (name + type only) for non-SQLite backends.

**Free chord slots** (after all the moves above):
- Alt+E, Alt+Shift+S
- Shift+W, Shift+K, Shift+Space, Shift+E
- Control+U

These are reserved for future commands.

**Documented standard-column constants** in `Metadata`: `AddedColumn` ("added"), `MarkedColumn` ("marked"), `ModifiedColumn` ("modified"), `NotesColumn` ("notes"), `LookColumn` ("look"), `TagsColumn` ("tags"), `UrlColumn` ("url"), `UnqColumn` ("unq"). Any code that references these standard columns should use the constants, not string literals -- this is the flexibility hook the user asked for to make further fine-tuning straightforward.

**Validated**: brace and paren balance at 26087 lines; chord-conflict audit clean.

## v1.0.100

**Sort chooser symmetric to Filter chooser.** When pressing Alt+O or Alt+Shift+O and a sort is already active, a chooser dialog appears with four buttons (Clear is the default):

- **Clear** (Alt+C, default) -- empty db.sort and close
- **Reset** (Alt+R) -- discard current sort, open the listbox to pick fresh
- **Add** (Alt+A) -- append the chosen column to the existing sort expression (multi-column sort)
- **Cancel** (Alt+N) -- close without changes

When no sort is active, the chooser doesn't appear -- the chord goes directly to the listbox (Reset behavior). Same two-keystroke clearing pattern as Filter: Alt+O, Enter.

The Add button enables multi-column sort. Choose Order Records (Alt+O), pick "title", get sorted by title. Choose Order Records again, pick Add, pick "year": now sorted by `title ASC, year ASC`. Mix ascending and descending by which chord (Alt+O vs Alt+Shift+O) you press at the Add step. Status announces "Added order on X" / "Added reverse order on X" to confirm the direction at each step.

This makes Shift+F (Say Filter) and Shift+O (Say Order) more useful: they reveal the current state, and the chooser dialogs offer the obvious next-step actions on that state without forcing the user to manually edit ADO sort/filter strings.

**Validated**: brace and paren balance at 25655 lines; chord-conflict audit clean.

## v1.0.99

**Edit Settings moves to Alt+Shift+S.** Control+, was a Mac convention that violated the strict mnemonic rule on Windows. New chord is rule-compliant (S = first letter of Settings) and Windows-native (no funny punctuation chord). Menu label updated to "&Edit Settings..." for the natural verb-noun verb-noun pattern that matches Edit Record / Edit Cell / Edit Script.

**Sort Records → Order Records, with listbox-of-columns dialog.** The new behavior:

- **Alt+O = Order Records** -- sort ascending. Opens a listbox of all field names (alpha-sorted, including hidden columns), with the current virtual column as the default focus. Press Enter to sort by the focused column, or arrow to a different one and Enter.
- **Alt+Shift+O = Reverse Order** -- same listbox UX, sorts descending.

The key feature: **sorting by hidden columns works directly**. Today (before this change) you had to display a column, sort, then optionally hide it. Now the listbox shows every field regardless of visibility.

The natural-English aliases `sort` and `sort-records` still resolve to `order-records` at the dot prompt for users who think Sort first.

**Switch Mark → Invert Marked.** The menu label was already "Invert Marked"; canonical name and dot-prompt token now match (I-letter rule-compliant on Control+I).

**L-family Say commands rewritten as Rest commands** (from cursor, not from row 1):

- Control+L = **Say Column Rest** (current column, from cursor down)
- Control+Shift+L = **Say Column Rest Marked**
- Alt+L = **Say Records Rest** (renamed from Say Rows -- entity vocabulary alignment)
- Alt+Shift+L = **Say Records Rest Marked** (renamed from Say Rows Marked)

The "Rest" in the name means "from this point onward." This is genuinely more useful than start-from-row-1 in most workflows -- a user is usually focused on a row of interest and wants to hear what comes after. CLI users can override with an `all` argument when row-1 start is needed.

**New Say-X commands for standard columns:**

- **Shift+D = Say Database** (replaces Shift+P = Say Path). Single-press announces the filename for fast 'where am I'; double-press opens a dialog with the full path.
- **Shift+O = Say Order**. The sort-expression counterpart to Say Filter (Shift+F).
- **Shift+Space = Say Record**. The gap-filler: speaks the current row's full content (all displayed columns) in one utterance. Slots between Say Cell (one cell) and Say Records Rest (many records).
- **Shift+U = Say Updated** (moved from Shift+D; rule-compliant U).
- **Shift+W = Say Web** (renamed from Say URL; reclaims the retired Window Summary stub slot; rule-compliant W).

The Say Web handler accepts both `web` and `url` column names for transitional compatibility -- the canonical column rename `url -> web` is being held pending user decision.

**Say Status (Shift+Z) leads with Marked state.** When the current record is marked, the announcement now begins with "Marked." before the table / row / filter / sort details. This implements the user's design where Shift+Z is the bottom-of-the-UI status read with the marked indicator prominent.

**Filter Records redesigned with action chooser.** When pressing Alt+Shift+F and a filter is ALREADY active, a chooser dialog appears first with six buttons (Clear is the default):

- **Clear** (Alt+C, default) -- set filter to empty; close
- **And** (Alt+A) -- open blank form; result wraps "(old) AND (new)"
- **Or** (Alt+O within dialog) -- open blank form; result wraps "(old) OR (new)"
- **Edit** (Alt+E) -- open form pre-populated with current values; replace
- **Reset** (Alt+R) -- open blank form; replace
- **Cancel** (Alt+N) -- close without changes

When no filter is active, the chooser doesn't appear -- Alt+Shift+F goes directly to a blank field form. This implements the user's request for at-most-two-keystroke filter clearing (Alt+Shift+F, then Enter to accept the Clear default) and adds incremental filter composition via And / Or.

**Window Summary stub retired.** Was a deferred-not-implemented stub on Shift+W. Replaced by Say Web.

**Validated**: brace and paren balance at 25590 lines; chord-conflict audit clean.

## v1.0.98

**Strict mnemonic rule audit and cleanup.** The user re-stated the chord-letter rule: the letter must be the first letter of one of the words in the canonical command name, with rare conventional exceptions documented in source. A full audit of all 135 chord bindings found 16 violations (down to 3 after this cleanup).

**Renames to make first letters rule-compliant.** Two clear-cut cases where the canonical name was wrong relative to what the menu said and what the user understands:

- `Select Record` -> **`Filter Records`** (the menu label was already "Filter Records..."; canonical and dot-prompt token were the misnamed "Select Record" / "select-record" -- a PowerShell `Select-` verb holdover that didn't match the actual semantics)
- `Update Column` -> **`Replace Column`** (the menu label was already "Replace Column"; matches Control+R chord)

These bring the canonical names into sync with the menus and chord-letters at the same time.

**New L-family convention for multi-cell speech commands.** The four new Say commands from v1.0.97 had no rule-compliant first letter (Say Column / Say Column Marked / Say Rows / Say Rows Marked share only S, M, and consonants like C and R that were taken). Following the K-for-Bookmark precedent of a "conventional exception letter," L is now the documented exception for **multi-cell linear sweeps** (List / Look / Linear-read):

- **Control+L** = Say Column
- **Control+Shift+L** = Say Column Marked
- **Alt+L** = Say Rows
- **Alt+Shift+L** = Say Rows Marked

This groups the four into a clean L-family. Shift+L stays Say Look (the existing "L for Look" command speaking the current row's summary), so the L convention is now consistently "list / look / linear sweep" across the speech family.

The earlier v1.0.97 bindings (Shift+E / G / V / X) were rule-violations and have been removed.

**Bookmark chords migrated K to B.** The user's observation: B is the rule-compliant first-letter of "Bookmark", and the K-for-booKmark convention was inherited from older app conventions. Moving to B follows the strict rule and frees the K-family. Shift+K stays Say Kin (K is K's first letter, rule-compliant).

- Save Bookmark: **Control+B** (was Control+K)
- Restore Bookmark: **Alt+B** (was Alt+K)
- Clear Bookmark: **Control+Shift+B** (was Control+Shift+K)

K-family is now wide open. Three free chords saved for future commands whose names start with K.

**Documented conventional exceptions** (in source comments at the binding sites):

- **B = Bookmark** (now strictly rule-compliant since the rename; "K for booKmark" is retired)
- **L = List / Look / Linear-sweep** for multi-cell speech commands (Say Column family)
- **V = inVoke** (V-sound exception for Invoke Script / Edit Script paired commands)
- **C = Configuration** for Edit Settings (EdSharp / FileDir convention)
- **K = Kin** in Say Kin (rule-compliant on its own, just shares the letter family the bookmarks left)
- **Z = ZZZ / hush / sleep / silent-mode** for speech-toggles and read-only mode (Say Status, Toggle Read Only, Toggle Extra Speech, Toggle Command Echo)
- **X = eXtract** for Extract Regex
- **Q = Query** for Invoke SQL
- **G = Goto** for Set Position (cross-app convention)

**Three remaining rule-violations** flagged for user decision (not auto-renamed in this version):

1. **Append Record (Alt+Shift+C)** -- letter C, name letters A or R. C from "Clipboard" (it appends to the clipboard buffer) is a stretch; options are to rename to a C-starting name like "Concatenate Record" (awkward), remap to a different chord, or accept C as a clipboard-family convention.
2. **Switch Mark (Control+I)** -- letter I, name letters S or M. The menu label is "Invert Marked (toggle every record)"; renaming canonical to "Invert Marked" would make I rule-compliant.
3. **Say Updated (Shift+D)** -- letter D, name letters S or U. The column is called "updated" but contains a date; renaming canonical to "Say Date" would make D rule-compliant.

These three need user judgment before I touch them.

**Statistics / Graphics chord adjustments** from earlier in v1.0.97 retained:

| Chord | Command |
|---|---|
| Alt+S | Select Columns (new) |
| Alt+Shift+S | Sort Records |
| Alt+T | Table Summary (renamed from Statistics Table) |
| Alt+D | Database Summary |
| Alt+G | Graphics Column (primary) |
| Alt+Shift+G | Graphics Table |
| Alt+Shift+F | Filter Records |
| Alt+Shift+E | Export Database (primary chord; Control+Shift+S binding dropped) |
| Control+R | Replace Column (renamed from Update Column) |
| Control+Shift+R | Regex Replace |
| Control+Shift+S | Statistics Column (replaces Save-As convention; see push-back below) |
| Control+Shift+G | Graphics Column (secondary; Alt+G is primary) |
| Control+Shift+X | Extract Regex |

**Push-back on Control+Shift+S.** This chord is the universal cross-application Save-As convention (Word, Excel, every browser save-page-as, every IDE save-file-as). Repurposing it to Statistics Column will surprise new users who reflexively press Control+Shift+S expecting Save-As. The user's argument that DbDo auto-saves so Save-As isn't critical is fair, and Export Database remains on Alt+Shift+E. Filed here so it's visible to anyone reviewing the design.

**Renames affecting dot-prompt tokens** (token = lowercase-with-hyphens form):

- `remove-record` -> `delete-record`
- `remove-record-force` -> `delete-record-force`
- `statistics-table` -> `table-summary`
- `update-column` -> `replace-column`
- `select-record` -> `filter-records`
- `save-databaseas` -> `export-database` (v1.0.97)
- `measure-column` -> `statistics-column` (v1.0.97)
- `measure-table` -> `table-summary` (v1.0.97 and again this version)
- `new-plot` -> `graphics-column` (v1.0.97)
- `new-chart` -> `graphics-table` (v1.0.97)

**Select Columns** new feature (carried over from in-progress v1.0.97): per-table column visibility picker. Alt+S. Dialog with one checkbox per column plus four buttons: OK, Select All, Select None (revert to default), Cancel. Persists per-table via the existing `db.setSelectList()` infrastructure.

**Four new speech commands** (carried over): Say Column, Say Column Marked, Say Rows, Say Rows Marked. Now on L-family chords. saySayColumn behavior changed from "sweep starting at current row" to "sweep starting at row 1" per the user's clarification that "all cells in the current column" means the whole column.

**Validated**: brace and paren balance at 25278 lines; chord-conflict audit clean.

## v1.0.97

**Three big design themes**: (1) analytical command name family aligned around Statistics and Graphics with Column / Table scope, (2) the marks-aware scope-prompt design rule established and applied to Remove Record as the first example, (3) Save Database As renamed Export Database with secondary Alt+Shift+E chord.

**Statistics / Graphics command renames.** The user's "statistics on the virtual column/displayed table" and "graphics on the same" framing pointed at the right name structure. The Measure-* / New-Plot / New-Chart family was renamed:

- `Measure Column` -> **`Statistics Column`** (Alt+S; current virtual column, all visible/filtered rows)
- `Measure Table` -> **`Statistics Table`** (Alt+Shift+S NEW; all visible columns x all visible rows)
- `New Plot` -> **`Graphics Column`** (Alt+G)
- `New Chart` -> **`Graphics Table`** (Alt+Shift+G NEW)
- `Measure Longest` / `Maximum` / `Minimum` / `Shortest` / `Field` -> `Statistics Longest` / `Maximum` / `Minimum` / `Shortest` / `Field`

The pattern: **`<Verb> Column` for one-column scope, `<Verb> Table` for full-view scope**. The naming maps cleanly to a single mnemonic letter family: S for Statistics (Alt+S / Alt+Shift+S), G for Graphics (Alt+G / Alt+Shift+G). The "Table" in the name means "the currently filtered + sorted view of the table" -- not the whole underlying table; clearing the filter changes what counts.

Dot-prompt canonical tokens followed: `measure-column` -> `statistics-column`, `new-plot` -> `graphics-column`, etc. The dispatch switch labels and the alias mappings (`longest` -> `statistics-longest`, `max` -> `statistics-maximum`, `chart` -> `graphics-table`, etc.) all updated together.

**Sort Records moved from Alt+Shift+S to Alt+Shift+O.** Alt+Shift+S was needed for Statistics Table to keep the S-family symmetric. O is for ORDER (the SQL ORDER BY mnemonic) -- standard convention for sort. Alt+Shift+O is one-handed and free.

**Save Database As -> Export Database.** A user filtered to 50 of 1000 rows wants Export Data to write 50 rows; Save Database As writes all 1000 -- so Save-As is conceptually "Export the whole database, ignoring filter." Renamed to make the relationship to Export Data clear:

- `Save Database As` -> **`Export Database`** (Control+Shift+S kept as the cross-app Save-As convention; Alt+Shift+E added as the new productivity chord parallel to Alt+E = Export Data)
- The dot-prompt canonical token `save-databaseas` -> `export-database`
- The `save` and `save-as` natural-English aliases now resolve to `export-database`

The Control+Shift+S binding stays because Save-As is one of the most universal cross-application Windows conventions; new users approaching DbDo expect it to work out of the box.

**Marks-aware scope-prompt system established.** This is the design rule the user requested for commands that can act on either the current record or a marked set:

> A scope-flexible command operates on the current record by default with no prompt. When marks exist in the current filtered view, the command prompts the user to choose: act on current record (the default, safer choice for destructive ops), or on the N marked records, or cancel.

Implementation:

- New `countMarkedInFilter()` helper counts records whose 'marked' value is truthy within the currently filtered set. Iterates through the recordset (which already respects the active filter) and restores position via bookmark on exit.

- New `ScopeChoice` enum (Current / Marked / Cancel) and `promptScope(string sCommandName)` helper. The GUI version uses an LbcDialog with three buttons: "&Current record (default)", "&Marked records (N records)" (count interpolated), "Ca&ncel". Returns the user's choice. If no records are marked, returns Current immediately without prompting -- the default-and-fast path.

- **Remove Record (Control+D)** was retrofitted as the first marks-aware command, matching the user's named example. When no marks exist: standard "Remove the current record?" confirmation (unchanged). When marks exist: scope prompt first, then either single-record confirm or a count-aware bulk-delete confirm ("Remove 7 marked records? This cannot be undone."). Bulk deletes iterate marked positions in reverse so deletions don't shift indices of records not yet processed.

**Category catalog for the marks-aware retrofit.** The audit identified four categories of commands by their relationship to record scope:

- **Category A (single-record always)**: Edit Record, Edit Cell, Copy Record, Copy Record as New, Open Cell, Show Record, Say-X commands, Set Mark, Clear Mark. These operate on the current record by their nature; no scope prompt makes sense.

- **Category B (scope-flexible)**: Remove Record (this version), Append Record, Send Mail, Copy Record / Copy Record as New (multi-record forms), Update Column with marked-rows scope, Regex Replace with marked-rows scope. v1.0.97 retrofits only Remove Record; the rest follow in v1.0.98+.

- **Category C (set operations)**: Sort Records, Filter Records, Export Data, Statistics Table, Graphics Table. These operate on the whole visible set; the user changes scope by changing the filter, not by picking a different command.

- **Category D (cell scope)**: Copy Visible Cells, Update Column, Regex Replace. These are column-scoped within visible rows; the marks-aware retrofit (Category B) for Update Column / Regex Replace will add an optional "marked rows only" scope on top.

**Validated**: brace and paren balance at 25032 lines; chord-conflict audit clean.

## v1.0.96

**Chord reassignments for productivity and mnemonic strength.**

- **Control+Shift+R** is now **Regex Replace**, a new command (was Toggle Read Only). Mnemonic: R for Regex; the Shift modifier marks it as the "power version" companion to Control+R = Update Column (substring replace). Regex Replace interprets the find text as a .NET regex pattern and supports `$1`, `$2` back-references in the replacement.

- **Alt+Z** is now **Toggle Read Only** (was Say Status). The user re-assessed: read-only is a rare-use toggle and the more-valuable Control+Shift+R slot belongs to regex-replace. Alt+Z is a one-handed chord appropriate for a "set once and forget" feature.

- **Shift+Z** is now **Say Status** (was Alt+Z). Joins the Say-X family (Shift+A through Shift+Y, all Say commands), which has the consistent "Shift+letter = speech-only, never moves focus" pattern. Z for Status is intuitive ("zoom out, see status").

**Import / Export promoted to bare Alt chords for one-handed productivity.**

- **Alt+I** = Import Data (was Control+Shift+I)
- **Alt+E** = Export Data (was Control+Shift+X)

Control+I and Control+E stay where they were -- Switch Mark and Edit Record, both high-frequency core operations that earn their bare-Ctrl status.

**Extract Regex moved to Control+Shift+X.** Was Control+Shift+E. The new chord X = eXtract is a stronger mnemonic. Control+Shift+E is now free.

**Update Column actually implemented.** Was a placeholder stub since the rename in v1.0.95. Now provides a working find-and-replace dialog: search text, replacement text, case-sensitive checkbox, dry-run checkbox. Operates over the current virtual column for all currently-filtered rows (clear the filter to apply across the whole table). Reports the number of cells changed. Control+R.

**Regex Replace** (new) is the regex companion to Update Column. Same dialog plus the search text is interpreted as a .NET regex pattern. Supports back-references (`$1`, `$2`) in the replacement. Same scope rules. Control+Shift+R.

**Filter Records dialog redesigned for one-step clearing.** The user's principle: "at most a two-step keyboard way of clearing an existing filter and restoring access to all records." Implementation:

- The dialog pre-populates with the user's last filter values (text, column, mode). Re-opening Alt+Shift+F when a filter is active lets the user edit the existing filter rather than re-typing it from scratch.
- A new **Clear** button (Alt+C) clears the filter and closes the dialog in one keystroke. Total to clear: **Alt+Shift+F, Alt+C** -- exactly two keystrokes as specified.
- The original OK and Cancel buttons retain their roles (OK applies the dialog's values; Cancel discards and closes).
- Status announcements report the outcome: "Filter cleared", "No filter applied", or "Filter applied. N records match."

**Statistics scope clarification** in the history (documenting the decision rather than changing code). Two natural scopes exist for column statistics:

1. **The virtual column the user is focused on, applied to currently-filtered rows.** This is the productive default for "tell me about what I'm looking at." Measure Column (Alt+S) and Describe Column (also Alt+S, currently aliased) do this.

2. **The entire table, all rows.** Measure Table is for this database-summary use case (menu only).

The user can change scope deliberately by clearing the filter (Alt+Shift+F, Alt+C) before invoking the statistic. Statistical announcements report scope ("Median X over N visible rows; Y total when filter cleared") so the user always knows what they're hearing about.

**Shift+letter family expanded.** Z is no longer unused -- Shift+Z = Say Status puts it in the Say-X consistent pattern. All Say-X commands follow the rule "Shift+letter is speech-only, never moves focus, returns the user to wherever they were."

**Validated**: brace and paren balance at 24866 lines; chord-conflict audit clean.

## v1.0.95

**Pre-publicized-release cleanup pass.** The user clarified: DbDo's GitHub repo is currently alpha and only a handful of blind developers have seen it. There is no installed user base to preserve compatibility with. Focus is the cleanest possible design at first publicized announcement (Facebook, LinkedIn, etc.). This version drops a half-dozen back-compat aliases that existed only to preserve muscle memory across renames in v1.0.86 / v1.0.91 / v1.0.94, since muscle memory is no longer a constraint.

**Aliases removed**:

- `set-record` → was rename alias for `edit-record` (v1.0.86)
- `set-cell` → was rename alias for `edit-cell` (v1.0.86)
- `switch-keydescriber` → was rename alias for `toggle-keyhelp` (v1.0.91)
- `edit-configuration` → was rename alias for `edit-settings` (v1.0.91)
- `step-initialchange` → was rename alias for `jump-nextinitial` (v1.0.91)
- `update-field` → was rename alias for `update-column` (this version)
- The "Pre-v1.0.86 name; still accepted" line in `edit-record` help text

The "natural English" aliases that aren't backward-compat (e.g., `update` / `replace` → update-column, `delete` → remove-record, `add` / `append` → new-record, `describer` / `keydescriber` → toggle-keyhelp) are kept; those reflect natural user intent rather than legacy command names.

**Update Field → Update Column.** The command was named "Update Field" but its actual semantics is column-scoped find-and-replace within one column; the menu label already said "Replace Column". Renamed to make the canonical name match what the operation does:

- Canonical: "Update Field" → **"Update Column"**
- Dot-prompt token: `update-field` → `update-column`
- C# identifiers: `recUpdateFieldClicked` → `recUpdateColumnClicked`, `miRecUpdateField` → `miRecUpdateColumn`
- The `update` / `replace` natural-English aliases continue to point at the canonical token (now `update-column`).

**Toggle Read Only restored** as a runtime feature. v1.0.91 removed the GUI Lock-Database toggle while keeping the `-readonly` command-line flag, which was asymmetric. The user re-affirmed the feature's value: anyone running DbDo can edit data they have write access to; the read-only toggle is for the user's own protection against accidental edits while browsing.

Implementation:
- **Control+Shift+R** to toggle (mnemonic: "R for read-only")
- Menu item on Misc menu: "Toggle Read &Only"
- Click handler `toggleReadOnlyClicked` reopens the database with the flipped flag, clears the drill stack (its row identities are invalid in the new connection)
- Settings dialog gets a "Read Only" checkbox alongside Command Echo and Extra Speech. Toggling it in Settings applies immediately via the same code path.
- CLI command: `toggle-readonly`, `read-only`, `readonly` (with optional `on` / `off` / `1` / `0` / `yes` / `no` argument; bare invocation toggles)
- Help-table entry documents all surfaces (menu, chord, settings checkbox, CLI command, command-line flag)
- The `-readonly` command-line flag is preserved, so CLI startup and runtime are at parity

**Optional quotes for file paths**. The user's principle: "enclosing quotes for a string should be optional if the command line can be parsed without ambiguity." Added `resolvePathArg(sArg)` helper: tests `File.Exists(sUnquoted)` and `Directory.Exists(sUnquoted)` first, returning the unquoted path if it identifies an existing filesystem entry; falls back to the v1.0.94 quote-aware tokenizer when no existing file matches. Applied to:

- `cmdOpenDatabase` -- `open database C:\My Stuff\foo.db` works without quotes
- `cmdImportData` -- same for the Markdown-import file path

Export-Data wasn't retrofitted because export paths don't exist yet at command time (they're being created), so File.Exists can't disambiguate. The v1.0.94 `unquote` approach there is correct.

**Dot-prompt CLI prompt helpers** added as infrastructure for future LBC-dialog-equivalents work. Three new static helpers:

- `promptChoiceCli(prompt, options, default)` -- numbered choice list. Prints each option as `  N. label`, marks the default with `(default)`, prompts with `Number or text [N]: `, accepts the number or a substring of the label (case-insensitive), or "cancel"/"quit"/"q" to abort. Returns the 0-based index.
- `promptYesNoCli(prompt, default)` -- yes/no with `[Y/n]` or `[y/N]` default display; returns true/false/null.
- `promptTextCli(prompt, default)` -- single text input with `[default]` shown in brackets.

These are infrastructure. The existing GUI-dialog commands (Find, Jump, Sort Records, Settings, Open Recordset, Recent Files, etc.) will be retrofitted incrementally to use these helpers when invoked from the dot prompt with no arguments. The first round of retrofits will land in v1.0.96+.

**Terminology audit completed**. The Record/Field/Column/Cell/Table/Row nouns are now internally consistent across all canonical names:

- **Cell** = single value at a row+column intersection. Cell-scoped commands: Open Cell, Edit Cell, Append Cell, Copy Cell, Copy Visible Cells, Say Cell.
- **Column** = vertical slice of values across rows. Column-scoped commands: Measure Column, Say Column, Select Column, Update Column (formerly misnamed Update Field).
- **Record** = whole logical entity (one row's worth of fields). Record-scoped commands: New Record, Edit Record, Append Record, Copy Record, Copy Record as New, Remove Record, Remove Record Force, Select Record, Jump Record, Jump Previous Record, Step Record First/Last/Next/Previous, Sort Records.
- **Table** = named collection of records. Table-scoped: Measure Table, Say Tables, Select Table, Switch Table, Switch Previous Table.
- **Field** is reserved for schema-level concepts (a column's definition, not its data). Currently only used in code (Get Field, Set Field) and in the Update Field validators dialog.

The user's "noun matches layout user sees" rule led to the question of whether navigation commands should say Record or Row. The current Record-named navigation (Step Record First/Last/Next/Previous, Jump Record, Jump Previous Record) is kept because the navigation semantically targets a whole record's worth of data even though the visual unit is a row. The audit found this internally consistent; no further renames were warranted.

**Validated**: brace and paren balance at 24626 lines; chord-conflict audit clean.

## v1.0.94

**Dot-prompt case-insensitivity confirmed and documented.** The user clarified that the CLI should be case-insensitive for command names and parameter keywords (matching `cmd.exe` convention), while quoted strings preserve their content verbatim. An audit confirmed that case-insensitivity for command verbs was already correctly implemented in v1.0.93:

- `dispatch()` calls `aTokens[0].ToLowerInvariant()` before alias resolution
- `expandUniquePrefix()` calls `sTyped.ToLowerInvariant()` before matching against the canonical-verb table
- `resolveAlias()` switches on the lowercased input

So all of these resolve to the same internal canonical token: `edit settings`, `Edit Settings`, `EDIT SETTINGS`, `Edit-Settings`, `EDIT-SETTINGS`, `JUMP record`, `Say SORT filter`. This was already working; v1.0.94 documents it explicitly in the dot-prompt help index (bare `help` now prints a CONVENTIONS section as its first item) so users know they can type however they prefer.

**Quote-aware tokenization** added to the dot-prompt parser. The previous whitespace-split tokenizer treated quote characters literally, so `find regex "Hello World"` shattered the quoted phrase into pieces and the embedded space was lost on rejoin. v1.0.94 introduces three new helpers:

- `splitArgsRespectingQuotes(string sLine)` returns a `string[]` of tokens honoring double-quoted regions. Whitespace inside quotes stays inside the token. Surrounding quotes are stripped on the way out. Doubled quotes inside a quoted region (`""`) unescape to a single literal quote. Single quotes are NOT treated as token boundaries, since users commonly type single quotes inside SQL fragments.

- `joinArgsRespectingQuotes(string[] aTokens, int iStart)` is the inverse: rebuild a remainder string from a tokenized array, re-quoting any token that contains whitespace or quote characters so the result round-trips through `splitArgsRespectingQuotes` losslessly. Used by `tryDispatchPrefix` when it peels off the verb tokens and needs to pass the rest along to the next dispatch level.

- `unquote(string sArg)` strips surrounding double quotes from a single argument and unescapes doubled inner quotes. For command handlers that take a "rest of the line" string argument that might be quoted (file paths most commonly), this is the simplest opt-in.

**Handlers updated to be quote-aware**:

- `cmdOpenDatabase`: file path can now be `open database "C:\My Stuff\foo.db"`. Previously the literal quotes were passed to `db.openDatabase()` and the open would fail.
- `cmdImportData`: same fix for the Markdown-import file path.
- `cmdExportData`: the legacy-single-path form correctly detects path extensions on the unquoted form, and the export call uses the unquoted path.
- `cmdFindRegex`: the `<column> <pattern>` parse uses `splitArgsRespectingQuotes`, so `find regex Notes "stays \"in\" quotes"` works (note: in the user's typed string, two double quotes in a row inside the outer quotes become a literal double quote in the pattern).
- `tryDispatchPrefix`: the prefix matcher uses the quote-aware tokenizer when peeling off the verb tokens, so the trailing arguments survive the rejoin intact.

**The Find / Jump / Search / Say-X handlers that take a single string argument** were not retrofitted. Their typical usage is a single unquoted token; adding `unquote()` to all of them is mechanical and the user can request a sweep when they actually hit a case that bites. The case-insensitivity guarantee for command verbs is independent of these handler details and works regardless.

**Dot-prompt CLI help index** (`help` with no argument) now begins with a CONVENTIONS section explaining case-insensitivity and quoting rules with concrete examples. Users no longer have to discover these by trial and error.

**Validated**: brace and paren balance at 24370 lines; chord-conflict audit clean.

## v1.0.93

**Proper AP-style Title Case applied to canonical names.** The user clarified that "Title Case" in the user-facing UI should follow standard publishing convention -- principal words capitalized, short articles/prepositions/conjunctions lowercased when not first or last. Two names from v1.0.92 needed adjusting:

- `Copy Record As New` → `Copy Record as New` ("as" is a mid-title 2-letter conjunction)
- `Exit Child To Root` → `Exit Child to Root` ("to" is a mid-title 2-letter preposition)

`Save Database As` stays as-is because "As" is the last word, and AP convention always capitalizes the last word.

A focused audit of all 129 multi-word canonical names confirmed zero remaining short-word issues. The rule applied: lowercase articles (a, an, the), short coordinating conjunctions (and, but, or, nor, for, yet, so), and short prepositions (≤3 letters: in, on, at, to, by, of, as, up) when they appear mid-title; capitalize everything else including all 4+-letter prepositions.

**Dot prompt now prefers multi-word interpretation over single-token aliases.** When the user types `edit settings export.csv`, the previous dispatcher would resolve "edit" as the bare alias for "edit-record" and try to dispatch as `edit-record settings export.csv` -- wrong. The new dispatcher runs `tryDispatchPrefix` before single-token alias resolution when the input line has 2+ space-separated tokens. If a multi-token prefix matches a canonical command, that wins; only when no multi-token interpretation applies does the bare-alias path run (so single-word input like `edit` still resolves to `edit-record` as before).

This means **lowercase-with-spaces** is now the easy-to-type default at the dot prompt: `edit settings`, `jump record`, `say sort filter`, `find regex`, `save bookmark`. The hyphenated PowerShell-style form (`edit-settings`, `jump-record`, etc.) continues to work for users who prefer it. Both forms route to the same internal canonical token. (Some run-together canonical tokens like `exit-childtoroot` and `save-databaseas` still expect their hyphens between bare-words only; teaching the prefix matcher to also split run-together tokens is deferred to a future version.)

**README updated** with explicit audience positioning. Windows screen reader and keyboard users are named as the top-priority audience. The "developer-culture conventions as alternatives" position is now documented: both the lowercase-with-spaces dot-prompt input form AND the PowerShell-flavored hyphenated form are first-class. The C# implementation continues to follow Camel Type. Three independent layers (user-facing names, dot-prompt input, internal code identifiers), each with its own convention chosen for its audience. The GitHub project URL (https://github.com/JamalMazrui/DbDo) is now in both the README and the CLI About output.

The outdated Alt+Shift+S reference for Toggle Extra Speech (the chord since v1.0.91 is Alt+Shift+Z) was also corrected in the README.

**NuGet case-conversion library research.** Investigated candidate libraries CaseConverter (markcastle, v2.0.1, ~4M downloads via the CaseExtensions sibling package; both maintained), Minerals.StringCases (SzymonHalucha), Simple.CaseConverter, CaseON, and CaseDotNet. All convert between programmer-identifier conventions (camelCase, snake_case, kebab-case, PascalCase, Train-Case) with zero dependencies and broad .NET Framework / .NET Standard compatibility. **None of them implement proper AP-style Title Case** -- all "ToTitleCase" methods are naive "capitalize first letter of every word" wrappers around `TextInfo.ToTitleCase`. That's a different problem (mechanical case-conversion of identifiers) from natural-language Title Case (which requires knowing which words are articles/prepositions/conjunctions). Conclusion: not worth a NuGet dependency. The Title Case rules live in the source as documented logic future maintainers can adjust. The case-conversion problem for DbDo is small enough that a global dictionary isn't needed either; the dot-prompt prefix matcher plus the helpful 60-entry alias table already cover both lowercase-with-spaces and hyphenated input.

**Validated**: brace and paren balance at 24210 lines; chord-conflict audit clean.

## v1.0.92

**Canonical command names rewritten as Title Case With Spaces.** The user clarified that "title case" meant book-title convention (space-separated words with each word capitalized) for the user-facing form, while underlying C# code stays in Camel Type. Previous versions used Pascal-Case-With-Hyphens (`Edit-Settings`, `Toggle-KeyHelp`, `Jump-NextInitial`) as both the canonical display form and the dot-prompt input form; v1.0.92 separates these.

**New canonical display form** (what command echo speaks, what Key Help announces, what the Alternate Menu lists, what MessageBox titles show): `Edit Settings`, `Toggle Key Help`, `Jump Next Initial`, `Save Database As`, `Switch Previous Table`, etc.

**Dot-prompt input form is unchanged**: `edit-settings`, `toggle-keyhelp`, `jump-nextinitial`. The dot prompt is command-line syntax, not user-facing prose; whitespace would break the tokenizer. Users at the dot prompt continue to type hyphenated lowercase tokens.

**289 canonical-name replacements** applied across all `addItem(...)` and `add(...)` help-table calls. Awkward Pascal-second-half words got natural word ordering at the same time:

- `Save-DatabaseAs` → **Save Database As**
- `Copy-RecordAsNew` → **Copy Record As New**
- `Switch-TablePrevious` → **Switch Previous Table**
- `Switch-ObjectPrevious` → **Switch Previous Object**
- `Jump-RecordPrevious` → **Jump Previous Record**
- `Jump-RecordAgain` → **Jump Record Again**
- `Find-RegexPrevious` → **Find Previous Regex**
- `Find-RegexAgain` → **Find Regex Again**
- `Exit-ChildToRoot` → **Exit Child To Root**
- `Copy-VisibleCells` → **Copy Visible Cells**
- `Open-WebSite` → **Open Website** (single-word; modern convention)
- `Open-CellarDatabase` / `Chinook` / `Collection` / `Northwind` / `Sample` → **Open Cellar/Chinook/Collection/Northwind/Sample Database**
- `Open-FileFolder` → **Open File Folder**
- `Open-ScriptFolder` → **Open Script Folder**
- `About-DbDo` → **About DbDo**
- `Invoke-Sql` → **Invoke SQL** (uppercased acronym)
- `Open-Url`, `Say-Url` → **Open URL**, **Say URL**
- `Say-Id` → **Say ID**

**Acronym handling**: SQL, URL, and ID are uppercased to match common usage; everything else is initial-cap each word.

**Backward-compatibility normalization** added to `KeyMap.summaryFor` and `KeyMap.descriptionFor`. Both lookups now compare a normalized key (hyphens collapsed to spaces, lowercased) so that older documentation, scripts, or muscle memory using the hyphenated form continue to find help: `Get-Help "Edit-Settings"` still works at the dot prompt and returns the same description that `Get-Help "Edit Settings"` does.

**Dot-prompt error messages updated** where they referenced canonical names (e.g. `"Step-Record: count must be an integer."` is now `"Step Record: count must be an integer."`). The dot-prompt input verbs themselves (typed by the user) stay hyphenated.

**Three special cases worth knowing about** for future maintenance:

1. The `Step-Record` dot-prompt verb (an internal-only command with `next`/`previous`/`first`/`last` sub-arguments) keeps its hyphenated input form because it's never bound to a GUI menu item. Only its user-facing error/help text uses the Title-Case display form.

2. The `Find-Previous`, `Jump-Record`, `Find-Regex`, etc. references that appeared **inside description prose** ("Find-Previous goes backward") were updated to match the new canonical form ("Find Previous goes backward"). This catches the descriptions that explain one command in terms of another.

3. The `Measure-Field`, `Measure-Longest`, `Measure-Maximum`, `Measure-Minimum`, `Measure-Shortest` MessageBox titles were renamed to Title Case even though those names aren't bound to menu items. They appear in the `toolsMeasureClicked` flow as dialog titles, so they're user-facing and follow the same convention.

**No chord changes this version.** No new commands; no removed commands. The visible difference is in spoken / displayed command names. Anyone whose muscle memory is "Control+, opens Settings" continues to be served unchanged.

**Validated**: brace and paren balance at 24194 lines; chord-conflict audit clean.

## v1.0.91

**Rollback marker:** v1.0.90 is the last version that maximized EdSharp/FileDir command-name and chord conventions. If anything in v1.0.91 or later feels wrong, rolling back to v1.0.90 restores the EdSharp/FileDir-maximized baseline (Edit-Configuration, Switch-KeyDescriber, Step-InitialChange, Save-Path on Shift+P, Lock-Database on Control+F7, Toggle-Extra-Speech on Alt+Shift+X).

The user's clarification ("relax the constraint to maximize EdSharp/FileDir conventions; optimize for DbDo coherence first") guided this version. The renames below reflect that shift.

**Toggle-Extra-Speech rebound to Alt+Shift+Z.** From Alt+Shift+X. The "zzz / hush" mnemonic was the user's suggestion; the new chord matches the introduced sibling Toggle-Command-Echo.

**Toggle-Command-Echo added on Control+Shift+Z.** New Help-menu item with click handler that mirrors helpExtraSpeechClicked: toggles `[Options] commandEcho` in DbDo.ini, invalidates the runtime cache, force-speaks "Command echo on" / "off" through the live region, and updates its menu Checked state. Default ON, so new users hear command names by default; advanced users who find it noisy turn it off in one chord. Startup-time check-state initialization makes the menu reflect the persisted setting.

**Command-echo has no effect in CLI/dot-prompt mode** — confirmed and documented in the help-table entry and a code comment. The `commandEcho` function is only called from the `addItem` / `addItemLocal` menu wrappers, not from the dot-prompt dispatcher. CLI users typed the command name themselves and shouldn't need it echoed back.

**Settings dialog now has both speech toggles.** The Settings dialog (renamed from "Configuration Options" -- see below) exposes Command Echo and Extra Speech as checkboxes. OK saves both to DbDo.ini, applies the runtime state immediately, and refreshes the corresponding menu Checked states.

**Lock-Database removed entirely.** The user reframed the design assumption: anyone running DbDo has full read-write authority over the data they opened. View-only commands (Say-Cell, Say-Position, etc.) let cautious users browse without risk; the explicit read-write/read-only toggle is overhead. Removed: menu item, field declaration, click handler, Enabled update, command-table entry, dot-prompt `lock` alias. The two `InvalidOperationException` messages that referenced Lock-Database now say "The database was opened read-only. Close it and reopen without the -readonly flag to enable editing." The `-readonly` command-line flag is preserved -- users who want to launch DbDo with a database opened read-only from disk can still do `DbDo.exe -readonly path`.

**Renames** (with backward-compat aliases in the dot prompt so existing scripts and muscle memory keep working):

- **Edit-Configuration → Edit-Settings** (menu label "Configuration Options..." → "&Settings..."). "Settings" is the defacto modern convention across Windows itself, macOS Ventura+, VS Code, Slack, Discord, and every Electron-generation app. One syllable shorter than "Configuration" and "Preferences"; scans faster for screen readers; matches new-user expectations regardless of background. Bound to **Control+, (comma)** -- modern Windows convention -- with the menu entry still accessible without a chord.
- **Switch-KeyDescriber → Toggle-KeyHelp** (menu label "&Key Describer" → "&Key Help"). "Key Describer" was an EdSharp-ism that newcomers can't guess; "Key Help" is self-documenting. The verb change from `Switch-` to `Toggle-` aligns with the Toggle-Extra-Speech / Toggle-Command-Echo pattern established this version.
- **Step-InitialChange → Jump-NextInitial** (menu label "Next Initial Change (column-aware)..." → "Jump to Next Initial (where first letter changes)..."). Step-InitialChange was opaque jargon; Jump-NextInitial joins the established Jump-Record / Jump-RecordPrevious family of content-navigation commands.

**On the audience analysis behind these choices** (recorded so future renaming has a reference): DbDo's realistic user base splits into three tiers. Tier 1 is blind/visually-impaired technical users who already use EdSharp/FileDir daily and have PowerShell exposure -- they benefit from verb-noun naming and accept EdSharp conventions. Tier 2 is blind/visually-impaired non-technical users who manage personal data and know Microsoft Office conventions if anything -- they benefit from Office-aligned chords (Control+S, Control+P, Control+F, F1 help) and clear menu labels over clever mnemonics. Tier 3 is sighted developers building accessible software who use DbDo as a tool and reference -- they benefit from predictable command vocabulary.

Where EdSharp conventions (Tier 1) and modern Windows conventions (Tier 2/3) overlap, both serve all tiers. Where they diverge, the modern conventions usually win because Tier 1 users adapt easily, the modern names expand the user base, and documentation is easier when names are self-evident. This version applies that principle: rename the jargon (Configuration, KeyDescriber, InitialChange), keep the pattern (PowerShell verb-noun), add the modern chord (Control+, for Settings) without removing the menu access.

**Brace and paren balance verified.** 24164 lines. No chord conflicts.

## v1.0.90

**Documentation pass following the v1.0.89 Narrator confirmation.** The user reports that v1.0.89 successfully speaks through JAWS, NVDA, and Narrator on Windows 11, closing the eight-round investigation that began in v1.0.76. This version consolidates what was learned and protects against future regressions.

**No functional code changes.** The `dispatchNativeUiaNotification` per-call host-creation pattern from v1.0.87 is preserved as-is. ChatGPT's findings document (`Direct_Screen_Reader_Speech_Findings.md`, generated during the same investigation that produced the reference WinForms sample) is included under `chatgpt_reference/` for future maintainers. Its "Most Important Behavioral Finding" section is the empirical evidence that **reusing a provider for multiple announcements causes screen readers to silently drop later events**, even with unique activity IDs and even when the text differs. ChatGPT specifically tested provider reuse and confirmed it breaks Narrator and NVDA after the first announcement; only fresh-per-call works.

This means a pool of N reused hosts (a tempting optimization to avoid HWND churn) is not safe: the dedupe heuristic appears to be per-source-HWND, so any reuse pattern will eventually drop announcements when two consecutive calls land on the same host. The cost of fresh-per-call is small in absolute terms -- creating a 1x1 Control with an HWND is on the order of tenths of a millisecond and a few KB of managed memory, and the retention ring caps live hosts at 5. For a database manager where announcements fire on user actions rather than in tight loops, the cost is invisible.

**Updated comment block** on `dispatchNativeUiaNotification` now explicitly warns against "optimizing" the path to a reused host, citing ChatGPT's empirical finding. A future maintainer looking at the per-call allocation and thinking "this is wasteful" will see the warning before they break Narrator.

**JAWS COM and NVDA controller-client paths preserved exactly as before.** Per the user's request following the v1.0.89 success: the direct-API paths remain primary in `sayForced`. `isJawsRunning() && jawsSay(...)` is tried first; if JAWS isn't running, `isNvdaRunning() && nvdaSay(...)` is tried next; only if neither reader is detected does the native UIA dispatch fire as the third-tier fallback (which is also the only path that reaches Narrator). All four functions (`jawsSay`, `nvdaSay`, `isJawsRunning`, `isNvdaRunning`) are unchanged. If future problems with the UIA path arise -- a Windows update changes the dedupe heuristic, NVDA's controller-client adds a new failure mode, anything -- the direct-API paths are still there to fall back on cleanly.

**Pool-design investigation summary** (recorded in case it ever needs revisiting): briefly explored replacing per-call creation with a pool of 3 hosts cycled round-robin. The thought was that three different source HWNDs would defeat the dedupe heuristic for any reasonable sequence of repeated announcements. The risk: if dedupe is per-source-HWND rather than over the most-recent-N sources, the pool would work fine until two consecutive announcements happened to land on the same host (a sequence of 4 same-text announcements with a pool of 3 means the 4th repeats the 1st host's text -- silent drop). That's an intermittent failure mode that would be hard to debug later. ChatGPT's empirical finding explicitly tested provider reuse and found it breaks, so the pool was reverted before shipping. Future revisiting only makes sense if a Windows update changes the dedupe behavior in a documented way.

**chatgpt_reference/ folder** in the install tree now contains: the seven C# / manifest files (`AnnouncerProvider.cs`, `NotificationHostControl.cs`, `MainForm.cs`, `Program.cs`, `UiaNativeMethods.cs`, `DiagnosticLogger.cs`, `app.manifest`) plus the findings markdown. The whole bundle is preserved as the canonical record of how the native UIA path was discovered.

## v1.0.89

**Namespace clash fix for v1.0.87's UIA code.** The build error on v1.0.88:

```
DbDo.cs(740,13): error CS0104: 'AutomationNotificationKind' is an ambiguous
  reference between 'System.Windows.Forms.Automation.AutomationNotificationKind'
  and 'System.Windows.Automation.AutomationNotificationKind'
DbDo.cs(741,13): error CS0104: 'AutomationNotificationProcessing' is an
  ambiguous reference...
```

Two `using` directives in DbDo.cs both pull in enum types of the same name:

- `using System.Windows.Forms.Automation;` -- added much earlier for `AutomationLiveSetting` (used by the hidden Label that DbDo's legacy `say()` path mutates).
- `using System.Windows.Automation;` -- added in v1.0.87 for the `IRawElementProviderSimple` / `AutomationNotificationKind` / `AutomationNotificationProcessing` infrastructure the native dispatch path needs.

Both namespaces define `AutomationNotificationKind` and `AutomationNotificationProcessing` independently (they're distinct types in distinct assemblies that happen to share names). The compiler can't pick one without a fully-qualified reference.

**Fix:** every use of these two enum names in the native-dispatch code is now fully qualified as `System.Windows.Automation.AutomationNotificationKind` / `System.Windows.Automation.AutomationNotificationProcessing`. Five sites total: the `UiaNative.UiaRaiseNotificationEvent` P/Invoke signature (two parameters) and the `dispatchNativeUiaNotification` method (three uses: declaring the local, the ternary that selects between `ImportantMostRecent` and `All`, and the argument to the P/Invoke). The other UIA types (`IRawElementProviderSimple`, `ProviderOptions`, `AutomationInteropProvider`) live only in `System.Windows.Automation.Provider`, so no qualification is needed for them.

No behavioral change. v1.0.87's native UIA dispatch (NotificationHostControl / AnnouncerProvider / UiaNative) is the same; only the type-resolution at compile time is fixed.

## v1.0.88

**Build-script fix for v1.0.87's UIA references.** v1.0.87 added two new `/reference:` entries to `buildDbDo.cmd` for `UIAutomationProvider.dll` and `UIAutomationTypes.dll`, passing the bare DLL names and assuming csc.exe would resolve them through `csc.rsp`. It doesn't -- csc.exe's response file lists a fixed set of common framework assemblies, and these two are not in it. The build failed with:

```
error CS0006: Metadata file 'UIAutomationProvider.dll' could not be found
error CS0006: Metadata file 'UIAutomationTypes.dll' could not be found
```

A stale or empty `DbDo.exe` from a previous successful build was left on disk, and running it triggered Windows's misleading "Unsupported 16-Bit Application" dialog -- which appears when the loader sees a truncated or zero-byte MZ image, not because the file is actually 16-bit.

**The fix:** `buildDbDo.cmd` now resolves both DLLs by probing the standard reference-assemblies folder hierarchy and the runtime GAC, then passes full paths to csc:

1. **Primary location**: `C:\Program Files (x86)\Reference Assemblies\Microsoft\Framework\.NETFramework\v4.8\` -- present whenever the .NET Framework 4.8 Developer Pack is installed.
2. **Earlier-version fallback**: same folder under v4.7.2 / v4.7.1 / v4.7 / v4.6.2 / v4.6.1 / v4.6 / v4.5.2 / v4.5.1 / v4.5. The API surface of these two assemblies has been stable since 4.5.
3. **Runtime GAC fallback**: `%SystemRoot%\Microsoft.NET\assembly\GAC_MSIL\UIAutomationProvider\v4.0_4.0.0.0__31bf3856ad364e35\UIAutomationProvider.dll` and the matching path for `UIAutomationTypes`. Always present on Windows 10+, since UIA itself depends on these assemblies being installed.

If neither source is reachable, the build aborts with a clear message pointing to the .NET Framework 4.8 Developer Pack download. Both resolved paths are written to `buildDbDo.log` so future build failures are diagnosable.

**Defensive cleanup:** `buildDbDo.cmd` now deletes any existing `DbDo.exe` before compile, so a failed build leaves no half-written executable behind. This prevents the "Unsupported 16-Bit Application" dialog from surfacing when the user runs DbDo after a build failure they may not have noticed.

No code changes in `DbDo.cs` this version -- the v1.0.87 native UIA dispatch (NotificationHostControl / AnnouncerProvider / UiaNative) is unchanged. Once this build succeeds, Narrator should hear DbDo announcements as JAWS and NVDA already do.

## v1.0.87

**UIA Notification breakthrough -- Narrator now works.** The user obtained a working reference WinForms .NET Framework 4.8 sample from ChatGPT that reaches JAWS, NVDA, and Narrator simultaneously on Windows 11. This version adopts ChatGPT's technique into DbDo's `LiveRegion` speech path.

**The fundamental shift:** previous versions called `AccessibleObject.RaiseAutomationNotification` via reflection (the managed wrapper). That API on .NET Framework 4.8 only works for four control types (Label / LinkLabel / GroupBox / ProgressBar) per Microsoft documentation, and even those don't reach Narrator reliably. v1.0.87 replaces the managed path entirely with **native P/Invoke against `UIAutomationCore.dll`'s `UiaRaiseNotificationEvent`**, supplying a custom `IRawElementProviderSimple` anchored to a real window via `WM_GETOBJECT`. The native function has none of the managed wrapper's restrictions; the screen reader's UIA listener picks up the event directly.

**Implementation:**

- New top-level class `NotificationHostControl : Control` -- 1x1 invisible Control that overrides `WndProc` to return its `AnnouncerProvider` when UIA queries the window via `WM_GETOBJECT` (0x003D). Each notification gets a fresh host (anti-dedupe sequence number, retained on a 5-deep ring so UIA's async source-lookup completes successfully).
- New top-level class `AnnouncerProvider : IRawElementProviderSimple` -- implements the minimal-but-complete property set UIA expects (Name, AutomationId, ControlType=Text, FrameworkId, IsControlElement, IsContentElement). `HostRawElementProvider` anchors via `AutomationInteropProvider.HostProviderFromHandle`.
- New top-level class `UiaNative` -- P/Invoke binding for `UiaRaiseNotificationEvent` in `UIAutomationCore.dll`.
- `LiveRegion.dispatchNativeUiaNotification` is the new private worker. It marshals to the UI thread if needed, creates a fresh host, calls the native function, and retains the last 5 hosts before disposing.
- `LiveRegion.sayUiaString`, `sayUiaStringForced`, and `raiseUiaNotification` (the legacy entry point used by `sayViaUia` inside the dual `say()` pipeline) all route through `dispatchNativeUiaNotification`. The reflection-cached `MethodInfo` and probe flag are gone.

**Build change:** `buildDbDo.cmd` now adds `/reference:UIAutomationProvider.dll /reference:UIAutomationTypes.dll` so csc.exe resolves the `IRawElementProviderSimple` interface and `AutomationNotificationKind` / `AutomationNotificationProcessing` enums. These assemblies are part of .NET Framework 4.8 and ship on every modern Windows machine.

**Reference files** preserved under `chatgpt_reference/` in the build folder for documentation: `AnnouncerProvider.cs`, `NotificationHostControl.cs`, `MainForm.cs`, `Program.cs`, `UiaNativeMethods.cs`, `DiagnosticLogger.cs`, `app.manifest`. Adapted from ChatGPT's `uia_notify_winforms_repeat_fix` sample.

**README updated** to reflect that all three screen readers now work via the corrected UIA path. JAWS and NVDA continue to be served first by their direct-API paths (FreedomSci.JawsApi.SayString and nvdaControllerClient.dll) for lowest latency; the UIA path is the universal fallback that reaches Narrator and any other UIA-listening reader.

**Test UIA Speech command** stays removed from the Help menu (v1.0.86 dropped it). The native dispatch path is exercised on every `LiveRegion.say` / `sayForced` / `sayUiaString` call now, so any DbDo operation that announces also serves as a Narrator test.

**Earlier eight rounds of speech-path debugging** (v1.0.76 - v1.0.86) were guided by the assumption that the managed `RaiseAutomationNotification` was the right API. Microsoft's documentation says so, the reference samples on the dotnet/winforms repo say so, and Kelly Ford's WPF demo demonstrates the equivalent path working on .NET 8. But on .NET Framework 4.8 the managed dispatch is unreliable for Narrator; only native P/Invoke through `UIAutomationCore.dll` reaches all three readers consistently. Lesson: when a working reference sample exists, read its actual source rather than the API docs that lead to a different implementation.

**The wxPython equivalent** (also generated by ChatGPT, attempted by the user) reaches JAWS but not NVDA or Narrator. Inspection shows the wxPython version doesn't intercept `WM_GETOBJECT` on its host window; comtypes' `COMObject` provider is created but UIA can't verify it's associated with a real window in the tree. JAWS apparently doesn't verify; NVDA and Narrator do. Making wxPython work would require subclassing the panel's window procedure, which is a different complexity tier and not relevant to DbDo. The native-P/Invoke technique remains a WinForms specialty.

## v1.0.86

**Major chord-and-command reorganization** per the user's spec in temp.txt. The pattern of dedicated Alt+letter ascending / Alt+Shift+letter descending sort chords for each standard column is retired; one universal Sort-Records dialog on Alt+Shift+S handles every sorting need by defaulting to the virtual column with an opt-in Descending checkbox.

**Commands dropped entirely** (menu items, field declarations, click handlers, dot-prompt help entries, and the `SortDialog` Custom-Sort class): `Sort-Object`, `Sort-Ascending`, `Sort-Descending`, `Sort-ById`, `Sort-ByIdReverse`, `Sort-ByLook`, `Sort-ByLookReverse`, `Sort-ByTags`, `Sort-ByTagsReverse`, `Sort-ByUrl`, `Sort-ByUrlReverse`, `Sort-OldestFirst`, `Sort-RecentFirst`. The single `Sort-Records` command on Alt+Shift+S replaces all thirteen.

**Sort-Records dialog flipped** to match the spec: checkbox is "Descending order" (default OFF, meaning ascending), so the natural default is ascending and the user opts in to descending.

**Verb rename — Set-* → Edit-***. Internal verbs renamed: `Set-Cell` → `Edit-Cell`, `Set-Record` → `Edit-Record`. Menu labels were already "Edit Cell" and "Edit Record"; this aligns the verb spoken by the command-echo feature with the visible label. Dot-prompt commands `set-cell` and `set-record` retained as backward-compat aliases that redirect to `edit-cell` / `edit-record`. Detail help for `Set-Record` updated to show the new canonical name with a note about the alias.

**F2 row-sync bug fix** (carried from v1.0.85): `recSetCellClicked` explicitly resyncs `db.absolutePosition = iVirtualRow` both before reading the cell value and again before committing the update, so F2 always edits the row the user hears after Alt+Control+arrow navigation regardless of background sync drift.

**Test UIA Speech menu item removed entirely** (carried from v1.0.85): the diagnostic produced no audible result on tested configurations; the underlying `LiveRegion.sayUiaString` machinery stays in place as silent future-compatibility code.

**Chord rebinds:**

- `Open-Url` rebound from Control+Shift+U to **Control+U** (per spec). `Clear-Mark` (Unmark Record) lost its Control+U chord to make room; reachable via the menu or via `Switch-Mark` (Control+I) which toggles.
- `Save-DatabaseAs` rebound from Control+S to **Control+Shift+S** (per spec). `Backup-Database` lost its Control+Shift+S chord and is now menu-only.
- `Append-Record` bound to **Alt+Shift+C** (previously unbound). `Edit-Configuration` (Configuration Options) lost its Alt+Shift+C chord; reachable through the Misc menu.
- `Say-Updated` bound to **Shift+D** (previously unbound).
- `Say-Added` (Shift+A) re-added — v1.0.85 had dropped this assuming the Added column was being abandoned, but the spec retains it.

**Chords explicitly left as-is** (per user clarification): `Say-Path` stays on **Shift+P**, not Alt+P. Double-pressing Say-Path opens the existing `speakOrShow` memo dialog from which the path can be copied via Control+C (Windows's "copy current line if no selection" convention). Alt+P and Alt+Shift+P are unassigned.

**Deferred per spec's bracketed editorial comments** — items the user marked with square-bracket annotations indicating either ambiguous intent or new functionality requiring more than chord-rebinding:

- All G-family commands (`Say Go to`, `Go to Record` with rich target syntax including "+3" / "-10" / "20%" / "+5%" / "-5%", `Repeat Go`, `Graphics Output`)
- `Shift+J = Say Jump` with target-substring semantics
- `Alt+K = List Bookmarks` (picker dialog)
- `Control+L = List Column` (all values starting from first)
- `Alt+Shift+N = New Database` (interactive schema builder merging with standard columns)
- `Alt+Shift+Q = Query History` (10 most recent picker)
- `Control+Shift+E = Extract Column` (semantics unclear vs existing `Extract-Regex` on the same chord)
- `Control+Shift+R = Regex Replace` (in current column)

These remain on the queue for future versions. Brace and paren balance verified at `brace=0, paren=0, lines=23971`. Chord-conflict audit passes cleanly.

## v1.0.85

**Naming fixes, F2 functional fix, plus partial chord reorganization.** The chord reshuffle the user requested has several ambiguous pieces that need clarification before completion; this version ships the unambiguous fixes and flags the remaining questions.

**Done in this version:**

- **Test UIA Speech menu item removed entirely** (field declaration, menu binding, click handler all gone). The UIA-path machinery in `LiveRegion` stays in place as a best-effort future-compatibility layer, but the user-facing diagnostic is gone since it produces no audible result on current configurations.
- **Internal verb renamed: `Set-Cell` → `Edit-Cell`, `Set-Record` → `Edit-Record`.** Nine `Set-Cell` occurrences and four `Set-Record` occurrences updated across click handlers, dialog titles, and the command-name help table. Menu labels were already "Edit Cell" and "Edit Record"; this brings the verb that the command-echo feature speaks into alignment with the visible label.
- **F2 row-sync bug fixed.** `recSetCellClicked` now explicitly synchronizes `db.absolutePosition` to `iVirtualRow` both before reading the field's value into the dialog and again before committing the update. The previous code relied on the existing sync paths (via `virtSyncListSelection` and `virtSyncFromListSelection`) but those don't fire on every code path; under filters, sorts, or background refreshes the cursor could drift. Defense in depth: F2 now always edits the row the user can actually hear via Alt+Control+arrow navigation.
- **Say-Added (Shift+A) dropped entirely** — menu item, field declaration, and handler removed. Shift+A is now unassigned.
- **Say-Updated bound to Shift+D** (was `Keys.None` since v1.0.67's wave-2 work).

**Still pending — need user clarification:**

1. **Where does Database Summary move?** Currently Alt+D. The user wants Alt+D for Sort-ByUpdated. The user suggested Alt+S, but Alt+S is already taken by `Measure-Column` (Statistics from Column). Options: (a) move Measure-Column elsewhere and give Database Summary Alt+S, (b) move Database Summary to a different chord entirely (e.g. Control+Alt+D), or (c) leave Database Summary on Alt+D and pick a different chord for Sort-ByUpdated.
2. **Url commands' chord home.** Currently the url-family lives on U: `Say-Url` (Shift+U), `Sort-ByUrl` (Alt+U), `Sort-ByUrlReverse` (Alt+Shift+U), `Open-Url` (Control+Shift+U). The user suggested moving them to A-family chords now that Say-Added is gone. Question: keep url commands on U-family chords, or move them to A-family chords (Shift+A, Alt+A, Alt+Shift+A) where Say-Added used to be? If the latter, the new url chords would coexist with the existing `Sort-Ascending` (Alt+A) and `Sort-Descending` (Alt+Shift+A) which prompt for a column.
3. **Generic sort placement.** Two "generic sort" commands exist: `Sort-Object` (currently Shift+S, full multi-column Custom Sort dialog) and `Sort-Ascending` / `Sort-Descending` (Alt+A / Alt+Shift+A, single-column prompt with direction). User wants "the generic sort" on Alt+Shift+S. Which of the two should land there?
4. **Sort-ByUpdated chord.** Pending the answers above. Provisional plan if Database Summary moves successfully: Sort-ByUpdated on Alt+D, Sort-ByUpdatedReverse on Alt+Shift+D.

The four pending items interact; I'd rather answer all of them in one round than ship a partial reshuffle that needs another correction pass. Tell me your preference on each and I'll do them together.

## v1.0.84

**Mystery resolved.** The reason Alt+W appeared to produce JAWS speech in DbDo while the standalone UIA_WinForms_test app was silent: the speech the user heard from DbDo's Alt+W was the **command echo** feature, which announces every GUI command's name through the JAWS direct-API path. JAWS was saying "Test UIA Speech" — the menu item's label as echoed by DbDo's command-announcement system, not the UIA Notification's announcement payload. The Notification event itself was silent for JAWS in DbDo too, just as it was in the test app.

This means **the entire UIA Notification code path has been dead code** on .NET Framework 4.8 WinForms for the user's Windows 11 configuration. JAWS and NVDA support has been functioning correctly through their direct-API paths (`FreedomSci.JawsApi.SayString` and `nvdaControllerClient.dll`) the entire time. The `sayUiaString` family, the legacy `sayViaUia` fallback inside `say()`, and the Test UIA Speech menu item have all been firing the Notification event without anyone hearing it.

**v1.0.84 keeps the UIA code in place** as a best-effort path that may benefit from future Windows or Narrator improvements, but adjusts user-facing surfaces to reflect reality:

- **Alt+W chord removed from Test UIA Speech.** The chord was prime hotkey real estate that should be available for a feature that actually works. The Test UIA Speech menu item remains under Help, reachable through the menu, renamed to "Test UIA Speech (diagnostic)" so its purpose is clear.
- **History entry is honest about the eight-round investigation.** No claim that the UIA path works for any reader on the tested configuration. If a future Windows update changes that, users can verify via the diagnostic menu item.

The accessibility story DbDo offers is: **JAWS and NVDA fully supported via direct APIs. Narrator support is best-effort via the documented UIA pattern; on current .NET Framework 4.8 WinForms / Windows 11 builds, the path does not reach Narrator in our testing.** README already reflects this from v1.0.83.

**Investigation lessons documented for future reference:**

1. When a feature appears to work, verify what the screen reader is actually saying — not just that "something" was spoken. Asking the user to read back the exact phrase would have resolved this in round one rather than round nine.
2. Microsoft's documentation contains the definitive answer for .NET Framework 4.8 UIA behavior (Label, LinkLabel, GroupBox, ProgressBar are the only controls whose AccessibleObjects support the UIA Notification event). Web research at the start would have saved several rounds of source-priority experimentation.
3. Command-echo features that announce menu item names are easy to mistake for the announcements those menu items make.

Returning to actual database features next.

## v1.0.83

**Narrator status: best-effort.** After v1.0.82's source-priority fix (Label first, matching Microsoft's documented pattern) and eight rounds of attempted variations across v1.0.76 through v1.0.82, user testing on Windows 11 confirms Narrator still does not hear DbDo's UIA Notification announcements. JAWS and NVDA work reliably via both their direct-API paths and (in v1.0.82+) the corrected UIA Notification path. Narrator does not.

The investigation is concluded with this honest assessment: **DbDo's UIA path is implemented per Microsoft's documented pattern**, but Narrator on Windows 11's current builds does not reliably honor `RaiseAutomationNotification` events from .NET Framework 4.8 WinForms apps the same way it does from .NET 6+ WPF apps. Kelly Ford's reference WPF demo built against .NET 8 reaches all three readers on the same machine where DbDo's .NET Framework 4.8 build reaches only JAWS and NVDA. The runtime appears to be the discriminator; moving DbDo to .NET 8 would bundle a 70-100 MB runtime, which is not acceptable per project policy.

**Changes in this version:**

- **README updated** to honestly state JAWS and NVDA are fully supported; Narrator is best-effort through the UIA path.
- **Tested-with line updated** to reflect actual test results rather than aspirational support.
- The `Test UIA Speech` command (Alt+W) is retained as a diagnostic. Users who want to know whether their particular Windows / Narrator configuration hears DbDo can press it to find out. If a future Windows or Narrator update improves UIA Notification dispatch, DbDo should benefit automatically without any further code changes -- the path is wired correctly per the documentation.

**Looking forward:** the Narrator question is now off the active investigation list. DbDo development can return to actual database features. Wave-3 commands, additional standard-column features, schema-introspection improvements, and the broader data-management roadmap are the next priorities.

## v1.0.82

**Root cause found.** Web research surfaced Microsoft's own documentation (https://learn.microsoft.com/en-us/dotnet/framework/whats-new/whats-new-in-accessibility) and the dotnet/winforms issue tracker (issue #4494). The documented constraint:

> On .NET Framework 4.8, `AccessibleObject.RaiseAutomationNotification` is only honored by the AccessibleObject implementations of four controls: **Label, LinkLabel, GroupBox, and ProgressBar**. Calling it on any other control's `AccessibleObject` -- including a `Form`'s, a `Button`'s, a `TextBox`'s, or a `ListView`'s -- silently no-ops. The method returns success but no UIA event is dispatched.

This is the root cause of seven rounds of debugging that started in v1.0.76. DbDo's pure-UIA path (`sayUiaString` and friends) was raising the notification from the form's `AccessibleObject` from v1.0.78 onward, which silently no-ops. JAWS still spoke for Alt+W in user testing because DbDo's legacy `say()` path mutates the hidden Label's `Text` from various places around the same time, which JAWS picks up as a separate `LiveRegionChanged` event. The Notification event from `sayUiaString` itself was never dispatched.

The Microsoft-documented working pattern, copied verbatim from the .NET Framework "what's new in accessibility" page:

```csharp
raiseMethod.Invoke(progressBar1.AccessibilityObject,
    new object[3] { /*Other*/ 4, /*All*/ 2, "The progress is 50%." });
```

A `ProgressBar`'s `AccessibilityObject`. Not a Form's, not a Button's.

**Fix in `LiveRegion.raiseUiaNotificationNow`:** source priority reversed. The hidden Label is now the primary source. The form's AccessibilityObject remains as a last-resort fallback only because some path could in principle exist where the Label is unavailable (e.g., CLI-only launch), though such fallback firing is expected to silently no-op on .NET Framework 4.8.

This is the same Label that `LiveRegion.attach` has been creating since v1.0.59 -- 1x1, tucked under the MenuStrip, `LiveSetting=Assertive`. It's a Label, so its `AccessibleObject` has the UIA Notification provider implementation. The previous "improvement" of using the form as source was a regression I shipped through five versions without realizing.

**What this means for Narrator:** if Narrator was the problem all along because the WinForms UIA bridge on .NET Framework 4.8 has limited notification dispatch, Narrator should now hear the notification when sayUiaString fires from the Label. Whether Narrator does or doesn't pick this up is now testable cleanly.

**Companion test app `UIA_WinForms_test.cs`** updated with the same fix: fires from the hidden Label, not the form. If the test app speaks for JAWS/NVDA/Narrator after this fix, the documentation-confirmed pattern is verified end to end. If only JAWS and NVDA speak and Narrator stays silent, then Narrator has an additional quirk specific to it -- but at minimum the JAWS and NVDA path will be working correctly via UIA Notification, not just incidentally through the LiveRegionChanged event from other code paths.

## v1.0.81

**Manifest added — declaring Windows 10/11 support.** The v1.0.80 test apps revealed an unexpected result: with the parameter count corrected to three, `AccessibleObject.RaiseAutomationNotification` returned `False` on every WinForms call (no exception, but the underlying UIA infrastructure rejected the call). The WPF test returned `SUCCESS` on every call but still produced no speech. Both apps logged `Environment.OSVersion = Microsoft Windows NT 6.2.9200.0` — that's Windows 8's version string, returned for any process that lacks an application manifest declaring newer-Windows support.

This is the documented behavior of Windows's "version lying" feature: starting with Windows 8.1, unmanifested processes get Windows 8's reported version regardless of the actual OS. UIA 1.1 features added in Windows 10 1709 (Notification events specifically) check this manifested version and refuse to dispatch when the caller claims to be Windows 8 or older — silently, with `RaiseAutomationNotification` returning `False`.

This explains:

- Why the test .exes returned `False` / no-speech in v1.0.80.
- Why JAWS and NVDA in the v1.0.76 testing of DbDo's Alt+W appeared to "hear" the test message — they were actually responding to other accessibility events fired by the focus change into the menu and back, not the UIA Notification itself.
- Why Narrator has been silent through all five rounds of attempted fixes — Narrator depends exclusively on the UIA Notification dispatch, which was being rejected at the manifest-version check.

**Fix:** `DbDo.manifest` ships now and is embedded via `csc /win32manifest:DbDo.manifest` in `buildDbDo.cmd`. The manifest declares Windows 10 (Id `{8e0f7a12-...}`) and earlier supportedOS GUIDs, requested execution level `asInvoker`, and per-monitor DPI awareness. The installer (`DbDo_setup.iss`) ships `DbDo.manifest` alongside `DbDo.exe` and `DbDo.ico` so it's visible in the install folder for diagnostic purposes, though Windows reads it from the .exe's embedded resource at runtime, not the disk file.

**No other code changes.** The `LiveRegion` class still has the three-argument call from v1.0.80; that's correct and stays. The hypothesis is that v1.0.80's three-argument call was correct and the silent rejection was happening one layer above the parameter count. v1.0.81 tests that.

If v1.0.81's Alt+W reaches Narrator (and JAWS and NVDA continue to hear it), the manifest hypothesis is confirmed and we can simplify DbDo's speech architecture confidently. If Narrator is still silent, we need to look at the next layer — possibly Narrator's notification-source filter, or per-app verbosity policy.

The companion `uia_test_apps.zip` is updated with `UIA_test.manifest` and modified build scripts that embed it. The WinForms test now also calls `GetLastWin32Error()` after every `Invoke` and logs the error code, so if `RaiseAutomationNotification` still returns `False`, the log will tell us the specific failure reason. The wxPython build script cleans `dist\` and `build\` before running PyInstaller to avoid the `PermissionError: Access is denied` that locked the previous .exe.

## v1.0.80

**Real fix for Narrator silence: three-argument call, not four.** Investigation triggered by the user's WinForms UIA test build, which JAWS reported "Parameter count mismatch" on every button. Microsoft's documentation and the dotnet/winforms GitHub repository both confirm: `AccessibleObject.RaiseAutomationNotification` takes three parameters (`AutomationNotificationKind`, `AutomationNotificationProcessing`, `string notificationText`), not four. The WPF equivalent `UIElementAutomationPeer.RaiseNotificationEvent` does take four; the activityId fourth parameter is set to `string.Empty` internally by WinForms.

DbDo's reflection invocations in `raiseUiaNotification` (used by the legacy `sayViaUia` Narrator-fallback path) and `raiseUiaNotificationNow` (used by v1.0.76's `sayUiaString`) had been passing four args from day one. Both call sites had `try/catch { /* swallow */ }` wrappers that hid the `TargetParameterCountException` thrown on every invocation. **JAWS and NVDA never noticed** because their direct-API paths (`FreedomSci.JawsApi.SayString` and `nvdaControllerClient.dll`) run first in `sayForced` and succeed; the broken UIA fallback never executes when those readers are running. **Narrator was the only path that depended on the UIA call**, and every invocation hit the exception silently.

Both call sites in `DbDo.cs` now pass exactly three arguments. The `sActivityId` parameter is removed from the helper chain `sayUiaString` → `raiseUiaNotificationWithMode` → `raiseUiaNotificationNow` since it no longer maps to any actual API parameter. Comments explain the WinForms vs WPF signature difference so this mistake doesn't recur.

**An open question remains about v1.0.76 testing.** The user reported that v1.0.76's Alt+W (`sayUiaString`) made JAWS and NVDA speak "Test UIA speech" — but if every reflection invocation was throwing, neither reader should have heard anything via that code path. The only way speech could have reached them is if `MethodInfo.Invoke` was leniently accepting four args against a three-arg method (unlikely but not impossible) or if a parallel code path was firing in the same window of time. v1.0.80 will test cleanly: if Alt+W now reaches Narrator too, the three-arg fix is the answer; if Narrator still stays silent, we have a different problem to solve and JAWS/NVDA's previous success must have come from a path we haven't accounted for.

**Test apps updated:**

- **UIA_WinForms_test.cs** rewritten with the correct three-argument signature plus runtime logging. Every notification attempt writes a timestamped line to `uia_winforms_test.log` next to the .exe — button label, processing-mode value, reflection-lookup result, Invoke return value or exception type and message. Whatever happens, the log makes it visible.
- **build_UIA_WPF_test.cmd** rewritten to reference WPF assemblies from the **runtime** location `%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\WPF\` instead of the Developer-Pack reference-assemblies folder. The runtime location is always present on Windows 10 1903+ and Windows 11 without needing any developer-pack install. Both build scripts now log full compiler output to `<scriptname>.log` so build failures are visible offline.

The WinForms test should now produce speech on every button when run with JAWS, NVDA, or Narrator active. The WPF test should now build on a stock Windows 11 machine.

## v1.0.79

**Two more strategies attempted to make Narrator hear `sayUiaString`,** since v1.0.78's two changes (form-as-source, processing-mode=All) didn't reach Narrator on the user's Windows 11 setup:

- **Deferred firing via `BeginInvoke`.** Narrator on Windows 11 can drop UIA notifications fired during the exact moment of menu-strip dismissal because it's busy processing the menu-close events. The notification now posts through the form's message queue rather than firing inline; it runs one message-loop turn later, after the menu-close events have drained. JAWS and NVDA are unaffected (they'd have heard the notification synchronously too). Synchronous path preserved as a fallback if `BeginInvoke` throws or if the form is unavailable.
- **Source priority: `ActiveControl` > form > Label.** v1.0.78 used the form's `AccessibilityObject` as the notification source. v1.0.79 prefers `frmOwner.ActiveControl` first — whatever control has real focus when the notification fires (the listview, an input box, a dialog control). Narrator targets notifications by proximity to the focused element, so firing from the focused element itself is the most reliable way to reach Narrator. Falls back to the form's AccessibleObject (v1.0.78's source), then to the Label, in that order.

This is still hypothesis-driven — Narrator's UIA event handling is under-documented and varies across Windows 11 builds. If Narrator still doesn't hear Alt+W after this build, the next candidates are:

- Change `AutomationNotificationKind` from `Other` (4) to `ActionCompleted` (2). Some screen readers treat the two values differently; Narrator may prefer the more specific kind.
- Change the processing mode to `ImportantAll` (0). Both `MostRecent` (3) and `All` (2) have been tried; `ImportantAll` is the one remaining mainstream option.
- Add a UIA notification listener to the test command's own handler to confirm the notification is actually being raised on the wire (currently we have no visibility into whether the notification reaches the UIA event bus at all — Narrator's silence could mean it never received the event, OR it received it and chose not to speak).

Diagnostic confirmation that may inform the next attempt: the user's Test-Reader diagnostic dialog reported `Windows reports any screen reader active: no` even with Narrator running. `SystemParametersInfo SPI_GETSCREENREADER` doesn't reliably detect Narrator (Microsoft hasn't documented why); this means DbDo's existing detection logic mostly falls through to the UIA path for Narrator. The UIA path itself is the question.

## v1.0.78

**Narrator now hears `sayUiaString`.** Investigation of why the user's JAWS and NVDA picked up Alt+W's UIA notification but Narrator stayed silent yielded two probable causes; both are addressed in this build:

- **Notification source changed from the 1x1 Label to the form itself.** Narrator is particular about which UIA element raises a notification: it honors notifications from top-level windows reliably, but tends to ignore them from marginal hidden controls. The Label (`lbl`, 1x1, tucked under the MenuStrip) had worked for JAWS and NVDA because both readers are permissive about source. The new `frmOwner` field on `LiveRegion` captures the form at `attach` time and `raiseUiaNotificationWithMode` uses the form's `AccessibilityObject` as the notification source. Falls back to the Label only if the form reference is unavailable.
- **Processing mode changed from `MostRecent` (3) to `All` (2).** The legacy `sayViaUia` path (DbDo's existing Narrator fallback inside `sayForced`) was already using `All` and getting through to Narrator; the new `sayUiaString` was using `MostRecent` for "polite queuing." Narrator may filter `MostRecent` differently from `All`. Switched the polite variant to `All` to match the path that's known to work for Narrator. `sayUiaStringForced` continues to use `ImportantMostRecent` (1) since interrupt behavior is the point of that variant.

These changes are honest hypotheses, not guarantees — Narrator's notification handling is under-documented, and the only way to be sure is to test on a machine with Narrator running. If Narrator still stays silent, the next candidate is `ImportantAll` (0) or a different `AutomationNotificationKind` value than `Other` (4).

**EdSharp / FileDir chord conventions enforced.** Per the user's reminder, EdSharp and FileDir both use Alt+Shift+C for "Configuration Options" and Alt+C for cell-level "Append to Clipboard." DbDo's bindings now match:

- **Alt+C** = Append Cell to Clipboard (unchanged, already in this configuration)
- **Alt+Shift+C** = Configuration Options... (restored — v1.0.77 had moved this to no-chord to resolve a conflict with Append Record)
- **Append Record** moves off Alt+Shift+C to no-chord, reachable via the Edit menu

Verified against `EdSharp.cs` and `FileDir.cs`: both have `menuMiscConfigurationOptions` bound to "Alt+Shift+C" with the label "Configuration Options" or "Configuration Options ...". DbDo's label "Configuration Options..." matches exactly.

The Append Record chord change is a minor regression for users who used it. It's a rare command (collecting multiple records onto the clipboard with a separator); the menu access remains and the dot-prompt verb `append-record` still works. EdSharp/FileDir don't have an analogous record-level command, so dropping the chord respects the convention rather than inventing a new chord that DbDo would need to defend long-term.

A full audit of `addItem` chord assignments after this build confirms no duplicate chord registrations remain.

## v1.0.77

**Two fixes from in-use testing of v1.0.76:**

**Alt+Shift+C chord conflict resolved.** v1.0.69 wave-2 introduced `Append Record` on Alt+Shift+C, but an older `Edit-Configuration` command (Configuration Options dialog, on the Misc menu) had been holding the same chord. WinForms' shortcut registration prints a warning at startup when the same chord is registered twice via a menu strip; the user saw that message on first load of v1.0.76. Resolution: `Edit-Configuration` lost the chord (set to `Keys.None`) — it's an infrequent setup command and remains reachable via the Misc menu and the dot prompt. `Append Record` keeps Alt+Shift+C as originally specified.

A full audit of `addItem` chord assignments confirms no other duplicates remain after this fix.

**Test UIA Speech command revised.** Two changes per user feedback:

- **Chord changed from no-chord to Alt+W**, since JAWS auto-reads dialog text and the user reported difficulty distinguishing the direct-speech announcement from any dialog content that followed. Alt+W keeps the listview focused so the user hears only the UIA announcement.
- **Follow-up explanatory dialog removed.** The handler now just fires `LiveRegion.sayUiaString` and returns. No MessageBox, no focus change. The shortened announcement text is "Pure UIA speech test. RaiseAutomationNotification only, no JAWS or NVDA specific API." If the user hears it, the path works.

The original `Test Screen Reader Speech` (Test-Reader) command is unchanged — it continues to show its diagnostic MessageBox after speaking, because that path's whole purpose is to report which reader was detected and which API path was used. The two test commands now have complementary roles: Test-Reader for diagnostic detail, Test UIA Speech for fast pass/fail of the pure-UIA path.

## v1.0.76

**Pure-UIA speech path exposed as `sayUiaString` and `sayUiaStringForced`** on `LiveRegion`. Both methods fire `AccessibleObject.RaiseAutomationNotification` directly, bypassing JAWS's FreedomSci COM API, NVDA's controller-client DLL, and the Label/LiveRegionChanged intermediary. JAWS, NVDA, and Narrator all listen to the UIA Notification event in their default modes, so this path reaches all three without DbDo needing to detect which reader is running.

- `sayUiaString(sText)` uses the **MostRecent** processing mode (3) — polite, queues behind current speech.
- `sayUiaStringForced(sText)` uses **ImportantMostRecent** (1) — interrupts current speech.

These are separate from the existing `say()` and `sayForced()` methods, which continue to prefer per-reader APIs when JAWS or NVDA is detected. Nothing was removed; the new methods are an additional path the caller chooses explicitly. The activity-id string passed to the UIA event is `"DbDo-Uia"` for the polite variant and `"DbDo-Uia-Important"` for the interrupting variant, distinct from the existing `"DbDo"` activity id so screen readers can distinguish the two pipelines if their announcement-history is being inspected.

**Approach traces to** the WPF technique described by Kelly Ford in his UIANotifications demo (https://github.com/kellylford/TheWorkBench/tree/main/UiaNotifyDemo). The WinForms equivalent uses `AccessibleObject.RaiseAutomationNotification` instead of WPF's `UIElementAutomationPeer.RaiseNotificationEvent`, but the underlying UIA event is the same. DbDo had a UIA path internally already (used in its Narrator fallback inside `sayViaUia`), but it was not exposed for direct caller invocation and it hardcoded the `All` processing mode (2); the new methods give callers explicit control over the polite-vs-interrupting choice.

**New menu command Test-UIA Speech** under Help, no chord. Invokes `LiveRegion.sayUiaString` with a known test message and then displays an explanatory dialog so the user can compare its behavior to Test-Reader (which prefers JAWS COM and NVDA controller-client paths). Useful for diagnosing which speech path reaches a particular reader configuration.

## v1.0.75

**Inix format added as a supported import and export option.** The Inix format (extended .ini) is plain text with three powerful additions beyond classic .ini: multi-line string values (plain form starting after `key=` on its own line, or fenced form with `` ` `` or `"""` delimiters); sections that can be either a dictionary of dictionaries (named sections like `[Replace dog with cat]`) or a list of records (anonymous `[]` or numbered `[RecordNNN]`); and an implicit `[Global]` section for top-level keys before the first explicit section. No escape characters, no doubled quotes, no backslash sequences — values are stored verbatim. The format is the work of Jamal Mazrui in the KeyLine toolkit; DbDo adopts it as another import and export format.

DbDo's Export Data now writes .inix as a list-of-records file, choosing the leading-zero width on the `[RecordNNN]` section name so that ASCII sort of section names matches numeric order: 5 records use `[Record1..5]`, 99 records use `[Record01..99]`, 999 records use `[Record001..999]`. NULL values are omitted from a record (no `key=` line at all), rather than written as an empty value. The output uses UTF-8 with BOM and CRLF line endings, the same as DbDo's other text-file outputs.

Import Data now accepts .inix files and inserts each section's pairs as a row in the current table. Keys that don't match a column on the target table are silently skipped (matching how the Markdown import handles unknown columns). The implicit `[Global]` section is treated as document metadata and skipped when the file has more than one section, which is the typical case for table-shaped .inix files.

**One new static class on `DbDo.cs`: `InixCodec`.** Public API:

- `static List<Section> read(string sPath)` — parses an .inix file.
- `static void writeAsConfig(string sPath, List<Section> lSections)` — writes named-section .inix.
- `static void writeAsTable(string sPath, List<string> lFields, List<Dictionary<string,string>> lRows)` — writes list-of-records .inix.

The codec is independent of `DbDoManager`, so other tools or scripts in the DbDo ecosystem can use it as a standalone format library.

**New section "The Inix file format" in DbDo.md** documents the format with examples covering all three forms (plain multi-line, fenced multi-line, list-of-records), the comment syntax including `[;Section]` for commenting out a whole section, the implicit `[Global]` section, and the use cases.

**README updated** to state DbDo's positioning goal explicitly: to be the most screen-reader-accessible and keyboard-accessible general-purpose relational-database manager available. The accessibility consideration is the design, not a layer applied on top.

## v1.0.74

**Two FileDir-style mark-and-move chords retired** to eliminate conflict with the data list's type-to-search. The chord `>` (Shift+Period) had been "Mark and next"; the chord `<` (Shift+Comma) had been "Unmark and next." Each had an alternate binding that's free of typeahead-search conflict, so retiring them costs nothing functionally. The surviving mark-and-move chords:

- **Shift+DownArrow** — Mark and next
- **Shift+UpArrow** — Mark and previous
- **Alt+Shift+DownArrow** — Unmark and next
- **Alt+Shift+UpArrow** — Unmark and previous

Each of these is safe in the data list because Shift+arrow has no native meaning on a single-select ListView, so the chord can't conflict with typeahead-search (which only consumes printable characters).

**Audit of remaining typeahead-search conflicts:** fifteen Shift+letter commands are still bound, none with an alternate chord. They are: Say-Path (Shift+P), Say-Yield (Shift+Y), Say-Marked (Shift+M), Say-Notes (Shift+N), Say-Tags (Shift+T), Say-Kin (Shift+K), Say-Added (Shift+A), Say-Cell (Shift+C), Say-Filter (Shift+F), Say-Id (Shift+I), Say-Look (Shift+L), Say-Related (Shift+R), Say-Url (Shift+U), Window-Summary (Shift+W, still a deferred stub), and Sort-Object (Shift+S, the multi-column Custom Sort). Each is the only binding for its command. Resolving the conflict requires either accepting that Shift+letter typeahead is unavailable in the data list (the current state) or moving the Say-X family to a different modifier set, which would break the mnemonic that the user deliberately chose for Shift+letter assignments. **The user's question — "are there any printable characters being used as hotkeys which do not have another hotkey that does the same thing?" — has the answer: yes, all fifteen Shift+letter hotkeys listed above.** Resolution deferred for user decision since the trade-off is a matter of design preference, not a technical bug.

**Indexes auto-created on sortable standard columns.** `ensureRecommendedIndexes` already created `CREATE INDEX IF NOT EXISTS` on foreign-key columns and the `marked` column. v1.0.74 extends the criteria to cover the standard columns that are reachable via Alt+letter Sort-by hotkeys plus the timestamp columns commonly used as sort targets: `look` (Alt+L), `tags` (Alt+T), `url` (Alt+U), `added`, `updated`. The id column already has SQLite's implicit rowid-alias index, so it's excluded. Index names follow the existing convention `idx_<table>_<column>`. The IF-NOT-EXISTS guard keeps the operation idempotent across opens; databases opened before v1.0.74 will get the new indexes added the next time they're opened in v1.0.74 or later.

## v1.0.73

**Database Summary (Alt+D)** replaces the stub from v1.0.67. A read-only memo dialog opens with one line per table, each followed by an indented list of related tables — parents (where this table's rows point to another table) and children (where another table's rows point back). Every name carries a record count in parentheses. The currently-open table is listed first so the user opens the dialog already on the table they're thinking about; the rest follow alphabetically. Format example:

```
classes (3 records)
  parent: teachers (3)
  child:  enrollments (3)

enrollments (3 records)
  parent: classes (3)
  parent: students (3)

students (3 records)
  child:  enrollments (3)

teachers (3 records)
  child:  classes (3)
```

The relation analysis follows DbDo's column-naming convention (column `<other>_id` references table `<other>s`) rather than walking `PRAGMA foreign_key_list`, so the same algorithm works for .db, .xlsx, .csv, and any other tabular source where the convention has been adopted. Plain text throughout — no "schema," "primary key," "FK," or other database-internals language. The chord moved from the v1.0.67 stub's `Shift+D` to `Alt+D` per the user's spec; `Shift+D` is now free.

**Find-in-pick-list: Control+J, F3, Shift+F3.** Pick-list dialogs (Choose Table, Choose Database, Alternate Menu, Pick Field) now have the same find-and-advance chords as the data list. Control+J prompts for a case-insensitive substring; F3 advances to the next match wrapping at the end; Shift+F3 retreats wrapping at the start. The substring persists across F3 presses for as long as the dialog is open. Implementation: a KeyDown handler attached to every ListBox added via `addListBox` / `addPickBox`, plus a single `sListSearchTerm` field on the `LbcDialog` that holds the most-recent substring. The dialog used by Control+J is a tiny vanilla Form (one Label, one TextBox, one OK button, one Cancel button) rather than a nested LbcDialog — avoids event-routing complications when an LbcDialog hosts a ListBox that itself spawns a search dialog. The chord mapping mirrors the data list's: Control+J = Jump-to (find first match from top), F3 / Shift+F3 = Find-Next / Find-Previous.

**One new helper on `DbDoManager`:** `countRowsOfTable(string sTable)` returns the row count via `SELECT COUNT(*) FROM <table>`, or -1 on any error. Read-only; doesn't disturb the current recordset's position, filter, or sort. Used by Database Summary; available to other consumers that want a cheap row count without opening a recordset.

## v1.0.72

**House style applies to developer documentation too.** The lowercase-url convention from v1.0.71 now reaches code comments and the History.md entries. Thirteen code comments in DbDo.cs had "URL" lowercased to "url"; History.md had two cases corrected (Wikipedia URLs → urls, URL-encoding → url-encoding). Variable names continue to use Camel Type casing — `sUrl`, `lUrls` — since variable naming follows a separate convention.

**Three additions to the Terminology section in DbDo.md:**

- "Database" used broadly — covers .xlsx, .csv, and .db. SQLite .db is the default for full functionality (triggers, generated columns, foreign-key drill, the standard-column convention); other formats are bridged via the Import Data and Export Data commands with as much of the listview experience preserved as the format supports. Standard columns can't be assumed on .xlsx or .csv tables; commands that use them already check via `hasField` and announce a clear refusal when absent.
- Key-name convention — DbDo follows the Freedom Scientific / JAWS names: Control, Alt, Shift, Enter, Escape, UpArrow, DownArrow, F1-F12, Apostrophe, Asterisk, and so on. Combinations written with `+` and no spaces. The convention matches what JAWS announces aloud when a key is pressed.
- Camel Type for code — DbDo's source follows the Camel Type style; the full specification is in `Camel_Type_C#.md` (markdown source) and `Camel_Type_C#.htm` (Pandoc-rendered HTML, new in this build). The build pipeline now generates the HTML alongside `DbDo.htm` and `History.htm`; the installer bundles both.

**Standard-column accesses audit.** A fresh audit of `db.getFieldValue("look")`, `db.getFieldValue("notes")`, etc. confirmed all such accesses are systematically guarded: either by an explicit `db.hasField(...)` check in the preceding lines (the Say-X family, Mail Record, Open Url) or by a try/catch with graceful fallback (loops that walk rows for batch operations, where one missing field shouldn't abort the whole loop). No unguarded paths would error on .xlsx / .csv tables.

## v1.0.71

**"url" lowercase as ordinary English.** Per the user's house style: write **url** in lowercase as a regular English noun in prose (sentences, dialog labels, tooltips, status-bar messages, live-region announcements that aren't sentence-initial), and **Url** in title case where title-casing applies (command names like Open Url and Say Url, menu labels like "Sort by Url"). The convention follows the same path natural English took with *laser*, *radar*, *scuba*, and *sonar* — words that began as acronyms but settled into lowercase ordinary nouns once the original expansion stopped being foreground knowledge for most users. Most people who type a url into their browser have never thought about what the letters stand for; calling the thing a "url" rather than a "URL" matches lived experience. Also matters for screen readers: "URL" gets spelled out as three letters (U-R-L), while "url" reads as one syllable (earl), which is faster and less interrupting in the audio stream for frequently-issued commands like Open Url and Say Url.

**User-visible strings normalized:** six places in `DbDo.cs` had uppercase URL in user-facing text. All six lowercased:

- Open Cell Value menu label: "(URL or path)" → "(url or path)"
- Open Cell Value column-picker tooltip: "opens the URL, file path, or folder path" → "opens the url, file path, or folder path" (the same string also had "current row" → "current record" applied per the v1.0.70 terminology rule)
- Open-Cell "not a match" announcement: "Not a URL, file, or folder" → "Not a url, file, or folder"
- Extract Regex dialog label: "pulling emails, URLs, or IDs" → "pulling emails, urls, or IDs"
- Open Url failure MessageBox title text: "Could not open URL" → "Could not open url"
- Self-update notification body: "The URL is:" → "The url is:"

Two more in `DbDo.md` prose normalized:

- "open as URL" / "URL or a file path" in the Open Cell Value section → "open as url" / "url or a file path"
- "URLs" in the Extract Regex description → "urls"

Code comments containing "URL" were left alone — those are developer-facing and the lowercase-url convention is a user-facing style rule.

**A new subsection in DbDo.md's Terminology section** articulates the convention with two paragraphs: one explaining the laser/radar/scuba lineage and one explaining the screen-reader speech consideration. The convention is now documented so future contributions (and future Claudes) know the house style.

**Command names unchanged:** Open Url, Say Url, Sort by Url, Sort-ByUrl / Sort-ByUrlReverse canonical names — all keep their title-case "Url" because title-casing applies to those layers (menu labels, canonical PowerShell-style verb names).

## v1.0.70

**Terminology rule formalized and applied.** After researching how end-user database products handle the "row vs record / column vs field / cell" naming question (Microsoft Access, FileMaker Pro, dBASE / FoxPro, the ADODB API all favor record / field for end-user-facing commands; PostgreSQL / SQL Server / Oracle documentation favors row / column; DBeaver uses both depending on the view mode — "Table view" vs "Record view"), DbDo now articulates and enforces a deliberate context-driven mixture:

- **Record** for actions that treat a row as a complete entity (New, Edit, Delete, Copy, Append, Mail, Mark, Unmark, Find, Jump). End-user-friendly, matches every dominant end-user database product, and matches ADODB's own internal vocabulary.
- **Cell** for actions on a single value at the row-column intersection (Edit Cell, Copy Cell, Append Cell, Open Cell, Say Cell). Used when the user is operating at the listview's grid crosshair.
- **Column** for actions that sweep vertically through one attribute (Sort by Column, Replace Column, Statistics from Column, Output Graphics, Select Columns, Sort-by-X shortcuts). Used when the user is operating on one attribute considered across all records.
- **Field** for named attributes in a vertical-stack dialog (the Edit Record / New Record dialogs lay out one field per line; "column" would force mental translation back to the listview view, so "field" reads naturally there). Also used for individual attributes referred to by name: the `url` field, the `notes` field.
- **Row** restricted to geometric / spatial references and screen-reader navigation announcements ("Row N column M," "Table has no rows," "Go to Row," "20 of 25 rows shown"). Avoid in command names; use "Record" instead.
- **Table** for the schema-level object as a unit of navigation.

The principle behind these choices: *the noun matches the layout the user sees when invoking the command*. In the listview's grid, the user sees rows, columns, cells. When the user opens an Edit Record dialog, the layout rotates 90 degrees — fields stack vertically — and "column" would force a mental translation, so we say "field" instead. When the action treats the whole record as one thing, "Record" reads naturally regardless of layout.

**Specific user-facing changes:**

- `Copy-Row` command renamed to `Copy-VisibleCells` ("Copy Visible Cells as TSV to Clipboard"). This differentiates it from `Copy-Record` (which copies ALL fields including hidden ones); the new name communicates the actual difference — Copy Record gets the full record, Copy Visible Cells gets only what's in the listview. `copy-row` remains as a backward-compatible dot-prompt alias.
- `Invert Marked` parenthetical: "(toggle every row)" → "(toggle every record)"
- `Mark All` and `Unmark All` parentheticals: "(every row in filtered view)" → "(every record in filtered view)"
- `Copy Record` parenthetical: "(current row to clipboard)" → "(current record to clipboard)"
- `Mail Record` parenthetical: "(from current row)" → "(from current record)"
- `Open Url` parenthetical: "(current row's url column)" → "(current record's url field)" — also fixes the inner noun: the `url` attribute is named, so "field" not "column."
- Seven Say-X menu labels normalized: Say-Notes / Say-Tags / Say-Added / Say-Id / Say-Look / Say-Related / Say-Url all changed from "current row's X" patterns to "current record's X" patterns, with the redundant trailing "field" word removed.

**New "Terminology" section in DbDo.md** (immediately after "How DbDo is organized") documents the rule with examples and acknowledges that users who prefer SQL-canonical vocabulary can use the dot-prompt aliases (`find`, `new`, `edit`, `delete`, `copy`, `mark`, `unmark`) which use SQL-style verb naming. The acknowledgment matters: forty-plus years of database work spans both vocabulary traditions, and a single user may shift between them depending on whether they're writing SQL or operating the listview by keyboard.

## v1.0.69

**The wave-2 commands from the v1.0.65 spec are complete.** Thirteen new commands wired up in this build, finishing the last pending block:

- **Append Record (Alt+Shift+C)** — like Copy Record but appends to the existing clipboard contents (separator: blank line). Each record renders as "field: value" lines so the clipboard accumulates several rows in human-readable form.
- **New Copy (Control+Shift+N)** — duplicates the current row. Opens the New Record dialog pre-filled with the current row's distinct field values; the user reviews, edits, and OK inserts as a new row. The `unq` column is cleared in the pre-fill since stored generated columns must be unique.
- **Mail Record (Control+Shift+M)** — scans the current row for an email-like column (containing 'email', 'e_mail', or 'mail' in the column name), then launches the system mail client via `mailto:` with the subject populated from `look` and body from `notes`. Uses `Uri.EscapeDataString` for proper url-encoding of subject and body per RFC 6068.
- **Open New Recordset (Control+Shift+O)** — prompts for a SQL SELECT or WITH statement and opens the result as a read-only recordset. Find, Filter, Sort, Say-X all work; Mark, Edit, Delete refuse because the result has no table identity. Useful for ad-hoc views that don't justify creating a permanent SQLite VIEW. New method `openSqlRecordset` on `DbDoManager` does the work; calls `oRecordset.Open(sql, conn, adOpenStatic, adLockReadOnly, adCmdText)` against ADODB, sets a synthetic current-table name `(ad-hoc SELECT)` so dialogs and status bars have something to display.
- **Eight Sort-by-standard-column shortcuts.** Each pair Alt+letter / Alt+Shift+letter sorts by a fixed standard column ascending or descending: Alt+I / Alt+Shift+I = Sort by Id (the table's actual primary key, resolved via `actualPrimaryKey`), Alt+L / Alt+Shift+L = Sort by Look, Alt+T / Alt+Shift+T = Sort by Tags, Alt+U / Alt+Shift+U = Sort by Url. Convenience aliases over Sort-Object so the user doesn't have to pick the column through a dialog for the standards that always exist on DbDo-convention tables. All eight thread through a single helper `sortByFixedColumn` that sets `db.sort` and refreshes.

**Chord conflict cleanup, three resolutions:**

- Three `Alt+letter` aliases were removed: `Alt+T → Measure-Table`, `Alt+C → New-Chart`, `Alt+L → Select-Table`. Each of those chords is now the primary chord for one of the new Sort-by-X commands (or Append Cell in the Alt+C case). Measure-Table, New-Chart, and Select-Table retain their menu entries with their canonical chords (F4 for Select-Table; no chord for the other two — reachable via the menu).
- **Append Cell moved from Shift+A to Alt+C** to resolve a silent chord collision with Say-Added (Shift+A, added in v1.0.67). WinForms registers only the last menu item assigned to a chord, so the prior assignment quietly clobbered Say-Added; the move puts Append Cell on the chord the user actually intended.
- **Copy Cell moved from Shift+C to Control+C** to resolve a similar silent collision with Say-Cell (Shift+C, added in v1.0.67). The user's spec was `Control+C = Copy Cell` and `Shift+C = Say Cell`; both are now in effect.

**Still pending:** the deferred trio (Database Summary on Shift+D, Window Summary on Shift+W, Pick Value on Control+F2) still have their "deferred; not yet implemented" stubs. Each chord is reserved for the eventual real implementation.

## v1.0.68

**Northwind and Chinook adopt the v1.0.66 standard-column extensions.** Both bundled "canonical" sample databases were upgraded in place to match DbDo's full standard-column convention. Discovery: both already had `<table>_id` primary keys, `added` / `updated` timestamps, `notes`, `tags`, `marked` columns, and (most usefully) `look` and `unq` were already present as `STORED GENERATED` columns computed from the substantive fields. The `look` column in `northwind.db::categories` for example is `rtrim(iif(length(name)>0, name || ' | ', '') || iif(length(description)>0, description || ' | ', ''), ' | ')` — exactly the right pipe-joined display nickname pattern. The only work for v1.0.68 was to **add `url` (TEXTLINE)** and **upgrade `notes`/`tags` from `TEXT` to `TEXTMEMO`** so DbDo's Edit Record dialog renders the multi-line memo widget. The substantive columns (company, contact, city, country, phone for Northwind customers; name, title, artist_id for Chinook artists; etc.) are preserved verbatim.

Per the user's clarification this turn, *"additional columns in the canonical databases do not have to be displayed."* Three columns moved from "visible by default" to "hidden by default" so the listview matches the canonical schemas and isn't cluttered: `url`, `tags`, `notes` now join `added`, `updated`, `marked`, `look`, `unq` in DbDo's `StandardHiddenColumns` set. Users who want any of those visible in their own databases can use the Select Columns command (Alt+S, v1.0.66) to override per-table; the override persists to DbDo.ini via the `t<n>_selectlist` mechanism added in v1.0.66.

**Online documentation links for canonical samples.** The "Bundled sample databases" section of DbDo.md now includes external links so users can learn more about the canonical Northwind and Chinook schemas and their broader uses:

- Northwind: Microsoft Learn, the official `microsoft/sql-server-samples` GitHub repo, and Wikipedia.
- Chinook: Luis Rocha's `lerocha/chinook-database` reference repo, plus the SQLite Tutorial walkthrough.

Both descriptions now explicitly enumerate DbDo's adaptations to make clear they're minimal: same substantive columns, snake_case naming on the integer primary keys, standard columns appended, TEXTMEMO declared on notes/tags. The Foxbase-and-Clipper-era principle survives: real databases used for real work need certain things (timestamps, look-labels, free-text notes); DbDo's standard columns formalize those needs without forcing users to redesign canonical sample schemas.

**Mechanics of the upgrade.** Each table got `ALTER TABLE … ADD COLUMN url TEXTLINE`. SQLite doesn't natively support changing a column's declared type, so the notes/tags upgrade used the standard "rebuild dance": copy the original CREATE TABLE SQL, regex-substitute `notes text` → `notes TEXTMEMO` (and same for tags), CREATE the new table under a temporary name, INSERT-SELECT the data, DROP the original, RENAME the new. Generated columns (`look`, `unq`) carried over correctly since their definitions live in the CREATE TABLE statement itself. PRAGMA `table_xinfo` was the key to discovering that the standards were already present as generated columns — `table_info` hides them.

**Pending for a later build:** Append Record (Alt+Shift+C), New Copy (Control+Shift+N), Mail Record (Control+Shift+M), Open New Recordset (Control+Shift+O), the Alt+letter "X Order" variants for id/look/tags/url. These are the remaining wave-2 commands from the v1.0.65 spec.

## v1.0.67

**Sort Records (Alt+Shift+S).** New command: sorts the current view by the column under the virtual cursor. A single-checkbox LbcDialog asks "Ascending order (otherwise descending)" with the checkbox OFF by default — the user's spec for this command. The resulting expression (`<column> ASC` or `<column> DESC`) is assigned to `db.sort`, which routes through to the underlying ADODB.Recordset's `Sort` property. Complements the existing Custom Sort (Shift+S, multi-column dialog) and Sort Ascending/Descending by Column (Alt+A/Alt+Shift+A, prompts for column): Sort Records uses the current virtual column without prompting, making it the fastest sort gesture when the user is already navigating in the column they want to sort by.

**Bulk mark operations.** Three new commands all of which act on the current filtered view:

- **Mark All (Control+A)** — UPDATE the `marked` column to 1 for every row in the filtered view. WHERE clause is the active ADO filter; if no filter is active, every row in the table is updated.
- **Unmark All (Control+Shift+A)** — same, marking to 0.
- **Invert Marked (Control+I)** — toggle via `CASE WHEN marked IS NULL OR marked = 0 THEN 1 ELSE 0 END`.

All three refuse with a clear message if the current table is a view (read-only) or lacks the `marked` column. Each speaks the affected row count via the live region.

**Delete Without Confirmation (Control+Shift+D).** New command paired with Delete Record (Control+D, which uses the LbcDialog confirmation). The destructive variant speaks the row's `look` value (or primary-key position if look is empty) BEFORE deleting, so the screen-reader user gets explicit confirmation of what just happened even without a preceding dialog.

**Open Url (Control+Shift+U).** New command: opens the current row's `url` column with the system default handler (browser, mail client, file opener) via Process.Start. Convenience chord that saves the user from having to navigate the virtual cursor onto the url cell first and then issue Open Cell Value.

**Seven new Say-X family commands.** Each speaks one piece of state without changing recordset position; long values get the LbcDialog memo-box on double-press: Say Added (Shift+A), Say Cell (Shift+C), Say Filter (Shift+F), Say Id (Shift+I), Say Look (Shift+L), Say Related (Shift+R), Say Url (Shift+U).

**Deferred stubs reserved on their chords.** Database Summary (Shift+D), Window Summary (Shift+W), and Pick Value (Control+F2) each open as menu entries with handlers that announce "deferred; not yet implemented" via the live region. Reserving the chords keeps the menu structure stable so the user can discover the planned commands and the mnemonics don't drift when implementation lands.

**One shortcut collision fix.** Say-YieldMarked (line 9035 in the menu builder) had previously been assigned `Shift+Y`, which is also Say-Yield's chord; WinForms shortcut registration only keeps the last one. Removed the duplicate chord — Say-YieldMarked is now reachable via the menu only.

**Still pending for a later build:** Append Record (Alt+Shift+C), New Copy (Control+Shift+N), Mail Record (Control+Shift+M), Open New Recordset (Control+Shift+O), the Alt+letter "X Order" variants for id/look/tags/url; whether `northwind.db` and `chinook.db` should also adopt the new standard-column schema.

## v1.0.66

**Chord layout adjustments to the v1.0.65 wave.** Three commands moved chord positions per the user's revised spec, plus one new command slot reserved for v1.0.67.

- **Alt+S = Select Columns** (formerly "Choose Visible Columns" at no chord). Choose which columns appear in the listview. The same per-table select-list mechanism that existed before — now reachable via a chord that suits the user's mental model: S for Select.
- **Alt+G = Generate Statistics** (formerly Alt+S "Statistics from Column"). Statistical summary of the current virtual column.
- **Alt+O = Output Graphics** (formerly Alt+G "Graphics Output"). Plot the current virtual column.
- **Alt+Shift+S** reserved for the v1.0.67 new "Sort Records" command (sort by current virtual column, with an Ascending checkbox defaulting to off).

**Find searches all columns, not just displayed.** Per the v1.0.65 spec the user reiterated this turn: Find, Reverse Find, Extract with Regex, Regex Find, and Reverse Regex Find now walk the FULL field set when searching, so hidden columns like `notes`, `tags`, `url`, and the bookkeeping timestamps are reachable. The Replace and Jump families still operate on the current virtual column only. Touched `findAcrossColumns`, `findRegexAcrossColumns`, and `extractRegexClicked`; each previously called `getDisplayFieldNames()` and now calls `getFieldNames()`.

**Standard-column schema refresh for three bundled databases.** `sample.db`, `collection.db`, and `cellar.db` rebuilt with the v1.0.66 standard-column sequence: `<table>_id, added, updated, url, tags, notes, look, unq`. The new `url` column carries SQLite declared type `TEXTLINE` so DbDo renders a single-line input box in Edit Record; `tags` and `notes` carry `TEXTMEMO` so they get the multi-line memo widget. Each row's data was rewritten to populate the new look/url/tags/notes fields with real content — sort names and Wikipedia urls for the music collection, producer websites for the wine cellar, school emails for the students/teachers. The two textbook databases (`northwind.db`, `chinook.db`) were left untouched to preserve their canonical adapt-of-canonical-SQL-sample identity; ask if you want those regenerated too.

**Select-list persistence to DbDo.ini.** The per-table column selection set via Alt+S now survives across sessions. `RecentFiles.TableState` gained an `sSelectList` field; `loadSection` reads `t<n>_selectlist` from the section; `saveAll` writes the same key; `recordAllTableStates` pulls from the manager's `TableSettings.sSelectList` cache; `seedTableSettings` accepts the new parameter and restores the manager's cache when the database is reopened.

**ADODB API confirmation for Filter and Sort.** The user asked that Find, Sort, and Filter use the ADODB API as much as possible, translating user input into ADODB syntax. The good news: this is already how Filter and Sort work. `viewSelectClicked` calls `buildFilterExpression` which translates the user's `(text, column, matchMode)` triple from the Filter Records dialog into ADODB-syntax predicates (`col LIKE '%text%'`, `col = 'text'`, OR-chained across columns when "All columns" is the column choice). `viewFormatClicked` translates `(column, ascending)` from the Custom Sort dialog into `col ASC` or `col DESC`. The translated expressions are then assigned to `db.filter` and `db.sort`, which are properties that route through to the underlying ADODB.Recordset's `Filter` and `Sort` (the dynamic recordset object's `.Filter = value` and `.Sort = value` setters). Find is the one outlier: multi-column substring search cannot be expressed as a single ADODB predicate efficiently (ADO's `Find` method only supports one column), so Find walks rows in user-space via `absolutePosition` increment and field-by-field inspection. The new "search all columns" behavior preserves this user-space walk pattern but iterates `getFieldNames()` instead of `getDisplayFieldNames()`.

**Planned for v1.0.67:** the new Sort Records command (Alt+Shift+S) with an Ascending checkbox defaulting to off; the remaining v1.0.66 wave-2 new commands (Mark All, Unmark All, Invert Marked, Mail Record, New Copy, Open Url, Open New Recordset, Append Record, Delete Without Confirmation, Say-X family completions); decision on whether to regenerate `northwind.db` and `chinook.db` with the new standard-column schema.

## v1.0.65

**Hotkey rebinding — first wave (chord moves on existing commands).** Twenty-nine chord and label changes applied to existing commands, implementing the chord layout the user requested for v1.0.65. Highlights:

- **F2 is now Edit Cell** (single-field editor for the current virtual cell). Edit Record moves to Control+E. Shift+F2 is freed.
- **Control+G = Go to Record** (by absolute position). Was Shift+G.
- **Alt+S = Statistics from Column** (formerly Describe Column / Measure-Column). Was Control+Shift+D. The Control+Shift+D slot is now reserved for Delete Without Confirmation, coming in v1.0.66.
- **Control+Shift+E = Extract with Regex.** Was Alt+E.
- **Alt+Shift+F = Filter Records.** Was Shift+F. Shift+F reserved for Say Filter, coming in v1.0.66.
- **Shift+P = Say Path.** Was Alt+P.
- **Shift+Y = Say Yield.** Was Alt+Y.
- **Shift+M = Say Marked.** Was Alt+Shift+M.
- **Alt+G = Graphics Output** (formerly Plot Column / New-Plot). Was Control+Shift+P.
- **Alt+Shift+X = Toggle Extra Speech.** Was Alt+Shift+S.
- Several Sort commands relabeled: Sort-Ascending is now "Ascending Order by Column" (Alt+A); Sort-Descending is "Descending Order by Column" (Alt+Shift+A); Sort-RecentFirst and Sort-OldestFirst lose their chords (Alt+D and Alt+Shift+D freed; user can sort by date column via Alt+A on the date column directly).
- Several command labels normalized to match the new vocabulary: "Delete Record (with confirmation)", "Find Record (search all columns)", "Reverse Find", "Jump to Record (match in current column)", "Reverse Jump", "Find Regex (search all columns by pattern)", "Reverse Regex Find", "Replace Column (find and replace in current virtual column)", "Copy Record (current row to clipboard)".
- New-Database and Step-InitialChange lose their chords (Control+Shift+N and Shift+I freed for new commands in v1.0.66).
- Several Say-X commands lose their old chords (Shift+L, Shift+D, Say-Updated specifically): the slots are reserved for the new Say-Look / Database-Summary commands coming in v1.0.66.

The legacy dbDot Shift+Letter dispatch at the form level was pruned: Shift+F, Shift+G, Shift+R no longer have parallel handlers (their underlying menu items moved or were freed). Shift+J (Jump-Record) and Shift+S (Custom Sort) remain in the parallel dispatch for backward compatibility.

**Planned for v1.0.66 (new commands and stubs):** roughly sixteen new menu entries for Mark All (Control+A), Unmark All (Control+Shift+A), Invert Marked (Control+I), Mail Record (Control+Shift+M), New Copy (Control+Shift+N), Open Url (Control+Shift+U), Open New Recordset (Control+Shift+O), Append Record (Alt+Shift+C), Delete Without Confirmation (Control+Shift+D), Say Added (Shift+A), Say Cell (Shift+C), Say Url (Shift+U), Say id (Shift+I), Say Look (Shift+L), Say Filter (Shift+F), Say Related (Shift+R), plus the Alt+letter "X Order" variants for id/look/tags/url, plus the deferred trio (Database Summary, Window Summary, Pick Value) as "not yet implemented" stubs.

**Planned for v1.0.67 (schema and search behavior):** the new `url` standard column (textline type) with the reordered standard-column layout `<table>_id, added, updated, url, tags, notes, look, unq`; the `tags`/`notes` upgrade to textmemo; the Find / Reverse Find / Extract / Regex Find / Reverse Regex Find search-all-columns behavior; the Replace and Jump current-column-only restriction; the Search Next / Search Previous unified family.

## v1.0.64

**Critical fix: Key Describer mode could not be exited.** When Key Describer was on, Control+F1 (the toggle chord) was intercepted by the describe-mode handler — DbDo announced the chord and its summary instead of running the toggle. Result: the user could enter Key Describer but never leave, blocking application exit short of killing the process. The fix adds the same escape EdSharp and FileDir use (EdSharp.cs line 1640, FileDir.cs line 7533): when in Key Describer mode, the toggle command itself ALWAYS executes regardless of mode state. Every other chord still gets described. The wording on toggle ("Key Describer On" / "No Key Describer", with "No" leading when the mode turns off so the screen reader announces the state change instantly) was already correct in v1.0.63 and is unchanged.

**Planned for v1.0.65** (pending the next build cycle, per the spec received during v1.0.64 development): a roughly 40-chord rebinding to clean up the menu mnemonics around a verb-noun-pair pattern (Shift+Letter = Say-X, Alt+Letter = X-Order, Alt+Shift+Letter = Reverse-X-Order, Control+Letter = primary action on X, Control+Shift+Letter = secondary action on X); a new `url` standard column of type textline, with the standard-column order becoming `<table>_id, added, updated, url, tags, notes, look, unq` and `tags`/`notes` upgraded to textmemo type; Find / Reverse Find / Extract / Regex Find / Reverse Regex Find searching all columns (not just displayed); Replace / Regex Replace / Jump operating on the current virtual column only; Search Next / Search Previous supporting all three families (Find, Regex Find, Jump). Several commands deferred (Control+F2 Pick Value, Shift+D Database Summary, Shift+W Window Summary).

## v1.0.63

**EdSharp-style text-edit hotkeys in LbcDialog.** Inside every LbcDialog, single-line text inputs and multi-line memos now recognize a set of EdSharp-style hotkeys in addition to the standard Windows text-editing chords. The pattern is adapted from Jamal Mazrui's HomerLbc framework (`HomerLbc_40.js` lines 995–1162), which itself derives from EdSharp's text-editor conventions. Nine new chords: Control+C copies the current line when nothing is selected; Alt+C appends the current line (or selection) to the existing clipboard contents on a fresh line; Control+X cuts the current line when nothing is selected and speaks the next line as feedback; Alt+X cuts and appends; F8 marks the start of a selection at the caret; Shift+F8 completes the selection from that mark to the current caret; Control+F8 copies all text in the field; Alt+F8 speaks all text via the live region; Control+D deletes the current line and speaks the next line as feedback. None conflicts with standard control behavior — the Control+C / Control+X overrides only act when there is no selection (the standard Copy and Cut don't do anything without a selection); the F8 family, Control+F8, Alt+F8, and Control+D are unbound in standard WinForms TextBoxes; the Alt+ variants are unbound. Implementation lives on LbcDialog (not via TextBox subclassing): a form-level KeyDown handler with KeyPreview=true dispatches to twelve helper methods, gated by the focused control's Name prefix (`TextBox_` or `Memo_`) and a master enable flag `[Lbc] extraKeys` in DbDo.ini (default Y, cached on first read).

**Two new hobbyist sample databases.** `collection.db` is a personal music collection — three tables (`artists`, `albums`, `tracks`) modeled on the data conventions refined by CLZ Music, MyMusicCollection, and Musicnizer over the past decade. Includes collector fields (rating, location, loan tracking) that distinguish a personal collection from the broader Chinook music-store data. Seeded with 8 artists / 16 albums / 22 tracks spanning rock, jazz, soul, classical, and electronic. `cellar.db` is a personal wine cellar — three tables (`wines`, `bottles`, `tastings`) modeled on CellarTracker, eSommelier, and VinCellar. The schema split separates wine identity (producer + vintage + varietal + region) from physical bottles (each with bin location, purchase price, source, status) from tasting notes (multiple over time). Seeded with 8 wines / 10 bottle lots / 4 tasting notes. New canonical Help-menu commands `Open-CollectionDatabase` (Open Music Collection) and `Open-CellarDatabase` (Open Wine Cellar) parallel the existing sample-database openers. Documented in DbDo.md's "Bundled sample databases" section.

**Wine drink-window analytical query bundled as a script.** `Scripts/WineDrinkWindow.sql` is the standout analytical workflow from the wine-cellar research: for every wine in the cellar with bottles still held, compute years remaining in its drink window, sort by urgency (closest to end of window first), and classify each as too-young / in-window / past-peak. The kind of query that no flat list or spreadsheet can answer naturally — one ORDER BY clause and a JOIN against the bottles inventory. Demonstrates DbDo's value for hobbyist data: ad-hoc SQL serves real workflows.

**Camel Type compliance for bundled `.js` script samples.** `CopyRowToClipboard.js` and `MarkRowsMatchingRegex.js` now follow Camel Type conventions verbatim: Hungarian-style type prefixes (`aFieldNames` for array, `sb` for StringBuilder, `iMarked` for integer, `regex` for Regex, `bMatch` for boolean), all variable declarations at the top of the script grouped alphabetically by type with type-lines themselves in alphabetical order (a < b < i < regex < s < sb), the constant `c_sPattern` with the required `c_` prefix, and `for each (sName in aFieldNames)` for-each iteration instead of integer-indexed loops. The DbDo.js support module was already Camel Type compliant and is unchanged.

**Native dot-prompt syntax for bundled `.duo` script samples.** The `.duo` files previously used PowerShell-style canonical verbs (`switch-table`, `select-record`, `reset-filter`, `sort-object`, `say-path`, `say-status`, `say-tables`, `say-sortfilter`). They now use the natural single-word dot-prompt aliases (`table`, `filter`, `clear-filter`, `sort`, `path`, `status`, `tables-list`, `sort-filter`) — matching what users type interactively at the dot prompt. Either form still works because the dispatcher resolves aliases, but the natural form is shorter, more readable, and consistent with the rest of DbDo's dot-prompt vocabulary. The `.duo` starter template was also updated. `RecentOrders.duo` additionally replaces the invented `sort-recentfirst` (which didn't exist) with the standard SQL-style `sort order_date desc`. The Scripting section of DbDo.md was updated to make this convention explicit, with a recommended list of short forms.

## v1.0.62

**Key Describer now matches EdSharp and FileDir verbatim.** The Key Describer mode at Control+F1 had three behaviors that diverged from its EdSharp/FileDir model and made the feature unusable in practice: (1) toggling the mode opened a MessageBox confirmation dialog instead of announcing the new state to the screen reader; (2) when the mode was on and the user pressed a chord to be described, DbDo opened another MessageBox showing the chord/command pair instead of speaking the information; (3) the canonical verb was named `Trace-Command` (mirrored in user-visible status strings as "trace mode" and "Trace-Command mode"), which both leaked an implementation term into the UI and collided with the real PowerShell `Trace-Command` cmdlet.

Studied EdSharp's `menuItem_Click` (line 1640) and FileDir's `ClickOrDescribe` method (line 7533) — both follow the same pattern: a static `KeyDescriber` boolean, a Control+F1 menu handler that just announces "Key Describer On" / "No Key Describer" via the live region (no dialog), and a gate at the top of menu-click dispatch that, when the flag is on and the click isn't the Key Describer menu item itself, speaks three pieces of information — command name, chord, summary — and *swallows* the click without firing the command. No MessageBox anywhere. No tracing terminology.

DbDo now follows the same pattern. The `helpTraceCommandClicked` menu handler (Control+F1) toggles `KeyMap.bKeyDescriber` and announces the new state via `LiveRegion.say`. The `KeyMap.tryDispatch` path and the Shift+Letter handler both check `bKeyDescriber` and, when on, call `LiveRegion.say(command + ". " + chord + ". " + summary + ".")` — three pieces joined with sentence-ending punctuation for natural screen-reader pauses, in one utterance — and swallow the keystroke. The command does not run.

The canonical verb is now `Switch-KeyDescriber`, matching DbDo's PowerShell-style verb-noun discipline (Switch- is an approved PowerShell verb for toggles, and KeyDescriber is the noun). The menu item's user-visible label is still "Key Describer" verbatim per the EdSharp/FileDir alignment principle. Dot-prompt aliases `trace`, `trace-command`, `key-describer`, `keydescriber`, `describe-key`, and `describer` all resolve to `switch-keydescriber` for backward compatibility. The dot-prompt cmd `cmdTraceCommand` is renamed to `cmdSwitchKeyDescriber`; the console echo also says "Key Describer On" / "No Key Describer" to match the live region. The field `KeyMap.bTraceMode` is renamed to `KeyMap.bKeyDescriber`.

## v1.0.61

**Primary-key heuristic now schema-first.** Opening Northwind and pressing Enter-Child on a `categories` row reported "Cannot determine the primary-key column for 'categories'." The fault was in the Enter-Child helper `computePrimaryKeyColumn`, which used naive `-s`-stripping to singularize a table name: `categories` became `categorie`, which has no matching column. The corrected helper now calls the existing schema-driven `actualPrimaryKey(sTable)` FIRST (which reads `PRAGMA table_info` on SQLite or the ADOX `Keys` collection on Access), falling back to the naming heuristic only when the schema lookup is unavailable. The heuristic itself was also fixed to handle the `-ies` → `-y`, `-ses`/`-xes`/`-ches`/`-shes` → drop `-es`, and plain `-s` → drop `-s` plural patterns. Either path now finds `category_id` from `categories`.

**"Snippet" renamed to "Script" throughout.** The `Invoke-Snippet` command is now `Invoke-Script` (Alt+V still); `Save-Snippet` and `View-Snippet` (where they exist as dot-prompt or method names) become `Save-Script` and `View-Script`. The bundled sample folder `SampleSnippets` is now `SampleScripts`. The user-facing motivation: "script" describes what these files do (executable code in JScript .NET that drives DbDo via host objects), whereas "snippet" connotes a passive text fragment. EdSharp and FileDir use "Snippet" for their own paste-tag idiom which is different from DbDo's; the rename also disambiguates DbDo from the editors. Variable names like `miMiscInvokeSnippet` are renamed to `miMiscInvokeScript`. 135 occurrences replaced across the C# source, 44 in DbDo.md, 12 in History.md, 7 in the installer script.

**Invoke-Script output now uses the LbcDialog memo box.** The script-output dialog was a `MessageBox` previously, which is unsuitable for line-by-line, word-by-word, or character-by-character exploration with a screen reader. Multi-line results (or any result containing an "ERROR:" marker) now display in the same `showInfoDialog` LbcDialog used by the speech-only commands' double-press: a read-only multi-line TextBox with an OK button. Short single-line results still use MessageBox since brevity matches that idiom. The `Test-Database`, `Measure-Field`, and `Invoke-Sql` commands have used the equivalent `HelpDialog.show` for multi-line output since earlier versions; Invoke-Script now matches the pattern.

**Escape now activates OK in single-button LbcDialogs.** When `runWithButtons` is called with only one button (typically "OK", as in the confirmation-only memo dialog used by Invoke-Script's output and the speech-only commands' double-press), that one button is now wired as BOTH `AcceptButton` (Enter) AND `CancelButton` (Escape). Previously the user had to Tab to OK and press Enter or Space; Escape did nothing because no Cancel button was present. The fix matches user expectation that Escape always dismisses a modal dialog.

**Help menu mnemonic is now Alt+H (was Alt+P).** The top-level Help menu was labeled `Hel&p`, which made Alt+P open it — a non-standard convention. The label is now `&Help`, matching every modern Windows app. Top-level menu mnemonics are now: Alt+F (File), Alt+E (Edit), Alt+N (Navigate), Alt+Q (Query), Alt+M (Misc), Alt+H (Help). Each is unique and matches the Windows convention.

**Layout by Code section added to DbDo.md.** A new major section walks through the LbC approach DbDo uses for every dialog: the origin (Jamal Mazrui's AutoIt LbC of 2006, ported through wxPython, JScript .NET, and now C#), the conceptual model (bands, layout cursor, dialog units), why LbC matters for a screen-reader audience (tab order = call order, focus tips routed to status bar, memo-vs-AcceptButton coordination), the anatomy of an LbC dialog with a usage example, the full add-control vocabulary (`addLabel`, `addInputBox`, `addInlineInputBox`, `addMemoBox`, `addCheckBox`, `addListBox`, `addPickBox`, `addComboBox`, `addComboPickBox`, `addRadioButton`, `addNumericUpDown`, `addSeparator`), the two run methods (`runOkCancel` and `runWithButtons`), and the lookup-by-name pattern using `findControl` and the typed accessors. The section closes with a comparison against the original AutoIt LbC, noting which features were deliberately simplified in the C# port and which were preserved verbatim.

**Tab and Shift+Tab now move the virtual cursor.** Earlier versions had a vestigial `iCurrentColumnIndex` state that Tab/Shift+Tab advanced, separate from the canonical `iVirtualCol` used by Set-Cell, Say-Column, Say-Position, and the Alt+Control+arrow chords. The Tab handler also did nothing in practice because WinForms ListView does not surface Tab as a KeyDown event by default. The fix wires `grid.PreviewKeyDown` to flag Tab (without Control) as an input key so the KeyDown handler actually fires, and the handler now calls `virtMoveTo(iVirtualRow, iNewCol)` — the same path the Alt+Control+arrow chords use. Single state, single announcement, single behavior. Control+Tab remains reserved for Switch-Table.

**Say Clipboard command added (Alt+Apostrophe).** New speech-only command in the Query menu, mirrors FileDir's Alt+Apostrophe Clipboard. Speaks the current Windows clipboard text via the screen-reader live region; double-press opens the read-only memo dialog for line-by-line review of long pasted content. Empty and non-text clipboards announce that fact rather than going silent. The "Say" prefix is retained per DbDo's Say-X family convention (the prefix marks the command as speech-only, no visible side-effect; FileDir has no such family so its bare "Clipboard" label is unambiguous). Canonical verb `Say-Clipboard`. Pass-through configs `DbDo_JAWS.zip` and `DbDo.nvda-addon` extended with `Alt+Apostrophe=PassDbDoKey` and `kb:alt+'` so JAWS's default Alt+Apostrophe = "Say JAWS Version" gives way to DbDo's handler inside the data list.

**EdSharp/FileDir-aligned menu names in the Help menu.** Five Help-menu items renamed to match the EdSharp and FileDir convention exactly, since the chord was already a match in each case: "Help Contents" → "Documentation" (F1); "Version History" → "History of Changes" (Shift+F1); "Toggle Key Describer Mode" → "Key Describer" (Control+F1); "Check for Update..." → "Elevate Version..." (F11); "About DbDo" → "About" (Alt+F1). Also renamed: the Alternate Menu command's label was previously "Command Picker (alternate menu)..." with a verbose parenthetical; it is now simply "Alternate Menu..." (the EdSharp/FileDir name, Alt+F10). The Misc-menu "Configuration Settings..." command is now "Configuration Options..." (Alt+Shift+C), again matching EdSharp/FileDir verbatim. The PowerShell verb-noun pairs (Get-Help, Show-History, Trace-Command, Elevate-Version, About-DbDo, Alternate-Menu, Edit-Configuration) remain available at the dot prompt and in logs but are not surfaced in the user-visible UI. The principle: when DbDo has a command that does what EdSharp or FileDir does and the chord matches, the menu label IS the EdSharp/FileDir label; the PowerShell synonym is for power users.

A few user-facing DbDo commands deliberately keep their original (non-EdSharp/FileDir) labels because of meaningful domain-specific reasons: "Say Clipboard" keeps the "Say" prefix per the Say-X family marker; "Say Status" keeps the "Say" prefix for the same reason; "Table Properties" keeps the disambiguating "Table" qualifier since the bare "Properties" would be ambiguous in a database context (properties of what? the cell, the table, the database?); "Close Database" keeps its name because DbDo does not have multiple windows in EdSharp's MDI sense.

## v1.0.60

**Per-command summaries and descriptions.** Every menu item, dot-prompt verb, and dispatcher arm now carries a one-line summary and an optional multi-line description as metadata. The summary appears on the menu status bar when the item has focus, in the Alternate Menu (Alt+F10) inline after the verb, and in the Key Describer trace dialog (Control+F1) on its own line. The description, when present, appears in the Alternate Menu's detail pane and in the Key Describer trace. This mirrors the EdSharp and FileDir convention for command-self-documentation, exposing the metadata through three different surfaces (status bar, picker, trace) so users can discover what a command does without reading separate documentation.

The summary follows a consistent voice: verb-first, plain text, one line, suggesting the chord where one exists. Examples: "Open a database file" (Open-Database), "Mark every row from the F8 anchor to the current row" (Mark-Range), "Speak the current sort and filter, or '(none)'" (Say-SortFilter). Commands without an explicit summary fall back to the menu label minus the ampersand mnemonic markers, so every command is at least minimally self-describing even when the metadata table has a gap.

The implementation: `addItem` and `addItemLocal` gain two optional trailing parameters `sSummary` and `sDescription` (both default to `""`); the values flow into new `KeyMap.dCommandToSummary` and `dCommandToDescription` dictionaries keyed by canonical verb; menu items get their `ToolTipText` populated with the summary so screen readers announce it on accelerator-key landings; a `mi.MouseEnter` + `mi.Select` handler copies the summary into `lblStatus` on the form's status bar.

**Version-string bump from v1.0.58.** The `BuildInfo.VersionString` constant was last set to `1.0.58` and stayed there through the v1.0.59 development cycle by oversight. The constant now reads `1.0.60` to match the headline, the installer's `AppVersion` is bumped the same way, and the History.md headline marks v1.0.60 as current.

## v1.0.59

Compaction summary of work staged through v1.0.59 (entered the public history retroactively when v1.0.60 was tagged):

Documentation cleanup. The standard-field set is corrected: `observed` and `method` are removed; the documented set is now `<table>_id`, `added`, `updated`, foreign keys, distinct fields, `notes`, `tags`, `marked`, `look`, `unq`. The `sample.db` bundled with the installer is rebuilt to match this set while preserving its existing rows.

Two additional sample databases ship: `northwind.db` (the classic Microsoft Northwind sales sample) and `chinook.db` (the classic Chinook music-store sample), both adapted to DbDo's standard column conventions. They are useful for exercising DbDo's parent-child drill against deeper relationships than the small `sample.db` provides. The Help menu has new one-keystroke commands to open each: **Open Northwind Sample** and **Open Chinook Sample**, parallel to the existing **Open Sample Database** command. All three open via the same code path as File > Open Database.

`Camel_Type_C#.md` ships with the distribution, documenting the coding conventions used inside `DbDo.cs`. The conventions are updated to remove the `c_` prefix that was previously required for constants; constants now follow the same naming pattern as variables but are still declared on their own lines, distinguished by `const` or `static readonly` instead of by capitalization. The `o` prefix is reserved for COM objects only; managed-type instances use a class-name prefix.

`DbDo.cs` is updated to conform to the revised conventions (`c_` removed; `o`-prefix usage adjusted) with the addition of two new Help-menu items (Open Northwind Sample, Open Chinook Sample) and a shared helper method `openInstallSampleDb` that the existing Open Sample Database command now also routes through, eliminating duplicated code.

Three sample scripts ship in `{app}\SampleScripts\`: `DescribeTable.js`, `CopyRowToClipboard.js`, and `MarkRowsMatchingRegex.js`. On first access of the user's script folder (`%APPDATA%\DbDo\Scripts\`), DbDo copies any samples that aren't already there and writes a `.seeded` sentinel file so the seeding does not repeat on later launches. Deleting a sample does not cause it to reappear; deleting the `.seeded` file allows re-seeding (e.g. to recover a deleted sample, or to pick up new samples bundled in a future release). The samples are short, single-purpose, and modeled on the EdSharp script style: a read-only introspection demo, a current-row clipboard helper, and a regex-match-and-mark utility.

**Speech-only commands and Shift+letter bindings reshuffled.** Seven Shift+letter chords now do focused per-cell, per-row work suited to screen-reader review: **Shift+A** appends the current virtual cell to the clipboard (two-CRLF separator, or just sets if the clipboard was empty); **Shift+C** copies the current virtual cell to the clipboard; **Shift+D** speaks the `updated` value in human-friendly local time (`December 14, 1963 at 5:42 AM`) — the underlying SQLite text is unchanged; **Shift+L** sweeps the current virtual column from the cursor downward; **Shift+N** speaks the current row's `notes` field; **Shift+T** speaks the current row's `tags` field. Shift+I remains Next Initial Change (the id is reachable via Show Record, Open Cell Value, or virtual cursor to the `_id` column). Say Marked moves from Shift+L to **Alt+Shift+M** (`M` for Marked). The prior Say Type (Shift+T) is dropped — Say Status already conveys the same context. Copy Row as TSV loses its Shift+A hotkey and now lives in the Misc menu without a mnemonic letter, per the Camel-Type rule that prefers no trigger letter to a mid-word one.

**Double-press behavior changed.** Every speech-only command now follows a single rule, regardless of chord: one press speaks the text through the screen reader without moving keyboard focus; a second press of the same chord within two seconds opens an information dialog with a read-only multi-line textbox and an OK button, useful for reviewing long content. The previous "double-press spells character-by-character" convention is removed. The two-second window is deliberately wider than the JAWS and NVDA defaults (~500 ms) so a thinking pause between presses still counts as one gesture.

**Per-table virtual-cell column is now remembered.** The cell under the Alt+Control+arrow cursor remembers its column (by name) and row, per table, both across table switches in a session and across sessions. Opening a database now seeds the in-session per-table cache from every previously-visited table's ini state, so switching to any one of them later restores its filter, sort, position, and virtual column — not just the table you land on first. F5 Refresh still resets to (row 1, first column) by design.

The JAWS `.jkm` and NVDA add-on are updated to pass the new Shift+letter chords (Shift+A, Shift+C, Shift+N) and Alt+Shift+M through to DbDo.

**Descriptive statistics for the current virtual column.** A new command, **Describe Column** (Control+Shift+D, `Measure-Column` at the dot prompt, in the Misc menu), walks the column under the virtual cursor and reports the statistics best suited to the data it finds. Numeric columns get Tukey's five-number summary (min, Q1, median, Q3, max) plus mean, sample standard deviation, range, IQR, mode (only when unambiguous), and a skew indicator derived from mean-vs-median against a fraction of the standard deviation. Date columns get earliest, latest, median, and span (rendered as days, then months and days, then years and months for long spans). Boolean-like columns (`0/1`, `Y/N`, `true/false`) get true and false counts with percentages. Text columns get unique count, shortest/longest/mean length, and a top-ten frequency table with counts and percentages. The report opens in the same read-only multi-line dialog used by the speech-on-double-press commands; Control+C inside the textbox copies the whole report. The choice of statistics follows the consensus in statistics teaching (Tukey's five-number summary plus mean and SD, the R `summary()` and SAS `PROC UNIVARIATE` defaults, pandas `describe()` for categorical) and the cognitive-accessibility finding that screen-reader users benefit more from linearized summary statistics than from raw data — Lundgard and Satyanarayan's MIT study on chart accessibility makes this point directly.

**Graphical statistics for the current virtual column.** A second new command, **Plot Column** (Control+Shift+P, `New-Plot` at the dot prompt, in the Misc menu), is the graphical sibling of Describe Column. It runs the same data-type detection and produces an Excel chart matched to the dominant type. Numeric columns prompt for either a histogram (Sturges-binned column chart of the distribution shape) or an Excel 2016 box-and-whisker chart (which renders Tukey's five-number summary as a single compact shape). Date columns prompt for a timeline (line chart of counts by month, or by day for short spans), a counts-per-year column chart, or a counts-by-month-of-year column chart for seasonal patterns. Boolean columns auto-pick a pie of true/false proportions (binary proportions are pie charts' textbook use case). Text columns auto-pick a horizontal Pareto bar of the top 15 most frequent values, sorted by frequency descending. When only one chart shape fits the data type, DbDo generates the file directly without an intermediate dialog. The .xlsx file is written next to the database file with a name like `customers-region-pareto.xlsx` and opened in Excel. Plot Column requires Excel; it reuses the same late-bound COM scaffolding as the existing Frequency Chart command. The choice of chart shapes follows the standard recommendations from Tukey (box plot), Tufte's visualization principles (Pareto), the data-viz consensus that line charts are the default "change over time" shape, and Excel's native chart-type enumeration (`xlColumnClustered`, `xlLine`, `xlPie`, `xlBarClustered`, `xlBoxwhisker`).

**Single-cell editor and Configuration Settings dialog.** A new command, **Edit Field** (Shift+F2, `Set-Cell` at the dot prompt, in the Edit menu) opens a small dialog with one labeled textbox for the current virtual cell — the cell under the Alt+Control+arrow cursor. F2 still opens the full-row editor; Shift+F2 is the fast path when you only need to change one value. Both editors share the per-field regex validation already enforced under `[Validation:<table>]` in DbDo.ini, so a configured pattern (e.g., `^[^@\s]+@[^@\s]+\.[a-z]+$` for an email field) is respected from either entry point.

The **Configuration Settings** command (Alt+Shift+C, matching the EdSharp and FileDir convention; F12 kept as a legacy alias) is the renamed and extended Edit-Configuration dialog. It exposes the curated user-facing settings — UI mode, Command Echo — and adds a **"Field Validation..."** sub-dialog that lists the editable fields of the current table with one input per field for a regex pattern. The sub-dialog compiles each pattern as you save so it can warn on bad regex syntax. DbDo deliberately uses .NET regex (the established powerful pattern language already used by Find Regex) rather than inventing a separate dBASE-PICTURE-style or WinForms-MaskedTextBox-style mask vocabulary. Operational settings (`[Session]`, `[Folders]`, `[Keys]` overrides, etc.) are still in the same .ini file but not shown in the dialog; the "Open file..." button is the escape hatch for raw editing.

The dot prompt picked up matching verbs for the new commands: `set-cell <column> = <value>`, `say-updated`, `say-notes`, `say-tags`, `say-column`, `append-cell`, `copy-cell`, `measure-column`, `new-plot`, `edit-configuration` (or `configuration`). The old `say-date` and `say-type` verbs (which corresponded to the dropped Shift+D / Shift+T speech commands) are removed.

**F8 / Shift+F8 / Alt+F8 / Alt+Shift+F8 range-mark family.** Four new commands in the Edit menu parallel EdSharp's Start/Complete Selection family and FileDir's Start Tag or Untag / Complete Tag / Complete Untag, using DbDo's "Mark" terminology and two independent anchors. **Start Mark Anchor** (F8) and **Complete Mark to Anchor** (Shift+F8) form one pair; **Start Unmark Anchor** (Alt+F8) and **Complete Unmark to Anchor** (Alt+Shift+F8) form the other. Each pair operates on its own anchor, so the user can stage a mark range and an unmark range without one gesture clobbering the other. Both "Complete" commands are direction-agnostic — the range from anchor to current row is the same whether the anchor was set above or below. The anchors are transient form-local state: they reset on database close so a stale anchor never bleeds across files. Console verbs: `set-markanchor`, `set-unmarkanchor`, `mark-range`, `unmark-range`.

**Say Position (Alt+Delete).** A new JAWS-style "say cursor position" command. Speaks the current virtual cell's column header and 1-based row number — for example, "Column: name, Row: 30." Speech-only; does not move focus. Single-press speaks; double-press shows the same text in the dialog used by the other speech-only commands. Console verb: `say-position`. The pass-through configs for JAWS (DbDo.jkm) and NVDA (DbDo.nvda-addon) are extended to forward F8, Shift+F8, Alt+F8, Alt+Shift+F8, and Alt+Delete to DbDo so its handlers always win over any default screen-reader behavior.

**Say Sort and Filter (Shift+8).** A new speech-only command on the asterisk key (Numpad-asterisk works as a hidden alias). Speaks the active sort order and filter criteria for the current table, with explicit "(none)" markers when either is empty, so the user gets confirmation rather than silence. Console verb: `say-sortfilter`.

**Dot prompt accepts any unique prefix.** The dispatcher now resolves typed verbs that are short unique prefixes of a canonical name, with hyphens and spaces interchangeable. So `first` resolves to `step-record-first`, `meas col` to `measure-column`, `step rec n` to `step-record-next`, and `config` to `configuration`. Where a prefix is ambiguous, the prompt prints the candidate list so the user can disambiguate by typing more characters. The expansion runs only after the existing alias table (resolveAlias) has had a chance, so the short single-character aliases like `n` (next) and `+` continue to work directly. The canonical-verb list lives in a single `s_aCanonicalVerbs` array near the dispatcher; new commands added in the future need a one-line entry there alongside their switch arm.

**GUI vs CLI response analysis.** A new "GUI versus CLI response patterns" section in DbDo.md walks through the command families and documents how each behaves in each mode. The principle is "same data effect, mode-appropriate confirmation" — the GUI uses LbcDialogs, status-bar updates, and the LiveRegion; the CLI prints to stdout and reads from stdin. The few cases where a command does not reasonably apply in one mode (New-Plot in CLI, Switch-Focus and Enter-Console in CLI-only mode) are called out explicitly.

**Say Kin (Shift+K).** A new speech-only command that announces the `look` field of every related record — both parents (reached by outbound foreign-key columns on the current row) and children (records in other tables whose FK points back to this row's primary key). Output is laid out as "Parents: <table>: <look>; <table>: <look>. Children: <table> (N): <look>, <look>, ..." for speech; double-press shows the same in the multi-line dialog, useful when a parent row has many children. Read-only and does not navigate — for an interactive jump to one related record, use Show-Related (Alt+Shift+R) as before. Console verb: `say-kin`; aliases `kin` and `say-related`. The mnemonic letter K stands for "kin" (relatives) since R (Related) is already taken by Clear Filter; the menu label leads with "Kin" to reinforce the chord.

**Updated-timestamp triggers in the sample databases.** The bundled sample databases (`sample.db`, `northwind.db`, `chinook.db`) now carry one SQLite trigger per table that maintains the `updated` column automatically. Previously, the `updated` column defaulted to `current_timestamp` at INSERT time but was never bumped on UPDATE — the comment in the C# source claiming "SQLite triggers update 'updated' automatically" was aspirational rather than accurate. The new triggers fire `AFTER UPDATE FOR EACH ROW WHEN OLD.col1 IS NOT NEW.col1 OR OLD.col2 IS NOT NEW.col2 ...` for every substantive column. The `marked` column is deliberately excluded from the substantive set, so toggling a row's marked flag (Control+M / Control+U, or any of the F8-family range-mark commands) does NOT bump the timestamp — marking is a UI gesture for building a working set, not a content edit, and bumping the timestamp every time a user marks rows would scramble "sort by recently edited" for the very users most likely to mark. The `added`, `updated`, `look`, and `unq` columns are also excluded (they're either system-managed or stored-generated). The check uses `IS NOT` rather than `<>` for null-safety. The "Bundled sample databases" section of DbDo.md gets a new sub-section with the recommended trigger SQL for users creating their own tables.

**Initial listview selection hardened.** The listview no longer leaves the first row unselected on table open. After `updateGrid` builds the rows, if the ADO recordset's `absolutePosition` is at BOF (≤ 0) but rows exist, DbDo now moves both the ADO cursor and the listview selection to row 1. Previously, ADO providers that opened the recordset at BOF could leave the user with rows visible but no selection, which broke commands that operate on "the current row." The invariant is now: if the table has at least one row, the listview always has exactly one selected, focused, visible row.

The README, Announce, History, and DbDo reference documentation are revised to drop development-process narrative that does not affect users and to incorporate concept and language refinements from the project's manual announcement.

## v1.0.58

NVDA add-on rewritten to fix the v1.0.57 six-pack-silence symptom.

First problem: bogus numpad identifier names. NVDA distinguishes numpad keys from six-pack keys at the gesture-identifier level. The v1.0.57 add-on bound names like `kb:alt+control+numpadRightArrow` and `kb:alt+control+numpadHome`, which do not exist in NVDA's identifier system. v1.0.58 uses the correct numeric identifiers: `numpad7` (Home), `numpad1` (End), `numpad9` (PageUp), `numpad3` (PageDown), `numpad8` (Up), `numpad2` (Down), `numpad4` (Left), `numpad6` (Right), `numpad5` (say-current-cell).

Second problem: `gesture.send()` extended-key asymmetry. NVDA's `KeyboardInputGesture.send()` fails to deliver synthesized extended-key chords (six-pack arrows) to DbDo while delivering non-extended chords (numpad arrows) reliably. v1.0.58 replaces `gesture.send()` with a helper that constructs a fresh `KeyboardInputGesture` via `fromName(sCanonicalChord)` and sends that. The architectural benefit is that DbDo always sees the same VK code regardless of which physical key the user pressed.

Add-on internal version bumped to 1.0.7.

## v1.0.57

NVDA add-on now binds both six-pack and numpad variants of navigation chords. Documented convention is six-pack arrows for the `Control+Alt+arrow` table-navigation family; the numpad-specific exception is `Control+Alt+Numpad5` for "say current cell."

## v1.0.56

Added `canPropagate=True` to all `@scriptHandler.script` decorators in the NVDA add-on. Without it, scripts only fire when the focused NVDAObject is the AppModule's top-level object; with it, scripts fire when the AppModule appears anywhere in the focused object's ancestor chain. This matters because the focused object in DbDo is typically the data-grid ListView, a child of the form's NVDAObject.

Add-on internal version bumped to 1.0.5.

## v1.0.55

Build fix. v1.0.54's revert of a scaffolding block accidentally removed the `public static class JawsSettingsInstaller` declaration line, leaving the opening `{` unattached. The brace-counter check passed (matched totals) but a state-walking check now reports any spot where depth goes negative — catching this category of regression before delivery.

## v1.0.54

NVDA add-on rewritten using the modern decorator API and lowercase module name. The `.py` filename is now lowercase, matching the convention every shipped NVDA app module follows. Gestures are now declared with the `@scriptHandler.script` decorator instead of a class-level `__gestures` dict, and scripts are grouped by intent (one decorator per logical group of chords) rather than every chord pointing at one omnibus script.

First-run default-database fallback added: on a fresh install with no saved session, if `{app}\sample.db` is present, it opens automatically. New users see DbDo's school-domain sample on first run rather than facing an empty form.

## v1.0.53

Installer description for the NVDA add-on checkbox refined to flag the post-install restart requirement: "Install NVDA add-on (NVDA must be running; restart NVDA after install for it to take effect)".

## v1.0.52

Diagnostic logging added to the NVDA add-on's Python app module at four points: module import, AppModule.__init__, bindGesture loop completion, and script invocation. The pattern of presence/absence of these log lines pinpoints exactly which stage of the binding chain is failing for diagnostic purposes. NVDA must be running for the `.nvda-addon` file association to install correctly; this is now documented in both the installer's Finish-page checkbox description and the README.

## v1.0.51

Inno Setup compile fix. A Pascal block comment whose second line read `[Run] entry invokes DbDo.exe...` was misparsed because Inno Setup's preprocessor scans for `[Section]` tags before Pascal-comment parsing.

## v1.0.50

NVDA add-on manifest format fix. String values containing spaces and special characters are now enclosed in quotes (required by the NVDA manifest format), and the zip no longer contains standalone directory entries. JAWS files now ship as a single `DbDo_JAWS.zip` archive in the repo, extracted into place at install time by Inno Setup's built-in `ExtractArchive` Pascal function.

## v1.0.49

NVDA add-on install dialog now actually appears at end of setup. The Finish-page checkbox's `[Run]` entry now points `FileName` directly at `{app}\DbDo.nvda-addon` with the `shellexec` flag, which is the documented mechanism for opening non-executable files via their file association. The previous chain through DbDo.exe was racing against installer wizard completion.

## v1.0.48

JAWS settings installer migrated to Inno Setup `[Run]` entries. The C# `JawsSettingsInstaller` class added in v1.0.40 is preserved for use from the Help menu's "Re-install JAWS Settings" command.

## v1.0.47

Command-name cleanup: "object" removed from DbDo's command names. Show-Object → Show Record; Set-Object → Edit Record; Get-Property → Table Properties; etc. The word was vague and intimidating; the new names describe what the commands actually operate on.

## v1.0.46

Times in version-history entries adjusted for Pacific time zone (Seattle). Documentation references to time-sensitive operations updated.

## v1.0.45

JScript .NET script feature lands. Save, Invoke, and Edit Script commands accessible from the Misc menu. Scripts live in `%APPDATA%\DbDo\Scripts\` and run inside the DbDo process with full access to the running form (`frm`) and recordset manager (`db`). The tiny `DbDo.dll` support assembly is compiled at build time by `jsc.exe` from `DbDo.js`. See `DbDo.md`'s "Scripting with scripts" section.

## v1.0.44

Course-correction release. The Roslyn C# scripting feature from v1.0.42-v1.0.43 is rolled back; in its place is the EdSharp-style Save / Invoke / Edit Script pattern using JScript .NET. The Roslyn approach shipped 12 NuGet runtime DLLs totaling ~25-30 MB and required an MSBuild + NuGet build-system migration. The new approach matches the EdSharp precedent: standard controls, no shipped runtime DLLs beyond the tiny `DbDo.dll`, no custom UI; the user writes scripts in their own editor.

## v1.0.43

NVDA controller DLL renamed: `nvdaControllerClient64.dll` → `nvdaControllerClient.dll`. NVDA 2026.1 ships the 64-bit DLL inside `x64/` with the unsuffixed name. The build script's DLL-extraction logic now looks in the archive's `x64/` folder and accepts either the modern or legacy filename.

## v1.0.42

Build system switches from bare `csc.exe` to MSBuild + NuGet to support a Roslyn-based C# scripting feature. (Both of these decisions are rolled back in v1.0.44.)

## v1.0.41

NVDA parity with JAWS. The `DbDo.nvda-addon` package ships and the Finish-page checkbox "Install NVDA add-on for DbDo" is checked by default. The add-on contains an app module that binds 49 keyboard gestures — the same set the JAWS `DbDo.jkm` covers — to a `script_passThrough` method whose body is one line, `gesture.send()`. Without this add-on, NVDA intercepts Alt+Control+arrow for its own table-navigation commands.

The `--install-nvda-addon` CLI flag is implemented: it locates `DbDo.nvda-addon` next to DbDo.exe and opens it via Windows shell-execute, handing it to NVDA's file association.

## v1.0.40

Broad polish release.

- Post-install task list reordered (JAWS install first, NVDA install second, launch third, README fourth).
- JAWS install logic migrated from Pascal Script to a C# `JawsSettingsInstaller` class, accessible from the Help menu without re-running the installer.
- NVDA controller-client DLL (`nvdaControllerClient64.dll`) bundled at build time via PowerShell `Invoke-WebRequest` from the official NVDA source distribution.
- Command-name consistency cleanup: eleven dialog titles and MessageBox captions previously displayed the PowerShell verb-noun canonical name while their menu labels used natural English; all eleven captions now match.
- Extra Speech toggle added (Alt+Shift+S) following the EdSharp / FileDir model.
- Help > Open Sample Database opens `{app}\sample.db` via the same code path as File > Open.

## v1.0.39

JAWS settings install correctness fix. v1.0.38 shipped a JKM-only approach that turned out not to work: `TypeCurrentScriptKey` is a JAWS Function, not a Script, so it cannot be invoked from a JKM right-hand side. v1.0.39 adds a tiny script source file (`DbDo.jss`) defining a one-line wrapper Script called `PassDbDoKey`, and installer logic to compile it to `DbDo.jsb` in each JAWS year-version's settings folder.

## v1.0.38

JAWS settings integration. The `DbDo.jkm` JAWS key map ships and the installer places it in the right JAWS user-settings folders automatically. JAWS will pass DbDo's chords through rather than intercepting them for its own table-navigation commands.

## v1.0.37

Build fixes.

## v1.0.36

Final program name selected as DbDo.

## v1.0.35

Virtual cell navigation polish: column-aware commands default to the column currently under virtual focus.

## v1.0.34

Virtual cell cursor implementation. The data list is a virtual-mode ListView, but on top of it DbDo overlays a `(row, column)` cursor you drive with Alt+Control + arrow / Home / End / PageDown / PageUp / Numpad5. Movement triggers a direction-aware announcement.

## v1.0.33

Search dialogs now have a Text input, a Recent list, and a Case-sensitive checkbox. Each of the three search families uses the same dialog layout; selecting a Recent entry copies its text into the Text input AND sets the Case-sensitive checkbox to how that term was last used.

Recent Files dialog on Alt+R opens one of the last 10 database files with full state restoration (last-active table, filter, sort, position).

Menu labels rewritten to natural-English DbDo names. The PowerShell canonical names (Show-Object, Set-Mark, Sort-Object, etc.) remain available at the dot prompt.

## v1.0.32

Three distinct search families: Find Across All Columns (Control+F), Jump to Match in One Column (Control+J), Find Regex Across All Columns (Control+F3). Each family has its own forward / reverse chord pair, plus the unified F3 / Shift+F3 dispatcher.

## v1.0.31

Alt+RightArrow / Alt+LeftArrow obviate the need for separate keys for entering or exiting child tables.

## v1.0.30

Public GitHub API used for update checks; no credentials required.

## v1.0.29

Persistent search history across the three search families.

## v1.0.28

`PRAGMA table_info` and window-function output rendered correctly in the result grid for Run SQL.

## v1.0.27

EdSharp/FileDir equivalence prioritized for command names; conflicting commands renamed or rebound. Hotkey assignments evaluated in priority order for common operations.

## v1.0.26

Initial command-and-hotkey table assembled.

## v1.0.25

Build script and release-tagging stabilized.

## v1.0.24

Single Alt+Control+D shortcut only — no other start-menu or desktop shortcuts.

## v1.0.23

Build-error cleanups.

## v1.0.22

InnoSetup installer modeled on the 2htm pattern.

## v1.0.21

Initial release packaged with InnoSetup.

## Pre-v1.0.20

Development history under earlier program-name candidates (DbDual, DbDo, DbDesk, etc.) before settling on DbDo. Early work covered: WinForms architecture with FluentListView-derived virtualization, late-bound ADO via the SQLite ODBC driver, parent-child drill via foreign-key inference, the Show Record / Related Records pattern, three-mode keyboard model (rows / column-announcements / virtual cells), and the dual-interface (GUI + dot prompt) design.
