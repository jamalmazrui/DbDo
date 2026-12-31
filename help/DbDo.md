# DbDo User Guide

DbDo is a relational database manager built from the ground up for people who work by keyboard and screen reader. It opens SQLite, Access, Excel, dBASE, and delimited-text files, presents their tables as ordinary Windows lists you can navigate cell by cell, and lets you query, edit, relate, analyze, and report on the data without ever needing a mouse or a glance at the screen.

**Mission and goals.** DbDo's mission is to make keeping, finding and sharing records as quick by keyboard and screen reader as by mouse and sight. Its goals: open the files people already have; give every command a memorable key named for a word in it; teach with real data, in templates and spoken tutorials; and let one database file carry its own searches, reports and scripts, so it is the whole package to share.

This guide is organized concepts first. The opening part explains the handful of ideas that everything else rests on: how windows are arranged, what the data list is, the difference between the grid you navigate and the physical table underneath it, how fields are categorized, and the keyboard patterns that recur throughout the program. Once those are clear, the later parts cover working with data, producing output, importing and exporting, SQL and scripting, a full command reference, topics in depth, and, last, notes for building DbDo from source. If you are new to DbDo, read Part 1 in order. If you are returning for a specific answer, jump to the reference tables near the end.

---

## Part 1 — Key concepts

### What DbDo is

DbDo is a single desktop application that presents **two interfaces over one live connection** to whatever database you open:

- A **graphical interface** of standard Windows menus and lists, driven entirely from the keyboard, where each open table appears in its own window.
- A **dot prompt**, a dBASE-style console where you type commands and short SQL directly, for people who prefer a command line or want to script.

Both interfaces talk to the same open database at the same time, so a change made in one is immediately visible in the other. You can spend all your time in the menus, all your time at the prompt, or move freely between them.

DbDo does not invent its own storage format. It reads and writes real files in their native formats — a SQLite `.db`, an Access `.mdb`/`.accdb`, an Excel workbook, a dBASE `.dbf`, a `.csv` — through the appropriate database driver. Its value is the *interface*, not the container.

### Windows: the multiple-document model

DbDo uses a **multiple-document interface (MDI)**. There is one application frame, and inside it each open recordset — normally a table, sometimes a view or a query result — lives in **its own child window**. Opening a second table does not replace the first; it opens alongside it, and you move between them with window commands.

This matters for a screen-reader user because it keeps each table's state — its position, its filter, its sort, its selected columns — self-contained and announced per window. When you switch windows you switch whole working contexts.

The window commands live on the **File menu**, just before Exit DbDo. DbDo has no Window menu, so Alt+W is free to read the grid wide (see "Reading the grid aloud: wide, lean and yield", below):

- **Current Windows** (F4) lists every open window, each with its records and the columns it shows, such as "articles, 51 records (title, writer, issue)"; pick one to jump to it.
- **Next Window** (Control+Tab) and **Previous Window** (Control+Shift+Tab) cycle through them.
- **Go Back** (Alt+LeftArrow) returns to the window you were in before, and **Go Forward** (Alt+RightArrow) undoes a Go Back, as in a web browser and in every Homer program with windows. A window counts as a visit once it has stayed in front for a moment, and a window closed since your visit is stepped over.
- **Say Windows Open** (Shift+F4) speaks how many windows are open and their titles.
- **Close Window** (Control+F4) closes the current one; **Close All but Current Window** (Control+Shift+F4) leaves only the active one. Closing the last window exits DbDo, because the menu bar lives in the window.

**Open Table** (Control+T, T for Table) opens a table in a *new window*, so you can keep several on screen. **Open View** (Control+Shift+T) does the same for a view, a read-only table the database computes. Each item gives the table's name, how many records it has, and the columns its window will show, such as "articles, 51 records (title, writer, issue)". A table already open in a window is still listed; choosing it goes to that window. Control+T only opens; Control+Tab and Control+Shift+Tab move among the windows, and Control+F4 closes one you no longer want. O is for a database: **Open Database** (Control+O) opens a file, and **Open Template Database** (Control+Shift+O), a variation of Open, opens one of the databases that come with DbDo.

### The data list

Inside each window the records are shown in a **data list** — a standard Windows list control with a row per record and a column per field. This is the surface you spend most of your time on. Your screen reader reads it the way it reads any Windows list: arrow down to the next row, and the row's contents are announced.

The list is **single-select**: exactly one row is current at a time, and that row is the database cursor's current record (see below). DbDo deliberately does not use multi-select highlighting; instead it has an explicit **marking** system (covered in Part 2) so that "which records are selected for an operation" is a property you set and query on purpose, not a fragile visual highlight.

#### Virtual cell navigation

Beyond moving row to row, DbDo lets you move **cell by cell within a row** without leaving the list. A *virtual cursor* tracks which column you are on. Move it left and right across the columns and DbDo speaks the value in the current cell together with its field name, so you always know both *what* the value is and *which field* it belongs to. This is how you inspect a wide record one field at a time by keyboard, and it is what several commands mean when they act on "the current column" or "the cell under the cursor."

### Two vocabularies: schema versus interface

DbDo is careful about words, and the guide follows the same discipline, because the two halves of the program describe the same data with two different vocabularies:

- **Schema vocabulary — Field, Record, Table.** These describe the *data model*: a table is made of records, each record has fields. Use these words when talking about structure, types, and design.
- **Interface vocabulary — Column, Row, Cell, Grid.** These describe *what you navigate*: the grid has rows and columns, and each intersection is a cell. Use these words when talking about moving around and reading.

A field and a column are the same underlying thing seen from two angles; likewise a record and a row, and a cell is one field of one record. One more term: an absent value is **blank**, never "empty" or "null" in the interface.

### The grid versus the physical database

This is the single most important distinction in DbDo.

The **physical database** is the table as stored on disk: every record, every field, in whatever order the file holds them.

The **grid** is a **virtual view** onto that table — specifically, the view produced by three things you control:

1. the **filter** currently in effect (a Where clause limiting which records appear),
2. the **sort** currently in effect (the order the records appear in), and
3. the **displayed columns** you have chosen to show.

The grid is what you see and navigate. It can be a small, reordered slice of a large table. The physical table is the whole thing underneath.

Editing writes **through** the grid to the physical table: when you change a cell, the underlying record is updated on disk. But *reading* commands split into two families, and knowing which is which prevents surprises:

- Commands that act on **the grid** operate on *what you are looking at* — the current filtered, sorted, column-selected view. **Generate Statistics** and **Generate Graphics** are the clearest examples: they analyze the virtual grid.
- Commands that act on **the physical table** operate on *all the records*, regardless of the current filter or sort. **Run Report** is the clearest example: it reads the whole physical table so a report is reproducible no matter what you were viewing.

Whenever a command's behavior could depend on the current view, this guide says explicitly whether it acts on the grid or the physical table.

### The database cursor

Underneath the grid is a **cursor**: a pointer to the **current record**. Exactly one record is current at any moment. Almost everything is expressed relative to the cursor:

- **Navigation** moves the cursor — to the next or previous record, the first or last, a record number, or the next record matching a search.
- **Editing** acts on the current record.
- **Filtering and sorting** rebuild the grid and leave the cursor on a sensible record within the new view.

DbDo uses a **client-side cursor**, meaning the working set is held in memory on your side of the connection; this is what makes instant sorting, filtering, and backward navigation possible even on file-based databases.

Edits **auto-commit**. When you finish adding or changing a record, DbDo writes it immediately. There is no separate "save the record" step. (The Save command, described later, is a different thing — it makes a copy of the whole database.)

### How fields are categorized

Every field has a **type** (also called its affinity), and DbDo uses that type to decide how the field is edited, displayed, and validated. On top of the type system sits a small set of **standard fields** that DbDo recognizes by name and treats specially. Understanding both is the key to designing a database that behaves well with a screen reader.

#### Field types

DbDo recognizes these declared types. The first group is text refinements — all stored as text, but each tells DbDo how to present and edit the field:

- **TEXT** — general text of any length.
- **TEXTLINE** — a single line of text. The editor is a one-line box; newlines are not expected.
- **TEXTMEMO** — multi-line plain text. The editor is a multi-line box.
- **TEXTMARKDOWN** — multi-line text written in Markdown. Edited in a multi-line box and understood as Markdown when rendered into reports.
- **TEXTDATE** — a date, such as 2026-12-01, or just a year and month, or a year, as a catalog often has.
- **TEXTTIME** — a time of day, such as 14:30 or 14:30:00, like a meeting's start.
- **TEXTDATETIME** — a date and time, such as 2026-12-01 17:30:00. The automatic `added` and `edited` fields use it.
- **TEXTURL** — a web address. Open url (Control+Shift+U) opens it in your browser.
- **TEXTEMAIL** — an email address.
- **TEXTPHONE** — a phone number of at least seven digits.
- **TEXTPATH** — the full path of a file on this computer.
- **TEXTFOLDER** — the full path of a folder on this computer.

The remaining types are the ordinary storage classes:

- **INTEGER** — whole numbers.
- **INTEGERBOOL** — yes or no, stored as 1 or 0, like marked.
- **REAL** — numbers with a decimal point.
- **NUMERIC** — numbers generally (integer or real).
- **BLOB** — binary data.

Dates and times are stored as text in SQLite's own forms, so they sort in order. The three names match what SQL, web forms and most programming tools mean: a date, a time of day, and a date and time. A database made before December 2026 called a date and time TEXTTIME; DbDo's build renamed those fields TEXTDATETIME in every database it knows, and DbDo reads any it missed the same way, so nothing changes for you.

**Typing shortcuts.** In a yes-or-no field, type 1, y, yes or true for yes, and 0, n, no or false for no; DbDo stores 1 or 0. In a time, type 14:30 or 2:30 pm; DbDo stores 14:30. In a date, 2026-1-5 is stored as 2026-01-05.

#### Where a field's rules live

A field's rules come from four places, each with one job:

- **Its type**, in the table's own definition, says what the field is: a date, a yes or no, a web address. The type sets how the field is checked, what Control+F2 offers, and how a value is stored. It travels with the database to any other program.
- **A pattern** in the defs table narrows a field within its type, such as a two-letter state code or a rating from 1 to 5. A field needs one only when its type is not enough. Alt+Shift+P in a form edits the field's pattern.
- **Values** in the defs table are the fixed choices for a field, such as a job's status. Control+F2 lists them.
- **The table's triggers** keep the automatic fields up to date: edited, and the links in maps. They are not used for checking what you type.

DbDo checks a value against its type and pattern when you press OK, and says what is wrong in words. It does not add CHECK constraints to tables: SQLite cannot add one to an existing table without rebuilding it, and DbDo already checks every value it writes.

**Picking a value instead of typing it.** You can always type a value straight into a field. Or, in the record, new-record and filter forms and in Edit Cell, press Control+F2, Pick Value, to pick one from a dialog instead. F4 and Alt+Down Arrow, the Windows keys that open a list, do the same in a form. Shift+F1 on a field says what Control+F2 offers there, and when a typed value does not fit a field, DbDo says Control+F2 picks one. In the grid, Control+F2 picks a value for the current cell and saves it. What you get depends on the field:

- **A date.** A TEXTDATE field opens the Pick Date dialog, with a list for Year (Alt+Y), Month (Alt+M) and Day (Alt+D). If the field holds only a year, such as 1952, you get the year alone; a year and month, such as 1952-06, gets those two.
- **A time.** A TEXTTIME field opens Pick Time, with Hour (Alt+H), Minute (Alt+M) and Second (Alt+S).
- **A date and time.** A TEXTDATETIME field has all six lists. Minute has no access key when Month is there, since both start with M. A dash in the value means a date and a colon means a time, so a field holding only one of them gets only its lists.
- **A web address.** A url field lists the web address on the clipboard first, then the addresses already in that field. Copy a page's address in your browser, then press Control+F2 and Enter.
- **A file or a folder.** A TEXTPATH field opens the Windows Open dialog to pick a file. A TEXTFOLDER field opens the same dialog to pick a folder: move to the folder, or type its path, and press Enter on "Choose this folder".
- **A linked record.** A field ending in _id that links to another table lists that table's records by their look.
- **A listed value.** A field with values in the defs table lists them.
- **The values already there.** Any other line of text or number lists the values already in that field, up to 500, so you can reuse one without retyping it.
- **A year.** A whole-number field named year, born, died, founded, established, or ending in _year, lists years.
- **Yes or no.** A yes-or-no field, such as marked, lists Yes and No; DbDo stores 1 or 0.

Years run newest first, and the other lists run from low to high. Each list starts on the value already in the field, and a date or time list starts on now when the field is empty. Press OK or Control+Enter to put the value in the field, where DbDo says it, or Escape to leave the field as it was. A memo or binary data has nothing to pick, so type or paste it. Control+Semicolon puts today's date at the cursor, and Control+Shift+Semicolon the time.

A database from somewhere else may have a **BOOLEAN** field. DbDo still accepts 1 or 0 in it, but offers INTEGERBOOL for a new yes-or-no field, since the database driver DbDo uses reads BOOLEAN back as True or False rather than 1 or 0.

Because the type controls the editing widget, choosing TEXTLINE versus TEXTMEMO versus TEXTMARKDOWN for a field is not cosmetic: it determines whether a screen-reader user gets a single-line box, a multi-line box, or a Markdown-aware box when they edit that field.

#### Standard fields

DbDo recognizes certain field **names** and maintains or exposes them for you. A table need not have all of them; DbDo simply uses the ones present. They are, by convention, kept out of the way — typically hidden from the default column display and reached through dedicated commands — so the grid stays focused on the data you care about while the housekeeping fields remain one keystroke away.

- **added** (TEXTDATETIME) — when the record was created. Maintained automatically. Speak it with Say Added (Shift+A).
- **edited** (TEXTDATETIME) — when the record was last changed. Maintained automatically on every update. Speak it with Say Edited (Shift+E).
- **marked** (INTEGERBOOL) — whether the record is currently marked for a batch operation. This is what the marking commands set and clear.
- **notes** (TEXTMARKDOWN) — a free-form Markdown note attached to the record. Edit it with Edit Notes (Alt+Shift+N); speak it with Say Notes (Shift+N).
- **tags** (TEXTMEMO) — free-form tags or keywords. Edit with Edit Tags (Alt+Shift+T); speak with Say Tags (Shift+T).
- **url** (TEXTURL) — an associated link, a single web address like every other web address field. Edit with Edit url (Alt+Shift+U); open it with Open url (Control+Shift+U); speak with Say url (Shift+U).
- **look** — how a record is said when it is mentioned somewhere else: just enough to know it, such as first and last name. Its fields are the columns a table opens with. Speak it with Say Look (Shift+L).
- **prime** — short for primary key: the fields that together make a record one of a kind, such as name and zip code. Its fields set the order a table opens in. Speak it with Say Prime (Shift+P).

The distinction to hold onto: **added** and **edited** are *automatic* (DbDo writes them for you); **marked** is *state* you toggle; **notes**, **tags**, and **url** are *content* you edit through their own focused dialogs; **look** and **prime** are *derived identity* fields DbDo computes so records can be named and matched reliably.

#### The optional image field

Some tables also have an **image** field (TEXTURL): the web address of one picture of the record, such as a book's cover, an album's art, a radio station's logo or a famous person's portrait. It is not a standard field. A table has one only when every record is a single thing with a picture worth seeing, so you will find it on books, albums, films, stations and the people in the award databases, and not on lists, events or your own contacts.

**url and image are different:**

- **url** is standard. It is the web page most about the record, such as its home page or Wikipedia article, and it is for reading.
- **image** is optional. It is the address of a picture of the record, and it is for looking at, by you or a sighted friend.

A table with an image field may also have two fields right after it that hold words about the picture:

- **image_summary** is its alt text, one line saying what the picture shows.
- **image_details** holds its long description, who made it, its license and where it comes from, since many free pictures ask for that credit wherever they are shown. It is kept in inix, one fact to a line, such as `author=` and `license=`, so DbDo can show each fact where it fits.

The award databases fill both from Wikimedia Commons, the home of their pictures.

**Image Actions** (Alt+I), I for image, opens a short list of buttons for the record's picture, or the marked records' pictures:

- **Describe Image** (D) shows a description in a read-only box, and says whose words they are. It reads image_summary and image_details first; when they are empty, it asks the picture's publisher, such as the uploader's description on Wikimedia Commons; then any description written into the picture file itself; and only then a vision model on your computer, through Ollama, so nothing is sent away. Describing with a model can take a while.
- **Open Image** (O) opens the picture in Windows' own viewer for its type.
- **Copy Image url** (C) puts the picture's web address on the clipboard, one to a line for marked records.

**Open url** (Control+Shift+U) also lists the image field, so the picture can open in your browser. **Browse HTML** (Control+Shift+H) shows the picture at the top of the record's page, with image_summary as its alt text and image_details just after the title. A Markdown report can show it beside the record's title. The field's description (Shift+F1) says what the picture shows. Pictures in the template databases come from sources that allow showing them, such as Open Library's covers and Wikimedia Commons.

#### Defs and maps

Two optional companion tables let a database describe its own vocabulary:

- A **defs** table lists the valid values for a field. When a field has choices in defs, its editor becomes a combo box of those values instead of a free-text box — so a screen-reader user arrows through the legal choices rather than typing and risking a typo. Pick Value (Control+F2) offers the same choices on demand.
- A **maps** table links any record in the database to any other record, with a **kind** saying how they are related -- "contact for", "sent for", "part of" -- and the kinds kept in the defs table, so Control+F2 offers them. One maps table serves every pair of tables, so an occasional or many-to-many relationship needs no table of its own.

These are conventions, not requirements; a database without them simply offers free-text editing, and its relationships are its foreign keys.

### Keyboard patterns

DbDo has three distinct keyboard channels, and recognizing which one you are using clears up most confusion about "why did that key do that."

#### 1. Command chords

Every menu command has a name and, usually, a **chord** — a keyboard shortcut shown next to it in the menu. Chords follow a consistent **mnemonic rule**: the letter in the chord is the first letter of a word in the command's name. *Generate Statistics* is Alt+Shift+S; *Generate Graphics* is Alt+Shift+G; *Filter Records* is Control+F. Once you know a command's name you can usually guess its chord, and vice versa. Chords are grouped by modifier so related commands share a shape — the Say-something status commands are mostly Shift+letter, for instance.

In a menu, each command's **access letter** is its chord's letter: Filter Records takes F, as Control+F does. A command whose chord has no letter, or whose letter another command in that menu already has, takes no access letter; you arrow to it. Save has S, so Save As has none. JAWS says a letter for such an item anyway, its first letter, but that letter does not choose it. A command's name has at least two words, so Control+J is **Forward Jump**, beside Reverse Jump; Windows' own one-word commands, such as Save and Replace, keep their names. A name followed by three dots, such as Filter Records..., asks you for something before it acts; one without, such as Edit Settings, acts or shows a window at once. When you pause on a menu item, DbDo says its description after your screen reader reads the item, the same description the status bar, Control+F1 and the Alternate Menu give. Edit Settings, General Options, turns this off with **Speak menu descriptions**.

#### 2. Convenience keys in text fields

When you are *inside a text box* — editing a cell, a note, a filter — a set of **convenience keys** is available in addition to normal typing. These operate on the text under your cursor and are meant to save a screen-reader user from hunting around:

- **Copy / cut the current line** without selecting it first (Control+C / Control+X with no selection), and **append** to the clipboard rather than replacing it (Alt+C / Alt+X).
- **Mark a selection** by setting a start (F8) and completing it (Shift+F8) as two separate keystrokes, rather than holding Shift while arrowing.
- **Copy all** (Control+F8) or **read all** (Alt+F8) of the field's text.
- **Delete the current line** (Control+D), with the next line spoken so you know where you landed.
- **Run at Cursor** (Shift+F5) — take the selection, or the current line if nothing is selected, treat it as a url, file path, or email address, and open it with your system after a confirmation prompt. Put the cursor on a link in a note and press Shift+F5 to open it in your browser.

These are on by default and can be turned off with the `extraKeys` setting.

#### 3. The dot prompt and status queries

The **dot prompt** (Enter Console, Control+GraveAccent) is the command-line channel: type dBASE-style commands or short SQL and press Enter. It is covered in Part 5.

Woven through the menus is a large **Say-X status family** in the Query menu: quick commands that *speak a fact about your current situation* without changing anything — Say Status, Say Database, Say Order, Say Yield (record count), Say Filter, Say Position, Say Cell, and many more. These are how you interrogate the screen on demand instead of hunting for information, and they are listed in full in the command reference.

#### Reading the grid aloud: wide, lean and yield

Three letters read or count the records in view. Each works with the same three modifiers, so learning one teaches all three.

- **W, wide,** reads every shown column of each record: the grid's whole width. Read Wide is Alt+W.
- **L, lean,** reads only the current column. Read Lean is Alt+L.
- **Y, yield,** counts the records. Say Yield is Alt+Y.

W and L are the widest and narrowest letters of the alphabet, which helps them stick.

- **Alt** starts from the first record.
- **Alt+Shift** keeps only the marked records.
- **Control** starts from the current record.

So Control+L reads the current column from here down, and Alt+Shift+Y says how many records are marked. Readings go one value at a time, and any key stops them. Press a reading key twice to see the same values in a window instead. Shift+Space also reads the marked records wide.

A fourth letter, **H, headed,** reads like W but names everything: "row 9", then each column's name before its value, such as "name", "Radio Nova", "country", "Germany". Use it on a table you do not know yet, or when values sound alike. H has two keys, as W and L do: Control+H reads headed from the current record, and Alt+Shift+H reads the marked records headed from the first. Alt+H opens the Help menu, so to read headed from the first record, press Control+Home, then Control+H; the other headed readings are on the Say menu.

**Say Header** (Shift+H) says the name of the column you are on, as Alt+Control+Shift+UpArrow does, then its type on its own, such as "textline" for one line of text or "textmemo" for several. **Say Field Type** (Alt+Shift+F) says what the type holds, and the table a link field points to. Do not confuse it with **Say Look** (Shift+L), which says the record's look: the value in its look column, such as "Radio Nova | France", not the names of the columns that make it.

The fourth form, marked records from the current one on, is on the menu with no key: Read Wide Marked from Current, Read Lean Marked from Current and Say Yield Marked from Current. Control and Shift with a letter is kept for commands that change things, and Control+Shift+Y is Yield with Regex, beside Extract with Regex (Control+Shift+E) and Replace with Regex (Control+Shift+R), as in every Homer Suite app.

FileDir reads and counts its list with the same L and Y keys. It has no W keys, since its list has one column.

Four more keys read wide, but only the records a search picks out, from the first record in view. The cursor stays where it is, and the filter does not change.

- **Read Bookmarked Records** (Alt+B) reads the records of this table you saved with Control+B.
- **Read Jump Matches** (Alt+J) reads the records Jump finds, with this session's Jump text, in the field Jump searched. With no jump yet, it uses the current cell's value in its own field: on a record whose writer is Mark Twain, Alt+J in the writer column reads every record by Mark Twain.
- **Read Keywords Matches** (Alt+K) reads the records Keywords finds, with this session's keywords. With none yet, it looks for the current cell's value in every field of each record.
- **Read Regex Matches** (Alt+F3) reads the records Find with Regex (Control+F3) finds, with this session's regular expression. With none yet, it looks for the current cell's value, matched exactly as it is, in every field of each record.

Add Shift to Alt+J, Alt+K or Alt+F3 to read only the marked records among them -- Alt+Shift+F3 is Read Regex Matches Marked -- as Alt+Shift+W does for Read Wide. Alt+Shift+B stays List Bookmarks, the way to go to a bookmark.

Each pairs with a Say key: Shift+B says the bookmark, Shift+J the Jump text and Shift+K the keywords; Alt with the same letter reads the records they find. Press twice to see them in a window.

#### Key Help

**Key Describer Toggle** (Control+F1) turns on a learning mode: while it is on, pressing a command chord **announces** what that command is and does **instead of running it**. Press Control+F1 again to turn it off. This lets you explore the keyboard safely. **Where Am I** (Control+Slash, pressed twice) lists every command with its key, and the **Alternate Menu** (Alt+F10) gives you one list of all commands to search and run, in menu, name or key order.

The **Context Menu** (Shift+F10, or the Applications key) offers the commands that have no key of their own, each with a letter to press. Initial Change is I. DbDo has about sixty such commands, more than there are letters, so they are grouped as on the menu bar: Shift+F10, F, then B is Backup Database on the File group, and Shift+F10, Q, then F is Filter with Regex on the Query group. A few commands in a crowded group have no letter, and you arrow to them. A command you give a key leaves the menu by itself. A right click on the grid opens it too, and EdSharp and FileDir have the same menu. In any menu, the Context Menu included, Shift+F1 on a command says its full description.

---

## Part 2 — Working with data

### Opening databases and recordsets

- **Open Template Database** (Control+Shift+O) starts from a template database -- BookTrail, JobTrail and the rest -- opening your own copy of it. It lists every one: those you have, each with a sentence on what it holds, and those still in DbDo's library, marked **not installed**, recommended or extra, with the size of the download. Choose one not installed, and DbDo downloads it and opens it in one step. So Control+Shift+O is for opening, and Control+Shift+G, below, is for bringing in a database someone shared and keeping the library's databases up to date.
- **Get Database** (Control+Shift+G) adds a DbDo database that someone has shared. A DbDo database is an SQLite file that keeps DbDo's conventions, so it opens with its fields described, its links working and its scripts inside it. Type, paste or browse to a .db file, or a .zip that holds one with its saved searches and scripts, on your computer or at a web address. DbDo copies it into its own folder, in a folder of the database's name with any files and subfolders that came with it, and opens it, and from then on Open Template Database lists it with the others. If you already have a database by that name, **Replace database** puts the new one in its place and keeps yours beside it as a dated backup, and **Keep both** gives the new one a numbered name. Before anything is copied, DbDo checks the database. A file that is not an SQLite database, a damaged database, or one with no table of its own is refused, and Open Database opens other kinds of file. Anything else that does not follow DbDo's conventions, such as a table without a url field, is told once the database is in, since it may limit what DbDo can do with it.

- **DbDo's library** is in the same dialog. Below the path box, **Library databases** lists the public databases DbDo offers from its library on GitHub, such as AccessICT, DescribedFilms and TechTraining. Each line names the database, says what OK would do, gives the download's size for an install or update, and ends with a sentence on what the database holds, so you can choose by more than the name. What OK would do is one of these: **Install** a database you do not have, **Update** one with a newer version, **Reinstall** the version you have, or **Adopt** a copy DbDo shipped whose version cannot be told. Only updates are marked to begin with, so pressing Enter does the usual thing; Space marks or unmarks one. OK gets the database you typed, if any, and installs the ones marked. A database you install for the first time also gets a copy of your own, which Open Template Database lists. A copy you already have is never changed: Update from Template brings the new records into it when you choose. **Remove download** takes away the copy the library put here and keeps your own, and **Update from template** is a button here too. Ten databases come only from the library, which keeps DbDo's installer smaller: AccessICT, BlindCreations, BlindSkills, chinook, ContactTrail, DescribedFilms, DisabilityEmployment, northwind, RecipeTrail and TechTraining.
- **Open Database** (Control+O) opens a database file, choosing the right driver from the extension. **New Database** creates a fresh SQLite database; **Add Table** adds a table to it.

  **Add Table** asks first whether to **Define** a new table, **Clone** the open one's fields (when a table is open), or make one **From file**: a CSV or TSV file becomes a table of the open database, named for the file and shaped as Import shapes it, numbers as numbers. That is how two files meet in one database, so a query can look a value up from one in the other. Define or Clone which then fill the form for you to name the new table and change what you like. Every new table gets DbDo's standard columns: its id, added, edited, notes, tags and marked. The form has ten name-and-type slots; its **Text** button opens the same fields as lines you can read and edit like any text, one field a line in the form `name: TYPE`, with no limit to how many, and you can paste a structure in. On OK, if fields begin with the same letter, DbDo says which, since only the first of each gets an Alt letter in the record form, and offers to go back and rename them.
- **Open Table** (Control+T) opens a table in a new window, or goes to the window it is already in.
- **Open View** (Control+Shift+T) lists the database's views and opens the one you choose in a new window, or goes to the window it is already in. See **Views: dashboards inside a database**, in Part 3.
- **Import Data** (Control+Shift+I) makes a new DbDo database from a spreadsheet, Access, dBASE, CSV or other file, with every worksheet a table.
- **Recent Databases** (Alt+R) reopens something you used lately.
- **Close Database** closes the current database; **Backup Database** writes a copy.

**Opening DbDo with a chosen view.** A shortcut or a command line can open DbDo on a database, a table, a filter, an order and a place in the grid, so it starts exactly where you want:

    DbDo.exe /database "C:\My Data\MusicTrail.db" /table albums /filter "genre='Vocal Jazz'" /order "rank, name" /goto "2, 3"
    DbDo.exe /database C:\Data\MusicTrail.db /table albums /filter genre=Blues /order rank,name /goto 2,3

- **/database** names the file. A path with a space needs quotation marks, as any Windows command does.
- **/table** names the table or view the window shows.
- **/filter** gives a condition in SQL, such as `genre='Vocal Jazz'`, or a field, an equals sign or colon, and a value, such as `genre=Blues`, which matches anywhere in the field, case aside, as Filter Records' boxes do.
- **/order** gives the fields to sort by, separated by commas, each followed by desc to sort it largest or latest first.
- **/goto** gives the record and the column, as Go to Record takes them: 2,3 or "2, 3".

A value with a space needs quotation marks; a list can instead be written with commas and no spaces, as rank,name. Each name may begin with a slash or a hyphen, and its value may follow a colon or equals sign instead of a space: /table:albums. Names are read whatever their case. The file and table may still be given plainly, as `DbDo.exe MusicTrail.db albums`. If DbDo is already running, it opens the database in its window and applies the view there. A launch that chooses the view does not also show the Database Overview. The filter and order are kept with the table, as when you choose them yourself.

When a database has several tables, **Open Table** (Control+T) gives each its own window, and Control+Tab moves among them. Views have their own list, **Open View** (Control+Shift+T).

### Moving in the grid

The grid has one keyboard grammar. Plain keys move within what you are on. Control jumps along the column. Shift marks along the same jump, and adding Alt unmarks. Alt with Control keeps the meanings it has in tables in web pages, Word and Adobe Reader.

- **Arrows** move one cell. Up and Down Arrow are left to your screen reader, which reads the row as it moves; Left and Right Arrow move DbDo's cursor from column to column.
- **Home and End** go to the first and last column of the row.
- **Page Up and Page Down** move a screenful, staying in the column.
- **Control+Home and Control+End** go to the first and last row, staying in the column.
- **Control+Up Arrow and Control+Down Arrow** go to the previous and next marked record.
- **Control+Page Up and Control+Page Down** go to the first and last marked record.

The screen reader table keys work as they do in tables in web pages, Word and Adobe Reader:

- **Alt+Up Arrow and Alt+Down Arrow** move one cell up or down in the column and say only the cell, the quick way to read down a column.
- **Alt+Control+arrows** move one cell. Moving along a row, DbDo says the new column's name, then the cell. Moving down a column, it says the record's look, then the cell, just as a screen reader says a row header; when the cell is itself part of the look, it says the cell alone. At the edge of the grid, the cursor stays, and DbDo says First row, Last row, First column or Last column.
- **Alt+Control+Home and Alt+Control+End** go to the top-left and bottom-right corners, as in JAWS and Narrator. (NVDA uses them for the first and last column of the row; in DbDo, Home and End do that.)
- **Alt+Control+Page Up and Alt+Control+Page Down** go to the first and last row of the column, as in NVDA. Under JAWS they change the voice rate for the moment, as everywhere, so use Control+Home and Control+End, which do the same moves.
- **Alt+Control+Number Pad 5** says the cell with its column's name and record number; **Shift+C** says the word cell, then the value. Every Shift+letter Say command starts with its own word, so you know which one ran.

Narrator's table reading keys read without moving:

- **Alt+Control+Shift+Left Arrow** says the record's look, its row header.
- **Alt+Control+Shift+Up Arrow** says the column's name, its column header.
- **Alt+Control+Shift+Right Arrow** says every shown field of the record.
- **Alt+Control+Shift+Down Arrow** says every value in the column, from the top.
- **Alt+Control+Shift+Number Pad 5** says the cell's address: its column's name, then its record and column numbers.

In the Key Describer (Control+F1), every one of these keys says what it does.

#### Your screen reader's own keys in the grid

A few of JAWS's and NVDA's own keys ask a question that has no good answer in a grid of records, such as which font the text uses. DbDo's scripts answer those keys in the grid with DbDo's own answer, and leave them to the screen reader everywhere else, in dialogs and boxes too.

- **Font (JAWS+F, or NVDA+F)** says the field's type instead, as **Say Field Type** (Alt+Shift+F) does: "type: textmemo, several lines of text".
- **Where the cursor is (NVDA+Number Pad Delete)** says the record's position, as **Say Position** (Alt+Delete) does. JAWS's own key for where the cursor is, Alt+Delete, already reaches DbDo, as in every Homer app.
- **Address (JAWS+A, in JAWS's desktop layout)** says the cell's address, as Alt+Control+Shift+Number Pad 5 does: the column's name, then the record and column numbers. In JAWS's laptop layout and in NVDA's, JAWS+A and NVDA+A are Say All, so DbDo leaves them alone there.
- **Say Current Cell (JAWS's Alt+Control+Number Pad 5)** goes to DbDo, which says the cell, as above.
- **NVDA's table reading keys** read DbDo's records: NVDA+Alt+Control+Left Arrow reads the whole record, as Alt+Control+Shift+Right Arrow does; NVDA+Alt+Control+Up Arrow the whole column, as Alt+Control+Shift+Down Arrow does; and NVDA+Alt+Control+Down Arrow the column from the current record down, as Read Lean from Current (Control+L) does.

The rest of the screen reader's keys work as always: JAWS+Tab or NVDA+Tab says the focused control, JAWS+T or NVDA+T the title, JAWS+Up Arrow or NVDA+Up Arrow the current row.

### Homer patterns

Every Homer search that is not a regex pattern reads what you type as a **Homer pattern**. A plain word is enough most of the time; the symbols are there when you need more.

- **A word** is found anywhere, whatever its case: `river` finds "Riverside".
- **`*`** stands for any run of characters, and **`?`** for any one character: `chap*`, `c?t`.
- **`&`** means all of them: `red & blue`.
- **`|`** means any of them: `red | blue`. `&` is read first, so `red & blue | green` means red and blue, or else green.
- **`!`** before a word means not: `!draft`.
- **Quotes** find exactly what is inside, symbols and all: `"C#"`, `"a & b"`.
- **Quotes and a tilde** find words near each other: `"guide dog"~5` finds guide and dog with at most five words between them, in either order.

Where there are fields, as in a DbDo table, a Homer pattern has four more parts. Each reuses a symbol of DbDo's filter form, where `%` means contains and `=` means is:

- **`%`** before a word finds those letters anywhere, even inside words: `%brail` finds braille and Braillenote. In Keywords every word works this way already; in Full-text match, which matches whole words, `%` asks for letters instead.
- **A field name and `:`** find a whole word in that field: `title:convention` finds Convention but not Conventional.
- **A field name and `%`** find letters anywhere in that field: `title%conv` finds Convention and Conversation.
- **A field name and `=`** find a field that is exactly the text, case aside: `title=Here and There`, or `title="Here and There"`.

A field part works only with a real field name, so `50%` or `x=y` is still plain text. `!` goes before any of them: `!kind:article` leaves out articles.

Where a wildcard counts depends on what is searched. When the search reads a **name** -- a file name, a line of a list, one field -- a word with `*` or `?` must match the whole name, so `*.md` means a name ending in .md, and `chap*` one starting with chap. When it reads **text** -- a file's contents, a whole record -- every word may match anywhere. A word with no wildcard is found anywhere in both.

F3 repeats the last search, in the same way and over the same things, going forward; Shift+F3 repeats it going back.

In DbDo, Keywords and a filter's Keywords match read a whole record as text, so the words of `red & blue` may sit in different fields; Jump, a filter's Jump match and a Fields box read one field as a name. Forward Find with Regex, and Replace with Use regex pattern checked, take regular expressions instead; otherwise Replace finds exactly the text you type.

### Navigating records

Beyond the grid's keys, the cursor moves with these commands:

- **Go to Record** (Control+G) takes one of these:
  - a number, such as 42, to go to that record;
  - a plus or minus and a number, such as +5 or -5, to move that many records forward or back;
  - a percent sign and a number, such as %50, to go that far through the records in view: %50 is halfway;
  - a plus or minus, a percent sign and a number, such as +%10 or -%10, to move that percent of the records in view;
  - or text, to go to the column whose name holds it.

  Add a comma and a column number to set the column too: **42, 3** goes to record 42 and its third column shown, and 42,3 does the same. Either half may be left out: **, 3** keeps the record and moves to column 3. A column's name works after the comma as well as its number.
- **Search Next** (F3) and **Search Previous** (Shift+F3) repeat whichever came last: Go to Record, Jump, Keywords or Find with Regex. A Go to is done again the same way by either key, so +5 then F3 moves 5 more. Alt+J and Alt+K read what those searches find without moving (see Reading the grid aloud).
- **Keywords** (Control+K) searches every field for text; **Reverse Keywords** (Control+Shift+K) searches backward; **Search Next** (F3) and **Search Previous** (Shift+F3) repeat the last search. **Forward Find with Regex** (Control+F3) and **Reverse Find with Regex** (Control+Shift+F3) search by regular expression.
- **Jump** (Control+J) and **Reverse Jump** (Control+Shift+J) look in the current field for the text you type, whatever its case.
- **Where a search starts.** Jump, Keywords and Find with Regex look at the current record first, then go on down; with Shift they start at the record just before the current one and go up. So a match under the cursor is found where it stands. F3 and Shift+F3 move past the current record, so they find the next match, not the same one. A search stops at the end of the list in its direction: when nothing matches from the cursor to that end, it says "No match" and the cursor stays where it was.
- **What a search box opens on.** Each box opens on this session's text, to confirm or change. With none yet, it opens on the current cell's value, so Control+J then Enter finds the next record with the same value in that field. Control+F3's box opens on the value written as a regular expression that matches it exactly. Earlier searches, from this session or before, are a Down Arrow away in the box's list. Say Jump (Shift+J) and Say Keywords (Shift+K) say this session's text, or "none" when the cell's value will be used.
- **Initial Change**, on the Navigate menu, goes to the next record whose current column starts with another letter: a quick way through a sorted column, as in FileDir.

### Editing records

- **New Record** (Control+N) adds a record; **New Copy** (Control+Shift+N) starts a new record pre-filled from the current one; **Copy Record** (Control+Shift+C) copies it to the clipboard.
- **Edit Record** (Control+E) opens the whole record in a field-by-field dialog. **Inspect Record** (Control+I) opens the same form with every box read only, so you can Tab through a record's main fields, url, tags and notes without any risk of changing them. **Record Properties** (Alt+Enter) does the same for every field, including the ones DbDo keeps: the id, added, edited, look, prime and marked. Both leave out empty fields, so Tab lands only on what the record says. In either one, Control+Page Down and Control+Page Up go to the next and previous record, and Escape or Enter closes it. **New Record** (Control+N) opens the same form, empty. In each of these forms, and in Filter Records' boxes, Alt and a field's first letter go to its box, such as Alt+A for age, when no box before it starts with that letter; a field whose letters are all taken has none, and Tab still reaches it. **Edit Cell** (F2) edits just the current cell. **Open Cell Value** (Control+Shift+Enter) opens the url, file or folder a cell names: Enter goes into a record's related records, and Control+Shift+Enter goes out to what the cell points at, as in FileDir. **Browse HTML** (Control+Shift+H) shows the record's Markdown field, such as an In Brief article in TalkingBookTopics, as a web page in your browser, with real headings, lists and links to follow. It finds the field itself, so the field need not be a shown column. Empty Markdown fields are skipped: when only one has words, it opens at once; with two or more, a list asks which, starting on the field you chose last in that table; when all are empty, it says so and opens nothing. **Open url** (Control+Shift+U) works the same way on the record's web addresses: the url field and every other field that holds one, such as wikidata in a prize database or homepage and stream_url in RadioTrail. When only one has an address, it opens at once in your browser; with two or more, a list asks which, starting on the field you chose last in that table. With records marked, it asks once which field, then opens that address for each. **Say What Content** (the question mark, Shift+Slash) says the same field without leaving DbDo, with its markup cleared, a paragraph at a time, as the question mark says a file's content in FileDir; press Control to stop it, and Control+Shift+H when you want the structured page to move around in. When the file or folder that Open Cell Value opens suits another Homer program -- a folder FileDir, Markdown or text EdSharp, a database or workbook DbDo -- it asks where to go next, that program first, with the Windows default app beside it.
- **Mail Record** (Control+M) starts an email to the record, and **Open url** (Control+Shift+U) opens its web address. Each looks in the record's own fields first, then in the record each link points to. So in ContactTrail a contact is mailed at its business or personal email, and in JobTrail an action is mailed at its contact's email ("contact business_email") or opens its contact's url ("contact url"). Empty fields are skipped. When only one has a value it is used at once; when several do, a list asks which, and it starts on the one you chose last in that table. The subject is the record's look and the body its notes.
- **Pick Value** (Control+F2) picks a value for the current field: a value listed in defs, a date or time, a year, yes or no, or one the field already holds.
- **Edit Notes** (Alt+Shift+N), **Edit Tags** (Alt+Shift+T), and **Edit url** (Alt+Shift+U) each open one standard field in a focused single-field dialog with OK and Cancel — the quick way to touch a note, tags, or a link without opening the whole record.
- **Replace** (Control+R) puts new text in place of old in the current column. With records marked, it first asks **Marked** or **Current**; with none marked, it works on the current record. Type what to find -- capitals or not, it is found anywhere in the field -- and what to put in its place.
- **Replace with Regex** (Control+Shift+R) does the same with a regular expression, in every field you can type in: look, prime, added, edited, marked, the id and other computed columns are left alone. In the replacement, $1 and $2 put back the parts of the match in parentheses; start the pattern with (?i) to ignore capitals.
- **The test before the change.** Neither command changes anything at first. Each one counts what it would do and shows the list: how many replacements, in how many fields of how many records, and each field before and after. Choose **Replace** to make exactly those changes, or **Cancel** to make none. So you can try a bold pattern safely: read the test, then decide. To replace in many records, mark them first; Mark All (Control+A) marks every record in view.
- **Calculate Column** (Edit menu, no key) adds a column whose values come from a formula over the others, as pandas does with `df["ratio"] = df["a"] / df["b"]`. It asks for the new column's **Name**, a **Kind of formula** built on the current column, the **Formula** itself, and **Which records** to fill: all records, the records in view, or the marked ones. The kinds are: arithmetic with a number; divided by, or plus, another column; rounded; the length of a text; lower or upper case; the text before or after a comma (a surname from "Braund, Mr. Owen Harris"); the year, month, weekday or hour of a date; each value mapped to another (male to M); yes or no by a test; and a value looked up from another table. Each puts its formula in the Formula box to use as it is or change; the formula is SQL, with column names in double quotes. It is tried first, so an error is reported before anything changes. The new column holds whole numbers, numbers or text, as the formula gives, and is shown last.
- **Rename Column** (Edit menu, no key) gives a column of the open table a new name and keeps its values; look and prime follow, and so do the order, the filter and the shown columns. The columns DbDo keeps itself keep their names.
- **Extract with Regex** (Control+Shift+E) copies every match of a regular expression to the clipboard, one per line, from the same Columns and Records choices; it starts on all columns, hidden ones too, so an email address in the notes is found. It has the same name and key as in EdSharp and FileDir.
- **Yield with Regex** (Control+Shift+Y) asks the same questions and says how many matches there are, and in how many records, leaving the clipboard alone. It has the same name and key as in EdSharp, FileDir and HomerView.
- **Delete Record** (Control+D) deletes the current record with confirmation; **Delete without Confirmation** (Control+Shift+D) skips the prompt. **Clear Field** (Control+Backspace) empties the current field at once, with no question: it gets the value a new record would have, which is the default the table declares, else 0 or empty when the field may not be left blank, else nothing at all. It leaves alone the fields the database keeps itself: the record's id, added, edited, marked, look and prime. **Undo** (Control+Z) puts back the last thing cleared or deleted: a cleared field gets its old value, and the records the last delete command took come back with their own ids, so their links hold again. DbDo keeps the last 20 of each for each window while it is open, in a DbDo or SQLite database. Control+Z is undo in nearly every Windows program, so it is the key, though Z is not in the name.

All edits auto-commit. If a table is read-only, **Read Only Toggle** (Control+Shift+Z) reports and controls that.

### Marking records

Marking is DbDo's explicit, queryable alternative to visual multi-select. The `marked` field carries the state.

- **Mark Record** (Semicolon) marks the current record; **Unmark Record** (Slash) clears it, the same keys as in FileDir; **Toggle Mark** (Control+Space or Space) flips it -- a Space typed within a second of a letter goes on to the type-ahead search instead, so "new y" still finds New York; **Say Marked** (Shift+M) speaks it.
- **Mark All** (Control+A), **Unmark All** (Control+Shift+A), and **Invert Marked** (Alt+Shift+I) act across the current view.
- **Shift+Down Arrow and Shift+Up Arrow** mark the record and move to the next or previous one. **Control+Shift+Down Arrow and Control+Shift+Up Arrow** unmark it and move.
- **> and <** (Shift+Period and Shift+Comma) are the same moves from the home row: > marks and moves to the next record, < unmarks and moves to the next. Like Space, Semicolon and Slash, they go to the type-ahead search instead when typed within a second of a letter or digit.
- **Control+Shift+Home** marks every record from the first to this one; **Control+Shift+End** marks from this one to the last. **Alt+Control+Shift+Home** and **Alt+Control+Shift+End** unmark the same spans. These were Shift+Home and Shift+End through version 1.0.316; those keys now say where marking went.
- **Control+Up Arrow and Control+Down Arrow** go to the previous and next marked record; **Control+Page Up and Control+Page Down** go to the first and last.
- To mark a **range**, start it with **Start Mark or Unmark** (F8), move, and finish with **Complete Mark** (Shift+F8) to mark every record between, or **Complete Unmark** (Alt+Shift+F8) to unmark them. This is FileDir's way too. Alt+F8 reads everything (Read Wide), as Read All does in EdSharp and HomerView.

Marked records can then be reported, filtered, or exported as a set, and several Say commands report only the marked ones.

**Marked or Current.** A command that can act on one record or on several asks which you mean whenever records are marked: Delete Record, Delete without Confirmation, Copy Record, Copy Append Record, Copy Visible Cells, Mail Record, Open url, Play Media and Record Playback. Enter takes the marked records; C takes the current one alone and leaves the marks as they are. It does not ask when the only marked record is the current one. FileDir asks the same question, the same way. Commands that work on the whole view, such as Export Data and Copy Grid, and the Say and Read commands, never ask.

### Filtering and sorting

Filtering and sorting reshape the grid without touching the physical table.

- **Filter Records** (Control+F) limits the grid to the records that meet a condition.
  - **In a query window too.** A window holding the results of your own SQL is filtered the same way: DbDo runs your query again inside SQL, with the condition around it, so every choice works there, Invert filter included.
  - **How to give a condition.** With no filter in force, it asks at once how to give one. **Keywords match** keeps the records Keywords (Control+K) finds; its box opens on this session's keywords, or on the current cell's value when there are none, and what you type there becomes Control+K's keywords too. **Jump match** does the same for Jump (Control+J): the records whose field under the cursor holds the text. **Bookmarked records** keeps the records of this table saved with Control+B; it is offered when there are some. **Full-text match** keeps the records a table's full-text index finds for your words; it is offered when the table has one, and Design Database's Search index gives a table of your own one. **Pattern match** keeps the records whose field under the cursor matches a regular expression. **Value list** lists that field's values, most common first, and keeps the records holding the one you pick. **Duplicates** keeps the records whose field under the cursor holds a value another record holds too, ignoring case, and orders them by that field so each set of copies is together. **Main columns**, **Standard columns** and **All columns** each give a box for those columns, and a value typed with no operator finds records whose field contains it, whatever its case: `seattle` in RadioTrail's city box finds "Seattle, Washington". A value with no operator also takes a Homer pattern, reading the field as a name: `*.com` is a value ending in .com, `smith | jones` either, `!draft` not. A value may begin with an operator: `=` is, `!=` is not, `>` more than, `>=` at least, `<` less than, `<=` at most, `%` contains, `!%` does not contain. Is not and does not contain also keep records whose field is empty. An operator alone tests for an empty field: `=` alone finds records whose field is blank, and `!=` alone finds those whose field holds something. A number typed after `>`, `>=`, `<` or `<=` is compared as a number, so `> 35` in an age box finds ages above 35; a blank, or text that is not a number, never passes. Two values joined by two dots give a range, both ends included: `2025..2026` in date_read finds the books finished in those two years, `2026-01-01..2026-03-31` a span of dates, and `5..12` a span of numbers. A year stands for every day in it, since dates are kept as year-month-day. Several filled boxes must all match.
  - **With a filter in force,** Control+F first asks what to do with that filter, then, if a new condition is wanted, how to give it, as above. The first three buttons lead to a new condition, and the last three act on the filter in force:
    - **New filter** gives a new condition in place of the old one.
    - **And condition** keeps only the records that also meet a new condition. The filter is then said with "and" between its parts.
    - **Or condition** also takes in the records that meet a new condition, said with "or".
    - **Edit filter** opens the boxes the filter came from, filled in as you left them, so you can change a value or an operator. It is offered when the filter is one condition from a box -- keywords, a jump, a pattern, a full-text search or column boxes -- given in this session.
    - **Invert filter** shows the records the filter leaves out.
    - **Clear filter** shows every record again and returns you to the list on the same record, as Control+Shift+F does.
  - **Grouping.** The condition in force, however many parts it has, is wrapped whole in parentheses before the AND or OR, and the new condition in its own. So And and Or conditions added in turn always mean exactly what was asked. Say Filter (Shift+F) speaks the whole condition, led by "where" and grouped the same way.
  - **Nothing found.** A condition that would keep no record says so and leaves the view as it was.
  - **Clear Filter** (Control+Shift+F) removes the filter, keeping you on the same record. A table that reopens with a filter still in force says so as it opens.
  - **Filter Records** (Control+F) also filters by a pattern, with its Pattern match choice; **Say Filter** (Shift+F) speaks the current filter.
- **Order Records** (Alt+O) has the same buttons as Show Columns. In any order, blank values come last, whether the order is ascending or descending. **Prime columns** comes first and is the default (the first focus, so Enter takes it): it sorts by the primary key, prime's fields, ascending. **Look columns** sorts by look's fields, the default columns. **Main columns**, **Standard columns** and **All columns** sort by those columns, ascending. **Natural order** (N) puts the records in the order they were added, by the table's own id; for a template, that is the order its source gives them, such as MusicTrail's albums genre by genre, best first. It is never the default. **Choose columns** picks the columns and the direction of each, in two lists; **Type columns** takes them separated by commas, with desc after a column for largest or latest first. When look and prime hold the same fields, one button, **Look columns**, stands for both, in Order Records and Show Columns alike. Last comes **Reverse order** (R), which turns the order in force the other way, as **Reverse Order** (Alt+Shift+O) does from the grid.

Sorting reads numbers as numbers: volume 9 comes after 7 and 6.5 even if some
values were stored as text and others as numbers. It also ignores capital
letters, so "spencer" sorts with "Spencer".

Because these only change the view, you can slice a large table down to what you need, work on it, and clear the filter to see everything again — the records were never removed.

### Choosing displayed columns

**Show Columns** (Alt+S) chooses which fields appear in the grid, and in what order. Showing only the columns you are working with keeps cell-by-cell navigation short. Its buttons are:

The dialog goes straight to its buttons. To hear which columns are shown now, press Say Shown (Shift+S) in the grid.

Each button is on its own line and names its columns in parentheses, so you hear what a choice holds before you make it: for example, **Look columns (name, country)**. A long list wraps inside its button. Alt and the button's letter still choose in one keystroke, and Shift+F1 says what the button does. Order Records lists its columns the same way.

- **Look columns** shows the default columns: look's fields, in look's order, the way each record is said, and the columns a table opens with. With no look, every main column. Enter picks it.
- **Prime columns** shows the primary key: prime's fields, in prime's order, which together make each record unique and set the default order.
- **Main columns** shows the columns about the table's subject.
- **Standard columns** shows the standard columns the table has.
- **All columns** shows every column.
- **Choose columns** opens two lists, Columns available and Columns shown, with the columns now shown already in Columns shown, so you can add or drop one; the order of Columns shown is the grid's order. Order Records uses the same dialog for a sort, as Fields available and Order of fields, with Add ascending, Add descending and Prime order.
- **Type columns** takes the column names separated by commas.

Check **Unique rows** before choosing, to see the unique rows of the columns you choose, as Unique Rows does below.

**Unique Rows** (Alt+U) shows each different set of values in the shown columns once. It is SQL's SELECT DISTINCT for the grid, and "unique" is the plainer word for "distinct". For example, show only country and press Alt+U to hear each country once. A last column, **records**, says how many records have each set of values, so the list also counts. The filter in force still applies, and the rows follow the order in force. The rows are read-only, since each stands for many records, but you can move, find, filter and export as usual. Press Alt+U again to return to the records, with their filter, order, columns and place as they were.

**Where am I, and what does this do?** Control+Slash, Control and the question mark, says where you are: in a dialog, the dialog, what it is for, the control with focus, every control and the keys; in the main window, the database, table, record, filter and order, then what the table is for. Pressed twice, it shows the same in a window you can review, followed in the main window by every command and key. Shift+F1 says what a control does: its sentence, its whole description and the keys that work in it; pressed twice, the same in a window. Speech can always be stopped with Control.

**What an item in a list holds.** In a pick list, Shift+F1 says one sentence about the item you are on, to help you decide whether to choose it. In Open View and Open Table, that is the view's or table's description: a row of defs with tbl naming it and fld and val left empty, or, when there is none, its fields. In Current Windows, it is what the window's table holds and which database it is in; in Value List and Facet Column, how many records hold the value; in Related Records and a list of fields, what the field is for.

**What each field is for.** In the record, new-record and filter forms, Shift+F1 on a field says what it is for. The sentences are rows of the database's own defs table: tbl and fld name the field, val is left empty, and descrip holds the sentence; tbl `*` covers a field of that name in every table. Edit a row of defs to change a sentence. The rows that do have a val are the choices Control+F2 offers for that field.

**What each table is for.** A defs row with tbl naming a table, and fld and val both empty, describes the table in one sentence. Shift+F1 says it in Open Table, Say Database prints it, and Where Am I pressed twice says it for the table open.

**Patterns for fields.** A field's own row in defs -- tbl and fld naming the field, val empty -- has a pattern column beside descrip. Put a .NET regular expression there, and the field's value must match it when you press OK in a record form. OK checks every field at once. If any do not fit, a message box lists each one and says why; when you close it, the first of them takes focus with its text selected, so typing replaces it. An empty value is tested too, so a pattern can make a field required: `^\s*\S` refuses a blank, and `^$|` in front of any pattern lets the field stay blank. What DbDo says on a failure is the field's description, so write the form a value takes into descrip, such as "starting with `http://` or `https://`". A field with no pattern of its own is checked against its type: a whole number, a number, a date, a yes or no, and, for a TEXTURL field such as url, a web address that begins with `https://` or `http://` and has no spaces. Filter Records checks no patterns. To set them without editing defs, use Settings, then Field Validation for This Table: one box per field, saved into defs. In a record or new-record form, **Alt+Shift+P** (P for pattern) edits the pattern of the field you are on: a small dialog shows it under the field's description, OK saves it and puts it in force at once, and an empty pattern removes it.

**Why descrip, not desc.** the defs table's column names are short so they cannot be mistaken for SQL words: tbl, fld, val. AccAudit, where this table began under the name lookups, called its description column desc, the commonest short form; but DESC is SQL's word for descending order, reserved in Access, SQL Server, MySQL and PostgreSQL, where a column of that name must be quoted in every query, and "ORDER BY desc DESC" reads as a riddle. So the column is descrip, by decision of 3 November 2026.

**What the database is for.** A defs row with tbl `*` -- every table, which is to say the database -- and fld and val empty describes the database itself; Say Database prints it as About.

**Database Overview** (Alt+D) shows the database at a glance, in a dialog you can explore and act from. It opens by itself the first time DbDo opens a database.

- **About database** (Alt+A) says what the database is for, its file and size, how many tables, views, reports and scripts it has, the table it opens on, and what you can do in it, such as open a record's web address or search by any word.
- **Tables** (Alt+T) lists each table with its records, then "opens first" for the table the database opens on, "in a window" for one you have open, and "DbDo's own" for defs, files and maps, which come last. Shift+F1 says what a table is for. Enter opens it.
- **Fields of the table chosen above** (Alt+F) lists that table's fields in DbDo's natural order, each with its kind (text line, date, web address and so on) and, when so, where it is shown and sorted: "name, text line, shown 1st". Shift+F1 says what a field holds. Enter opens the table at that field.
- **Columns shown** (Alt+C), **Order records** (Alt+O) and **Edit filter** (Alt+E) run Show Columns, Order Records and Filter Records on the chosen table, in its own window, then bring the overview back with focus on the same button, so you hear the change at once. **Initial table** (Alt+I) makes the chosen table the one the database opens on.
- **Views** (Alt+V), **Reports** (Alt+R) and **Scripts** (Alt+S) list what the database works out, writes and runs, each with its records or its table. Enter opens a view or runs a report or script; Shift+F1 says what it does. A list with nothing in it says "none".
- **Keep showing this overview when the database opens** (Alt+K) opens it each time the database opens, not just the first time. In Edit Settings, General Options has **Show the database overview the first time a database opens**, to turn the first-time overview off.

Alt+D and Alt+Shift+D, Design Database, go together: the overview reads the database, and Design Database changes it.

**Say Database** (Shift+D) says the database's file and folder, what it is for, how many tables it has, then each of your tables with its records, its sentence and the tables it relates to. DbDo's own admin tables -- defs, files and maps -- come last, after a line that says so, so you can stop listening there. The versions of SQLite and its ODBC driver are not said; the guide for developers tells where to find them. (A `*` row with a field named describes that field in every table.)

**How DbDo's dialogs name things.** Every control's name has at least two words, OK, Cancel, Help and Close aside, and its letter begins one of them. Columns are what the grid shows and arranges; fields are what a record holds, which filters and sorts work on. A filter's actions are New filter, And condition, Or condition, Edit filter, Invert filter and Clear filter wherever they appear, using the suite's words: New, as for a new record, and Edit, as for editing one. Clear filter comes last, as Reverse order is last in Order Records, since each has a key of its own from the grid. Shift+F1 on any control says what it does in one sentence.

The choice is remembered with the table. **Say Shown** (Shift+S) speaks it. Show Columns, Order Records and Filter Records are the three questions that shape what you see -- which columns, which order, which records -- and Shift with the same letter says each answer: Shift+S, Shift+O and Shift+F. (Show Columns was called Select Columns until 23 November 2026; in Windows, to select is to highlight.)

### Kinds of fields

A table has two kinds of field, and every DbDo dialog lists them in the same order. Knowing the order tells you where to find a field in Show Columns, Order Records, Filter Records and the record forms alike.

- **Main fields** come first, in the table's own order. They are about the table's subject: a contact's names and phone numbers, a station's name and country. A field ending in _id that points to a record in another table, such as category_id, is a main field too.
- **Standard fields** surround the main fields, in this order: the record's own id, added and edited first; then the main fields, in the order you would enter them; then notes, tags, url, look, prime and marked. That is the order every template's tables are built in, and the order every list of columns follows. Show Columns, Order Records and Filter Records leave look and prime out of Standard columns and All columns, since they only repeat other columns; Choose columns and Type columns still offer them. Every DbDo table has them. You type url, tags and notes. Look is a short summary that tells one record from the others, and prime is the combination of fields that must be unique in the table; DbDo figures out both from the record's main fields. DbDo keeps marked, added, edited and the id up to date by itself.

**Look and prime, in one sentence each.** Look is how a record is said, and its fields are the **default columns**: the grid shows them unless you choose others. Prime is the **primary key**: its fields, together, make each record unique, and they set the **default order**. They are fields that say what the record is, never an id: Look and Prime Fields refuses an id, and Import leaves a file's own row numbers, such as the Titanic's passengerid, out of the prime. So a person is said first name first, by look, and sorted last name first, by prime, with tiebreakers until no two records can share a place. In Show Columns, Look columns brings back the default columns and Prime columns shows the primary key; in Order Records, Prime columns brings back the default order and Look columns sorts the way records are said. A short way to hold it: look is the record's label; prime is its key. Every change to the columns, sort or filter is saved at once with the table.

Look and prime never include url, notes, tags, marked, added, edited, the record's own id, or any key made for a program to read such as a record's import key. Both say what a record is in words a person can read.

### Links read as look

A field ending in _id that points to a record in another table holds a number that means nothing to a listener. So DbDo shows and speaks that record's **look** instead, such as "Mazrui, Ali". When another record in that table has the same look, DbDo shows its **prime**, which is unique, so you can tell the two apart. You never have to hear the bare number. Sorting by a link sorts by what it shows, and Keywords, Jump and Filter Records find a link by what it shows. In a record form, the link's box shows the look too: press Control+F2, F4 or Alt+Down Arrow to pick from the linked records, or type the look or the id. DbDo stores the id. Exports to CSV and spreadsheets keep the number, so the data can come back in cleanly.

### Relationships between tables

DbDo recognizes relationships recorded in either of two ways, or both in the same database, and treats them alike:

- **Foreign keys, the traditional way.** A field holds the id of a record in another table: an order's customer, a track's album. DbDo follows a field named for a table in the singular, such as `job_id` for the `jobs` table, as the Northwind and Chinook templates name theirs. Keys declared in the database itself appear in Table Summary (Alt+T); following a declared key whose field is named differently is planned.
- **The maps table, the DbDo way.** A map links one record to another, names how they are related, and needs no table built for that one purpose.

The same commands follow both:

- **Say Whole Record** (Shift+W) ends with what the current record is related to, by foreign key and by map, each related record by its look. Records related through another record name the table they go through, such as books through authors for a book's other books by the same author. When nothing is related, nothing more is said.
- **Related Records** (Query menu) shows the same list in a window.
- **Say Related** (Shift+Enter) says where Enter would take you, without moving: each related table, with how many records it holds for the current one.
- **Related Tables** (Enter) follows a relationship into the related records in another table, opening them filtered to the record you came from. When there is more than one, you choose from a list that says what each holds, such as "actions (3 records via interview)": the table, how many of its records relate to this one, and how they relate. Shift+F1 on a choice says what its table holds.
- **Say Parent** (Shift+Backspace) says where Backspace would take you, without moving: the table and record you came from, or, in a window you did not enter from another, the records the current one points to.
- **Exit Child Table** (Backspace) returns to the record you came from; **Exit to Root Table** (Alt+Backspace) returns all the way up a chain.

### Adding related records

New Record (Control+N) and New Copy (Control+Shift+N) work in every window, however you reached its table. When the window holds related records, a new record starts out related the same way, so it stays in the window:

- **By a link field.** In a window opened from a contact, a new record's contact_id starts as that contact, shown as its look. Press Control+F2 in the field to pick another. If you pick another, DbDo says the record now belongs elsewhere, since this window lists only the first contact's records. A window you filtered to one linked record, such as author_id = 17, starts new records the same way.
- **By a map.** In a window opened through a map, such as events via presents, DbDo adds the map that links the new record to the record you came from, and says so.
- **Through another table.** In a window opened two steps away, such as locations via events, DbDo cannot tell which record in the middle to use. It adds the record and says it is not linked yet.

A related table with no records yet still opens, so you can add the first one. Related Tables also offers a map kind that other records of the table use but this one does not yet, with a count of 0, so its first such link can be made the same way.

In any record form, a link field shows the linked record's look, Control+F2 picks another, and Edit Cell on a link column works the same way.

A map names each record by its table and its prime, not its number, so a link still holds after a merge or an export, when the numbers change. Two small triggers on each table keep links whole as you work: when you edit a field that is part of a record's prime, its links follow the new prime, and when you delete a record, its links go with it. DbDo adds these triggers to every table it makes, and every template carries them.

This is how you walk a database -- from an order to its line items, from a person to the jobs they are a contact for -- entirely by keyboard, with each step announced.

---

## Part 3 — Asking, analyzing, producing and automating

DbDo has many ways to work with data, and each has one job. Pick by what you want to do.

### To ask a question

- **Filter Records** (Control+F) shows only the records that meet a condition, with no SQL: text in any field, or a value in each column. Its choices include **Pattern match**, which keeps the records whose field under the cursor matches a regular expression, **Value list**, which lists that field's values with their counts, most common first, and keeps the records holding the one you pick, and **Duplicates**, which keeps the records whose field holds a value another record holds too, ignoring case, ordered so each set of copies is heard together. Every way to filter is a choice here, so each can be joined to another by And or Or, edited or inverted like the rest.
- **Query** (Control+Q) asks in **SQL**, the database's own language, for answers no single command gives: counts by group, averages, records joined from several tables. The answer opens as a table you move through like any other. **Query History** (Alt+Shift+Q) asks a recent question again.
- **Chat about Table** (Shift+F12) asks in plain words, of a model on this computer, so the records are not sent anywhere.
- **Evaluate Expression** (Control+Equals) works out a single calculation -- 2+2*10, a date plus 30 days -- and says the answer.
- **The dot prompt** (Control+GraveAccent) takes the same commands and short SQL typed as lines, for people who think in commands.

### To analyze what you see

Two commands analyze the grid: **Generate Statistics** (Alt+Shift+S) for reports you read, and **Generate Graphics** (Alt+Shift+G) for charts you hand to sighted colleagues. Both open the same dataset dialog, with four choices:

- **Which columns** (Alt+C): the current column, the shown columns (the usual start), or all columns, hidden ones too.
- **Which records** (Alt+R): all records in view, the marked records (offered, and chosen first, when some are marked), or the current record. This takes the place of the Marked or Current question.
- **Arrange** (Alt+A): by column, where each column is a variable and the records are its values -- the usual way -- or by row, where each record is a series across the columns, such as a record holding twelve months. By row lets you sum up or draw the current record alone.
- **Kind** (Alt+K): what to make. Generate Graphics adds **Drawn by** (Alt+D): Python or Excel.

Every report and chart starts with its takeaway, then the details.

Generate Statistics offers these kinds:

- **Profile,** the first: one line per column, so you can arrow through the whole table's shape. Each line gives the column's kind, how full it is, and its range and middle, its span of dates, its yes count, or its number of different values and the most common one. Columns blank in every record are listed together at the end.
- **Summary:** each chosen column's range, middle and spread, and values far outside the rest. Arranged by row, each record's total, average and middle, and which column is highest and lowest.
- **Frequency:** how many records hold each value of one column, or each combination of several, with a running percentage.
- **Group:** a number column totalled and averaged for each value of another column, or for each year, month, weekday, day or hour of a date. Hour is offered when the dates carry a time, and the time is taken as written, so a time zone after it does not shift it. A yes-or-no column kept as 0 and 1, such as survived, can be averaged too: its average is the share that are 1.
- **Relation:** how strongly each pair of number columns rises and falls together, and the straight line that best fits the strongest pair. A numbering, such as a record number, is left out. Last comes where the strongest pair's points fall: each column's range split into four equal parts, and one line for each quarter of the second column, highest first, counting the points across the quarters of the first, lowest first. It tells you where the points cluster, the way a sighted reader sees it on a scatter plot.
- **Cross-tab:** one column by another. **Count records** counts the records holding each pair of values. **Average a number**, offered when there is a number column besides the two, gives the average of that column for each pair -- the average fare for each sex and class, say -- then each row's average, each column's average and the overall average, the takeaway first. This is the table pandas calls a pivot table. Numbers among the values read in number order: class 1, 2, 3.

Generate Graphics offers a bar chart (how often each value occurs), a Pareto chart (the same, largest first, with the running share), a pie chart (the split of a yes-or-no column), a histogram (how a number column spreads), a whisker plot (the middle and range of each number column), a scatter plot (one number column against another, with the line that fits), a line chart and a date chart (records by month, year or season). When a date column is among the columns chosen, the line chart draws each number column across its dates, in time order, and its page names the highest and lowest of each line and when they came. Arranged by row, the bar and line charts draw each record across its number columns, up to eight records. Each chart's web page says what the chart shows before its numbers: the kind of chart, each axis with the values marked on it, and what is drawn in words that fit the kind, such as each box of a whisker plot with its middle, box, whiskers and outliers. A scatter plot's page adds a table of where its points fall.

Drawn by Python, a chart is four files in Documents, DbDo Charts, named for the table, the chart and the time:

- **A web page** with the takeaway sentence, the picture with the same sentence as its description, what the chart shows in words, and the numbers as a table.
- **A picture,** as PNG for a message or a slide, and SVG for print.
- **An Excel workbook** with the numbers and a real Excel chart a colleague can restyle, then every record used. Excel is not needed to make it.

DbDo says the takeaway, then offers to open the page, the workbook or the folder. The colors are chosen so that a reader with a color vision difference can tell them apart. Python and its free chart packages (pandas, matplotlib, seaborn and openpyxl) install themselves when first needed; if they cannot, DbDo offers the installer, or Excel. Drawn by Excel, the chart opens in Excel as before 21 November 2026, from every record in view, and needs Microsoft Office.

Filter and order first to shape the grid, then report on exactly what you see.

### Views: dashboards inside a database

A **view** is a table the database computes each time you open it. It holds no records of its own. It counts, totals and ranks the records in the real tables, often across several tables through their links. Think of it as a dashboard built into the database: open it, and the answer is already there, largest first.

Press **Open View** (Control+Shift+T) to choose one. The list gives each view's name and a sentence on what it shows, and the view opens in a window of its own. A few examples from the databases that come with DbDo:

- **Beatles: songs by band member** -- each Beatle with the songs he wrote, the recordings he sang lead on, and the recordings he is credited on. **Songwriting partnerships** counts the songs each pair of writers wrote together.
- **The awards databases: wins by prize**, **wins by decade** and **winners of several prizes**.
- **chinook and northwind: sales by country, genre, category, customer and employee**, the classic reports for these sample stores.
- **DescribedFilms: films by service** -- each service with how many described films it offers. **Films on most services** ranks the films offered by the most services.
- **WCAG: criteria by principle and level** -- how many success criteria each principle has at levels A, AA and AAA. **Techniques by criterion** counts the sufficient, advisory and failure techniques for each one.

**A view only reads.** Its window lets you read, move, search, filter, order, count, chart, copy, export and print, as in any table. Commands that would change records or the database's design, such as Edit Record, Delete Record, Replace, the marking keys, Import Data and Calculate Column, are off in a view's window, and their keys say why. To change what a view shows, change the records in its tables; the view shows the change the next time it opens.

**Every view, by database, with its reports and scripts.** Each database that comes with DbDo is a small tour of DbDo: it carries at least one view, one report, one script, one statistics example and one graphics example, inside its one file. The list below is written by the build from the databases themselves, so it names exactly what each one carries. Inside DbDo, Say Database (Shift+D) names a database's views with what each shows, Where Am I (Control+Slash) says how many there are, and Open View (Control+Shift+T) lists them; Run Report (Alt+Shift+R) lists its reports, and Invoke Script (Alt+V) its scripts.

The scripts whose names begin with Statistics and Graphics are the examples. Each opens a table and runs Generate Statistics or Generate Graphics with its choices already made, such as a Summary of WCAG's words or a Bar chart of RadioTrail's codecs, so you can hear or see what each command does before you try it yourself. Open one with Edit Script (Alt+Shift+V) to change the kind or the column. A report likewise opens its own table, or view, when you run it.

<!-- views list begins: written by scripts\templateViews.py --doc; edit there, not here -->

**ACBResolutions** (7 views):

- **most cited resolutions** -- The resolutions later ones name by number, with how many name them, most first.
- **resolutions by action** -- Each action a resolution takes, such as urge, commend or call upon, with how many take it, most first.
- **resolutions by status** -- Each status, such as adopted or failed, with how many resolutions have it.
- **resolutions by topic** -- Each topic with how many resolutions are about it, and the first and last year, most first.
- **resolutions by year** -- Each convention year with its place and how many resolutions it adopted or not, and their words, latest first.
- **resolutions without topic** -- The resolutions whose words match none of the topics, for a curator to place, newest first.
- **topics by decade** -- Each decade with how many resolutions it has on each of the five largest topics, latest first.
- Reports, for Run Report (Alt+Shift+R): Latest Resolutions, Marked Resolutions.
- Scripts, for Invoke Script (Alt+V): Commendations, Find Braille, Graphics Action Bar Chart, Latest Convention, Most Cited, Statistics Words Summary, Technology.

**AccessICT** (3 views):

- **publications by size** -- Every publication from longest to shortest, with its words and headings.
- **topics by publications** -- Each topic with how many publications are about it and how many mention it, most first.
- **words by kind** -- Each kind of publication with how many there are and their words, most words first.
- Reports, for Run Report (Alt+Shift+R): Words By Kind.
- Scripts, for Invoke Script (Alt+V): By Topic, Checklists, Graphics Kind Bar Chart, Screen Reader Testing, Statistics Words Summary.

**AliMazrui** (3 views):

- **publications by size** -- Every publication from longest to shortest, with its words and headings.
- **topics by publications** -- Each topic with how many publications are about it and how many mention it, most first.
- **words by kind** -- Each kind of publication with how many there are and their words, most words first.
- Reports, for Run Report (Alt+Shift+R): Words By Kind.
- Scripts, for Invoke Script (Alt+V): By Topic, Family Newsletters, Graphics Kind Bar Chart, Poems, Statistics Words Summary, Triple Heritage.

**AmericanPlaces** (13 views):

- **counties by population** -- Each county with its state and people, most people first.
- **counties by state** -- Each state with how many counties it has, their people and their largest county, most counties first.
- **largest place by state** -- Each state with its largest place by people, and that place's share of the state's people.
- **neighbors of large places** -- Each of the larger places with its nearest places and how far and which way, largest first.
- **places by kind** -- Each kind of place, such as city, town or census-designated place, with how many there are, most first.
- **places by land** -- The 500 places with the most land, largest first, with their people per square mile.
- **places by population** -- Each place the Census Bureau estimates, with its state, kind and people, most people first.
- **places by state** -- Each state with how many places it has, most first.
- **places most alone** -- Each place with no other place's center within 30 miles, by state.
- **places most crowded** -- The 500 places with the most people per square mile, among places of 1,000 people or more.
- **states by population** -- Each state with its people, land and people per square mile, most people first.
- **states by water** -- Each state with its water area and the share of its area that is water, wettest first.
- **zips by state** -- Each state with how many ZIP code areas it has and their land, most areas first.
- Reports, for Run Report (Alt+Shift+R): Largest Places.
- Scripts, for Invoke Script (Alt+V): Big Cities, Graphics Kind Bar Chart, Near Seattle, Places In A Box, Statistics Population Summary, Zip Lookup.

**ArtAwards** (6 views):

- **winners of several prizes** -- The winners of more than one different prize, with the prizes, most prizes first.
- **wins by artist** -- Each artist, with the number of wins, the first and last year, and the prizes, most wins first.
- **wins by country** -- Each country with how many artists won and how many wins they have, most wins first.
- **wins by decade** -- Each decade with how many wins and how many different winners it has, latest first.
- **wins by medium** -- Each medium with how many artists won and how many wins they have, most wins first.
- **wins by prize** -- Each prize with how many wins it has, how many different winners, and the years it covers, most wins first.
- Reports, for Run Report (Alt+Shift+R): Wins By Year.
- Scripts, for Invoke Script (Alt+V): Find Artist, Graphics Country Bar Chart, Multiple Wins, Prize Counts, Recent Wins, Statistics Born Summary, Wins by Year.

**Beatles** (10 views):

- **concerts by country** -- Each country with how many concerts the Beatles played there and the first and last date, most first.
- **events by year** -- Each year with its concerts, recording sessions, broadcasts, releases and milestones.
- **lead vocals by singer** -- Each singer with how many recordings they sang lead on and how many different songs, most first.
- **sessions by song** -- Each song with how many recording sessions worked on it and the first and last session date, most sessions first.
- **solo songs by writer** -- Each person with how many songs they wrote alone, without a co-writer, most first.
- **songs by band member** -- Each Beatle with the songs he wrote or co-wrote, the recordings he sang lead on, and the recordings he is credited on.
- **songs by releases** -- Each song with how many release tracks present it and on how many releases, most released first.
- **songs without writer** -- The songs no person is linked to as writer, so the credits can be completed.
- **songwriting partnerships** -- Each pair of people who wrote songs together, with how many, most first: Lennon and McCartney lead.
- **studio credits by person** -- Each producer and engineer with how many recordings they produced and engineered, most first.
- Reports, for Run Report (Alt+Shift+R): Marked Songs, Reference Shelf, Timeline.
- Scripts, for Invoke Script (Alt+V): Abbey Road Side Order, George Harrison Songs, Graphics Category Bar Chart, January 1969, Largest Track Lists, Latest Releases, Playable Songs, Search Recording Credits, Statistics Category Frequency, This Week in History.

**BestBooks2026** (14 views):

- **awards by writer** -- Each writer with awards, with the awards Wikidata lists, the most decorated first.
- **books by ebook access** -- Each kind of e-book access Open Library reports, such as for print-disabled readers, with how many books have it.
- **books by genre** -- Each genre, such as Mystery or Nonfiction, with how many of the year's best books are in it, most first.
- **books by length** -- Each book with its page count, longest first.
- **books by list** -- Each list with how many books it chose, most first.
- **books by publisher** -- Each publisher with how many of the year's best books it published, most first.
- **books by status** -- Each reading status you have set, with how many books have it.
- **books most recommended** -- Each book with its ranking points, the lists that chose it and a search for it on Amazon, the highest ranked first.
- **books on most lists** -- Each book with how many lists chose it, most first.
- **books with writers** -- Each book with its writers and what each writer is known for.
- **books without catalog match** -- Each book without a recorded Open Library match; a missing match is not evidence of unavailability.
- **translated books** -- Each translated book with its translator, by title.
- **where to get books** -- Each book with recorded format evidence, its e-book access and library or audiobook searches.
- **writers by country** -- Each country the writers are citizens of, with how many writers, most first.
- Reports, for Run Report (Alt+Shift+R): Best Books of 2026, Reading List.
- Scripts, for Invoke Script (Alt+V): Accessible Editions, Graphics Genre Bar Chart, Listed Digital Editions, On Both Publications, Ranked Lists, Statistics Year Summary, Translated Books, Want to Read, Writers With Awards.

**BlindCreations** (7 views):

- **apps by category** -- Each category of app with how many apps it has, most first.
- **apps by platform** -- Each platform with how many apps run on it, most first.
- **apps without creator** -- The apps no creator is linked to as developer, so the link can be added.
- **books by category** -- Each category of book with how many books it has, most first.
- **books by year** -- Each year with how many books by blind authors it has, most first.
- **creators without works** -- The creators linked to no app, book or presentation.
- **works by creator** -- Each creator with how many apps, books and presentations they made, most works first.
- Reports, for Run Report (Alt+Shift+R): App List.
- Scripts, for Invoke Script (Alt+V): Apps By Platform, Graphics Platform Bar Chart, Kindle Books, Statistics Platform Frequency.

**BlindSkills** (4 views):

- **lessons by category** -- Each category with how many lessons it has, most first.
- **lessons by medium** -- Each medium, such as audio or video, with how many lessons use it, most first.
- **lessons by presenter** -- Each presenter with how many lessons they give and their total hours, most lessons first.
- **lessons by skill** -- Each skill with how many lessons teach it and their total hours, most lessons first.
- Reports, for Run Report (Alt+Shift+R): Practice List, Skills Handbook.
- Scripts, for Invoke Script (Alt+V): Audio Lessons, Graphics Skill Bar Chart, Skill Index, Statistics Minutes Summary, Structured Discovery, With Transcripts.

**BlindVibeCoding** (7 views):

- **guidelines by practice** -- Each guideline with how many prompts and files put it into practice and how many workflows use it, most first.
- **guidelines without practice** -- The guidelines no prompt or file puts into practice yet: room for a new prompt.
- **prompts by task** -- Each kind of work the prompts ask for, with how many prompts and words, most first.
- **records by workflow** -- Each workflow with how many prompts, skills, files, guidelines and resources its steps use.
- **resources by category** -- Each group of resources with how many are in it, most first.
- **skills by publisher** -- Each publisher of skills with how many skills it has, how many are kept here in full, and their licenses, most first.
- **skills by topic** -- Each subject group of skills with how many skills are in it, most first.
- Reports, for Run Report (Alt+Shift+R): Guideline Card, Prompt Book, Workflow Guide.
- Scripts, for Invoke Script (Alt+V): Beginner Resources, Find Keyboard, Graphics Task Bar Chart, Homer Skills, Prompts with Answers, Statistics Words Summary, Windows Prompts, Workflow Steps.

**BookAwards** (8 views):

- **creators by country** -- Each country with how many of the creators of winning books are its citizens, most first.
- **winners of several prizes** -- The winners of more than one different prize, with the prizes, most prizes first.
- **winning books by creator** -- Each creator with how many winning books they made, and their roles, most first.
- **wins by author** -- Each author with how many books won and how many wins they have, most wins first.
- **wins by book** -- Each book, with the number of wins, the first and last year, and the prizes, most wins first.
- **wins by decade** -- Each decade with how many wins and how many different winners it has, latest first.
- **wins by genre** -- Each genre with how many books won and how many wins they have, most wins first.
- **wins by prize** -- Each prize with how many wins it has, how many different winners, and the years it covers, most wins first.
- Reports, for Run Report (Alt+Shift+R): Wins By Year.
- Scripts, for Invoke Script (Alt+V): Find Book, Graphics Genre Bar Chart, Multiple Wins, Prize Counts, Recent Wins, Statistics Year Summary, Wins by Year.

**BookTrail** (5 views):

- **books by author** -- Each author with how many of their books are here, most first.
- **books by format** -- Each format, such as audio or braille, with how many books are in it, most first.
- **books by genre** -- Each genre with how many books it has, most first.
- **books by status** -- Each reading status with how many books have it, most first.
- **books read by year** -- Each year with how many books were finished in it and their pages, latest first.
- Reports, for Run Report (Alt+Shift+R): Reading Log.
- Scripts, for Invoke Script (Alt+V): Graphics Status Bar Chart, Reading By Year, Reading List, Statistics Status Frequency.

**chinook** (5 views):

- **sales by artist** -- Each artist with how many of their tracks were sold and the sales, highest first.
- **sales by country** -- Each country with its customers, invoices, total sales and average order, highest sales first.
- **sales by customer** -- Each customer with their invoices and total spent, highest first.
- **sales by employee** -- Each support employee with their customers and those customers' total sales, highest first.
- **sales by genre** -- Each genre with how many tracks were sold and the sales, highest first.
- Reports, for Run Report (Alt+Shift+R): Sales By Employee.
- Scripts, for Invoke Script (Alt+V): Graphics Milliseconds Histogram, Statistics Milliseconds Summary, Tracks Top Milliseconds.

**ContactTrail** (4 views):

- **birthdays by month** -- Every contact with a birthday, by month and day, so the year's birthdays read in order.
- **contacts by enterprise** -- Each employer or organization with how many contacts work there, most first.
- **contacts by group** -- Each group with how many contacts are in it, most first.
- **contacts by state** -- Each state with how many contacts live in it, most first.
- Reports, for Run Report (Alt+Shift+R): Address Book.
- Scripts, for Invoke Script (Alt+V): Emergency Contacts, Graphics State Bar Chart, Group Roster, Import Outlook Contacts, Phone List, Statistics State Frequency.

**DescribedFilms** (5 views):

- **films by rating** -- Each rating, such as PG-13 or TV-MA, with how many described films have it, most first.
- **films by service** -- Each service with how many described films it offers and how many have a synthetic voice, most films first.
- **films by year** -- Each year of release with how many described films it has, latest first.
- **films on most services** -- Each film with how many services offer it described, most services first.
- **films without offers** -- The films with no offer from any service, so where to watch them is unknown.
- Reports, for Run Report (Alt+Shift+R): Watch List.
- Scripts, for Invoke Script (Alt+V): Documentaries, Free To Watch, Graphics Rating Bar Chart, Newest, Services Count, Statistics Rating Frequency.

**DisabilityEmployment** (3 views):

- **conditions by publications** -- Each disability or condition with how many guides are about it and how many publications mention it, most first.
- **publications by size** -- Every publication from longest to shortest, with its words and headings.
- **words by kind** -- Each kind of publication with how many there are and their words, most words first.
- Reports, for Run Report (Alt+Shift+R): Words By Kind.
- Scripts, for Invoke Script (Alt+V): Accommodation Series, By Agency, Graphics Kind Bar Chart, Hiring, Job Seekers, Statistics Words Summary.

**Doors** (6 views):

- **concerts by year** -- Each year with how many concerts and festivals the band played, and where the first was.
- **members and their work** -- Each member of the band with the songs they wrote or co-wrote and the recordings they are credited on.
- **releases by decade** -- Each decade with how many albums, singles and EPs came out, and how many tracks they hold.
- **releases by producer** -- Each producer with how many releases they produced and the years they span, most first.
- **songs by writer** -- Each writer with how many songs here they wrote or co-wrote, most first.
- **songwriting partnerships** -- Each pair of people who wrote songs together, with how many, most first.
- Reports, for Run Report (Alt+Shift+R): Marked Songs, Studio Albums.
- Scripts, for Invoke Script (Alt+V): Concerts, Graphics Kind Bar Chart, Jim Morrison Songs, Live Albums, Longest Tracks, Members, Most Recorded Songs, Paul Rothchild Productions, Playable Songs, Statistics Track Count Summary, Studio Albums.

**Eagles** (6 views):

- **concerts by year** -- Each year with how many concerts and festivals the band played, and where the first was.
- **members and their work** -- Each member of the band with the songs they wrote or co-wrote and the recordings they are credited on.
- **releases by decade** -- Each decade with how many albums, singles and EPs came out, and how many tracks they hold.
- **releases by producer** -- Each producer with how many releases they produced and the years they span, most first.
- **songs by writer** -- Each writer with how many songs here they wrote or co-wrote, most first.
- **songwriting partnerships** -- Each pair of people who wrote songs together, with how many, most first.
- Reports, for Run Report (Alt+Shift+R): Marked Songs, Studio Albums.
- Scripts, for Invoke Script (Alt+V): Bill Szymczyk Productions, Concerts, Glyn Johns Productions, Graphics Kind Bar Chart, Henley Frey Songs, Live Albums, Longest Tracks, Members, Most Recorded Songs, Playable Songs, Statistics Track Count Summary, Studio Albums.

**FilmAwards** (8 views):

- **creators by country** -- Each country with how many of the creators of winning films are its citizens, most first.
- **winners of several prizes** -- The winners of more than one different prize, with the prizes, most prizes first.
- **winning films by creator** -- Each creator with how many winning films they made, and their roles, most first.
- **wins by country** -- Each country with how many films won and how many wins they have, most wins first.
- **wins by decade** -- Each decade with how many wins and how many different winners it has, latest first.
- **wins by director** -- Each director with how many films won and how many wins they have, most wins first.
- **wins by film** -- Each film, with the number of wins, the first and last year, and the prizes, most wins first.
- **wins by prize** -- Each prize with how many wins it has, how many different winners, and the years it covers, most wins first.
- Reports, for Run Report (Alt+Shift+R): Wins By Year.
- Scripts, for Invoke Script (Alt+V): Find Film, Graphics Country Bar Chart, Multiple Wins, Prize Counts, Recent Wins, Statistics Year Summary, Wins by Year.

**JobTrail** (5 views):

- **actions by job** -- Each job with how many actions were taken on it, how many are done, and the latest date, most recent first.
- **actions by kind** -- Each kind of action, such as an application or interview, with how many there are and how many are done.
- **actions by month** -- Each month with how many job-search actions were taken and how many count toward a requirement, latest first.
- **jobs by source** -- Each source of job leads with how many jobs came from it, most first.
- **jobs by status** -- Each status, such as applied or interviewing, with how many jobs have it, most first.
- Reports, for Run Report (Alt+Shift+R): Application History, Contact Directory, Follow Up Schedule, Interview Preparation, Other Activity, Pipeline Summary, Work Search Record.
- Scripts, for Invoke Script (Alt+V): Accommodation Requests, Add Job from Posting, Ats Experience, Concerns, Disclosure By Job, Graphics Status Bar Chart, Import Outlook Contacts, Neglected Contacts, Stale Applications, Statistics Status Frequency, Today, Weekly Count.

**JournalismAwards** (5 views):

- **winners of several prizes** -- The winners of more than one different prize, with the prizes, most prizes first.
- **wins by country** -- Each country with how many journalists won and how many wins they have, most wins first.
- **wins by decade** -- Each decade with how many wins and how many different winners it has, latest first.
- **wins by journalist** -- Each journalist, with the number of wins, the first and last year, and the prizes, most wins first.
- **wins by prize** -- Each prize with how many wins it has, how many different winners, and the years it covers, most wins first.
- Reports, for Run Report (Alt+Shift+R): Wins By Year.
- Scripts, for Invoke Script (Alt+V): Find Journalist, Graphics Country Bar Chart, Multiple Wins, Prize Counts, Recent Wins, Statistics Born Summary, Wins by Year.

**LedZeppelin** (9 views):

- **concerts by year** -- Each year with how many concerts and festivals the band played, and where the first was.
- **events by category** -- Each kind of event, such as concerts or recording sessions, with how many there are, most first.
- **members and their work** -- Each member of the band with the songs they wrote or co-wrote and the recordings they are credited on.
- **releases by decade** -- Each decade with how many albums, singles and EPs came out, and how many tracks they hold.
- **releases by producer** -- Each producer with how many releases they produced and the years they span, most first.
- **songs by writer** -- Each writer with how many songs here they wrote or co-wrote, most first.
- **songs with official videos** -- The songs an official video presents, with how many videos each has, most first.
- **songwriting partnerships** -- Each pair of people who wrote songs together, with how many, most first.
- **videos by category** -- Each kind of official video, such as music videos or live performances, with how many there are, most first.
- Reports, for Run Report (Alt+Shift+R): Marked Songs, Studio Albums.
- Scripts, for Invoke Script (Alt+V): Concerts, Graphics Category Bar Chart, Jimmy Page Productions, Live Albums, Longest Tracks, Members, Most Recorded Songs, Page Plant Songs, Playable Songs, Statistics Category Frequency, Studio Albums.

**LifeSkills** (4 views):

- **resources by format** -- Each format, such as podcast or video, with how many resources are in it, most first.
- **resources by path** -- Each learning path with how many resources it includes and their total minutes.
- **resources by publisher** -- Each publisher with how many resources come from it, most first.
- **resources by topic** -- Each topic with how many resources cover it, most first.
- Reports, for Run Report (Alt+Shift+R): Marked Sources, Practice Paths.
- Scripts, for Invoke Script (Alt+V): Compare Planning, Find Listening, Government Guidance, Graphics Format Bar Chart, Research and Practice, Statistics Seconds Summary, With Playback.

**MichaelJackson** (5 views):

- **events by category** -- Each category of event with how many there are, most first.
- **events by place** -- Each place with how many events happened there, most first.
- **events by year** -- Each year with how many events it has, by category.
- **performances by person** -- Each person with how many events they performed at, most first.
- **works by director** -- Each director with the films and videos they directed, most first.
- Reports, for Run Report (Alt+Shift+R): Marked Songs, Studio Albums.
- Scripts, for Invoke Script (Alt+V): Graphics Category Bar Chart, Jackson 5 Years, Longest Tracks, Most Recorded Songs, Music Videos, Official Videos, Playable Songs, Quincy Jones Productions, Songs He Wrote, Statistics Category Frequency, Studio Albums, Tour Dates.

**MLB** (12 views):

- **ballplayers by debut decade** -- Each decade with how many players first played in it.
- **career hits** -- The 500 players with the most hits in their careers, most first.
- **career home runs** -- The 500 players with the most home runs in their careers, most first.
- **career saves** -- The 500 pitchers with the most saves in their careers, most first.
- **career stolen bases** -- The 500 players with the most stolen bases in their careers, most first.
- **career strikeouts** -- The 500 pitchers with the most strikeouts in their careers, most first.
- **career wins** -- The 500 pitchers with the most wins in their careers, most first.
- **franchise records** -- Each franchise with its seasons, wins, losses, pennants and World Series titles, most titles first.
- **hall of famers** -- Everyone the Hall of Fame has inducted, latest first, with how they were elected.
- **most valuable players** -- Every Most Valuable Player award, latest first, by league.
- **season home runs** -- The 500 most home runs anyone hit in one season, most first.
- **world series winners** -- Every World Series, latest first, with the winner, the loser and the games.
- Reports, for Run Report (Alt+Shift+R): Ballplayers By Debut Decade.
- Scripts, for Invoke Script (Alt+V): Fielders Position Counts, Graphics Position Bar Chart, Statistics Year Summary.

**MusicAwards** (8 views):

- **creators by country** -- Each country with how many of the creators of winning recordings are its citizens, most first.
- **winners of several prizes** -- The winners of more than one different prize, with the prizes, most prizes first.
- **winning recordings by creator** -- Each creator with how many winning recordings they made, and their roles, most first.
- **wins by artist** -- Each artist with how many recordings won and how many wins they have, most wins first.
- **wins by decade** -- Each decade with how many wins and how many different winners it has, latest first.
- **wins by genre** -- Each genre with how many recordings won and how many wins they have, most wins first.
- **wins by prize** -- Each prize with how many wins it has, how many different winners, and the years it covers, most wins first.
- **wins by recording** -- Each recording, with the number of wins, the first and last year, and the prizes, most wins first.
- Reports, for Run Report (Alt+Shift+R): Wins By Year.
- Scripts, for Invoke Script (Alt+V): Find Recording, Graphics Genre Bar Chart, Multiple Wins, Prize Counts, Recent Wins, Statistics Year Summary, Wins by Year.

**MusicTrail** (6 views):

- **albums by decade** -- Each decade with how many of the albums here came out in it and their average rating.
- **albums by genre** -- Each genre with how many albums it has, most first.
- **albums by performer** -- Each performer with how many of the albums here they recorded and their best rank, most albums first.
- **albums without performer** -- The albums no performer is linked to as recording them.
- **band members by band** -- Each band with its members, from the member_of maps.
- **performers by nationality** -- Each nationality with how many performers have it, most first.
- Reports, for Run Report (Alt+Shift+R): Listening List.
- Scripts, for Invoke Script (Alt+V): Albums By Decade, Graphics Genre Bar Chart, Statistics Year Summary, Top 5 By Genre.

**NFBResolutions** (7 views):

- **most cited resolutions** -- The resolutions later ones name by number, with how many name them, most first.
- **resolutions by action** -- Each action a resolution takes, such as urge, commend or call upon, with how many take it, most first.
- **resolutions by status** -- Each status, such as adopted or failed, with how many resolutions have it.
- **resolutions by topic** -- Each topic with how many resolutions are about it, and the first and last year, most first.
- **resolutions by year** -- Each convention year with its place and how many resolutions it adopted or not, and their words, latest first.
- **resolutions without topic** -- The resolutions whose words match none of the topics, for a curator to place, newest first.
- **topics by decade** -- Each decade with how many resolutions it has on each of the five largest topics, latest first.
- Reports, for Run Report (Alt+Shift+R): Latest Resolutions, Marked Resolutions.
- Scripts, for Invoke Script (Alt+V): Commendations, Find Braille, Graphics Action Bar Chart, Latest Convention, Most Cited, Statistics Words Summary, Technology.

**northwind** (5 views):

- **products above average price** -- The products priced above the average, most expensive first.
- **sales by category** -- Each category with its products, units sold and sales after discount, highest first.
- **sales by customer** -- Each customer with their orders and sales after discount, highest first.
- **sales by employee** -- Each employee with the orders they took and their sales after discount, highest first.
- **sales by product** -- Each product with units sold and sales after discount, highest first.
- Reports, for Run Report (Alt+Shift+R): Products Above Average Price.
- Scripts, for Invoke Script (Alt+V): Graphics Unit Price Histogram, NorthwindRowCounts, RecentOrders, Statistics Unit Price Summary.

**OpenGov** (3 views):

- **publications by size** -- Every publication from longest to shortest, with its words and headings.
- **topics by publications** -- Each topic with how many publications are about it and how many mention it, most first.
- **words by kind** -- Each kind of publication with how many there are and their words, most words first.
- Reports, for Run Report (Alt+Shift+R): Words By Kind.
- Scripts, for Invoke Script (Alt+V): Graphics Kind Bar Chart, Pubs Kind Counts, Statistics Words Summary.

**OpenKnowledge** (3 views):

- **collections by category** -- Each group of collections, such as textbooks or museum collections, with how many it holds, most first.
- **collections by terms** -- Each kind of terms, from no conditions to choosing the open items, with how many collections ask it, most first.
- **collections with no conditions** -- The collections whose material may be used any way at all, public domain or CC0, by group.
- Reports, for Run Report (Alt+Shift+R): Collections By Terms.
- Scripts, for Invoke Script (Alt+V): Graphics Terms Bar Chart, Least Conditions, Statistics Terms Frequency.

**Queen** (9 views):

- **concerts by year** -- Each year with how many concerts and festivals the band played, and where the first was.
- **events by category** -- Each kind of event, such as concerts or recording sessions, with how many there are, most first.
- **members and their work** -- Each member of the band with the songs they wrote or co-wrote and the recordings they are credited on.
- **releases by decade** -- Each decade with how many albums, singles and EPs came out, and how many tracks they hold.
- **releases by producer** -- Each producer with how many releases they produced and the years they span, most first.
- **songs by writer** -- Each writer with how many songs here they wrote or co-wrote, most first.
- **songs with official videos** -- The songs an official video presents, with how many videos each has, most first.
- **songwriting partnerships** -- Each pair of people who wrote songs together, with how many, most first.
- **videos by category** -- Each kind of official video, such as music videos or live performances, with how many there are, most first.
- Reports, for Run Report (Alt+Shift+R): Marked Songs, Studio Albums.
- Scripts, for Invoke Script (Alt+V): Concerts, Freddie Mercury Songs, Graphics Category Bar Chart, Live Albums, Longest Tracks, Members, Most Recorded Songs, Playable Songs, Roy Thomas Baker Productions, Statistics Category Frequency, Studio Albums.

**RadioTrail** (6 views):

- **stations by codec** -- Each audio codec, such as MP3 or AAC, with how many stations stream in it, most first.
- **stations by country** -- Each country with how many stations it has and their votes and clicks, most stations first.
- **stations by format** -- Each format, such as news or country music, with how many stations have it, most first.
- **stations by language** -- Each language with how many stations broadcast in it, most first.
- **stations by state** -- Each state or province with how many stations it has, for the countries that give one, most first.
- **stations without stream** -- The stations with no stream url, so they cannot be played from DbDo.
- Reports, for Run Report (Alt+Shift+R): Favorites Guide, Favorites Playlist, Most Played.
- Scripts, for Invoke Script (Alt+V): English Around the World, Game Day, Graphics Codec Bar Chart, Most Voted, News and Talk, Statistics Votes Summary.

**RecipeTrail** (5 views):

- **ingredients by recipes** -- Each ingredient with how many recipes use it, most used first.
- **recipes by course** -- Each course, such as main or dessert, with how many recipes it has.
- **recipes by cuisine** -- Each cuisine with how many recipes it has and their average total minutes.
- **recipes by ingredient count** -- Every recipe with how many ingredients it uses, fewest first.
- **recipes by total time** -- Every recipe from quickest to slowest, with its preparation, cooking and total minutes.
- Reports, for Run Report (Alt+Shift+R): Cookbook.
- Scripts, for Invoke Script (Alt+V): Graphics Cuisine Bar Chart, Quick Meals, Recipe Ingredients, Shopping List, Statistics Cook Minutes Summary.

**RollingStones** (6 views):

- **concerts by year** -- Each year with how many concerts and festivals the band played, and where the first was.
- **members and their work** -- Each member of the band with the songs they wrote or co-wrote and the recordings they are credited on.
- **releases by decade** -- Each decade with how many albums, singles and EPs came out, and how many tracks they hold.
- **releases by producer** -- Each producer with how many releases they produced and the years they span, most first.
- **songs by writer** -- Each writer with how many songs here they wrote or co-wrote, most first.
- **songwriting partnerships** -- Each pair of people who wrote songs together, with how many, most first.
- Reports, for Run Report (Alt+Shift+R): Marked Songs, Studio Albums.
- Scripts, for Invoke Script (Alt+V): Concerts, Graphics Kind Bar Chart, Jagger Richards Songs, Jimmy Miller Productions, Live Albums, Longest Tracks, Members, Most Recorded Songs, Playable Songs, Statistics Track Count Summary, Studio Albums.

**ScienceAwards** (6 views):

- **winners of several prizes** -- The winners of more than one different prize, with the prizes, most prizes first.
- **wins by country** -- Each country with how many scientists won and how many wins they have, most wins first.
- **wins by decade** -- Each decade with how many wins and how many different winners it has, latest first.
- **wins by field** -- Each field with how many scientists won and how many wins they have, most wins first.
- **wins by prize** -- Each prize with how many wins it has, how many different winners, and the years it covers, most wins first.
- **wins by scientist** -- Each scientist, with the number of wins, the first and last year, and the prizes, most wins first.
- Reports, for Run Report (Alt+Shift+R): Wins By Year.
- Scripts, for Invoke Script (Alt+V): Find Scientist, Graphics Field Bar Chart, Multiple Wins, Prize Counts, Recent Wins, Statistics Born Summary, Wins by Year.

**SpeechImpact** (3 views):

- **citations by kind** -- Each kind of citation, such as a news story or a law, with how many there are, most first.
- **speeches by evidence** -- Each speech with how many citations give evidence of its impact, most first.
- **speeches by impact type** -- Each type of impact with how many speeches had it, most first.
- Reports, for Run Report (Alt+Shift+R): Speeches By Date.
- Scripts, for Invoke Script (Alt+V): Diplomatic Responses, Find Transcript, Graphics Impact Type Bar Chart, Impact Index, Source Trail, Statistics Impact Type Frequency.

**SportsAwards** (6 views):

- **winners of several prizes** -- The winners of more than one different prize, with the prizes, most prizes first.
- **wins by athlete** -- Each athlete, with the number of wins, the first and last year, and the prizes, most wins first.
- **wins by country** -- Each country with how many athletes won and how many wins they have, most wins first.
- **wins by decade** -- Each decade with how many wins and how many different winners it has, latest first.
- **wins by prize** -- Each prize with how many wins it has, how many different winners, and the years it covers, most wins first.
- **wins by sport** -- Each sport with how many athletes won and how many wins they have, most wins first.
- Reports, for Run Report (Alt+Shift+R): Wins By Year.
- Scripts, for Invoke Script (Alt+V): Find Athlete, Graphics Sport Bar Chart, Multiple Wins, Prize Counts, Recent Wins, Statistics Born Summary, Wins by Year.

**TalkingBookTopics** (5 views):

- **books by audience** -- Each audience, such as adult or young adult, with how many talking books are for it.
- **books by author** -- Each author with how many talking books of theirs the magazine announced, most first.
- **books by category** -- Each category with how many talking books it has, most first.
- **books by narrator** -- Each narrator with how many talking books they read, most first.
- **issues by size** -- Every issue from most books announced to fewest.
- Reports, for Run Report (Alt+Shift+R): Wish List.
- Scripts, for Invoke Script (Alt+V): Blindness, Books By Year, Civil War Nonfiction, Digital Players, Graphics Annotation Source Bar Chart, Guide Dogs, Mysteries in Scotland, Narrators, No Strong Language, Space Flight, Statistics Annotation Source Frequency.

**TechTraining** (4 views):

- **presentations by category** -- Each category with how many presentations it has, most first.
- **presentations by presenter** -- Each presenter with how many presentations they gave and their total hours, most first.
- **presentations by series** -- Each series with how many presentations it has and their total hours, most first.
- **presentations by year** -- Each year with how many presentations it has and their total hours, latest first.
- Reports, for Run Report (Alt+Shift+R): Listening List.
- Scripts, for Invoke Script (Alt+V): Graphics Category Bar Chart, Newest, Quick Lessons, Statistics Minutes Summary, Transcripts.

**Tupac** (4 views):

- **releases by decade** -- Each decade with how many albums, singles and EPs came out, and how many tracks they hold.
- **releases by producer** -- Each producer with how many releases they produced and the years they span, most first.
- **songs by writer** -- Each writer with how many songs here they wrote or co-wrote, most first.
- **songwriting partnerships** -- Each pair of people who wrote songs together, with how many, most first.
- Reports, for Run Report (Alt+Shift+R): Marked Songs, Studio Albums.
- Scripts, for Invoke Script (Alt+V): Graphics Kind Bar Chart, Groups, Johnny J Productions, Live Albums, Longest Tracks, Most Recorded Songs, Playable Songs, Statistics Track Count Summary, Studio Albums, Tupac Shakur Songs.

**VanMorrison** (5 views):

- **concerts by year** -- Each year with how many concerts and festivals the band played, and where the first was.
- **releases by decade** -- Each decade with how many albums, singles and EPs came out, and how many tracks they hold.
- **releases by producer** -- Each producer with how many releases they produced and the years they span, most first.
- **songs by writer** -- Each writer with how many songs here they wrote or co-wrote, most first.
- **songwriting partnerships** -- Each pair of people who wrote songs together, with how many, most first.
- Reports, for Run Report (Alt+Shift+R): Marked Songs, Studio Albums.
- Scripts, for Invoke Script (Alt+V): Concerts, Graphics Kind Bar Chart, Groups, Lewis Merenstein Productions, Live Albums, Longest Tracks, Most Recorded Songs, Playable Songs, Statistics Track Count Summary, Studio Albums, Van Morrison Songs.

**WCAG** (11 views):

- **criteria by guideline** -- Each guideline with its principle and how many success criteria it has at each level, most criteria first.
- **criteria by principle and level** -- Each principle with how many success criteria it has at levels A, AA and AAA.
- **criteria by understanding length** -- Every success criterion from the longest Understanding document to the shortest, in words.
- **criteria by version and level** -- Each WCAG version with how many success criteria it added at each level.
- **criteria needed for AA** -- The success criteria a site must meet for level AA conformance, levels A and AA, in WCAG order.
- **criteria outline** -- Every success criterion under its principle and guideline, in WCAG order, as an outline.
- **criteria without sufficient techniques** -- The success criteria with no sufficient technique linked, so meeting them rests on the criterion's own words.
- **failures by level** -- Each level with how many failure techniques name a success criterion at that level.
- **techniques by criterion** -- Each success criterion with how many sufficient, advisory and failure techniques and ACT rules it has, most first.
- **techniques by technology** -- Each technology, such as HTML or ARIA, with how many techniques it has and how many criteria they serve.
- **terms by criteria** -- Each defined term with how many success criteria use it, most used first.
- Reports, for Run Report (Alt+Shift+R): Criteria By Version And Level.
- Scripts, for Invoke Script (Alt+V): By Guideline, Failures By Criterion, Graphics Level Bar Chart, Level AA Checklist, New Since 2.0, Statistics Words Summary.

<!-- views list ends -->

**Names.** A view's name in the database starts with view_, such as view_wins_by_prize, so it stands apart from a table at the dot prompt and in other SQLite tools. DbDo leaves off the view_ and turns the underscores into spaces, so you hear "wins by prize". The rest of the name says what is counted and what each row is: wins by prize, words by author, issues by size.

**Your own copy gets them too.** When a newer DbDo opens your copy of a template, it adds the template's new views, as it adds a new field. Your records are not touched. To make a view of your own, run a statement such as `CREATE VIEW view_books_by_genre AS SELECT genre, count(*) AS books FROM books GROUP BY genre ORDER BY books DESC` with Run Query or the dot prompt.

### To produce something to keep or share

- **Export Data** (Control+Shift+X) writes the grid -- shown columns, kept records -- to a file: CSV, TSV, Markdown, a web page, Excel, Word, JSON, an .inix table, or another database. It is the one way to write data to a file.
- **Run Report** (Alt+Shift+R) writes a designed document from a saved report, the same way every time, from the whole table rather than the grid. Each report is a Markdown file named Report-<Name>.md beside the database, or carried inside it (see "The report language" in Part 6); every database that comes with DbDo has at least one.
- **Print** (File menu, no key) prints the current record or the marked ones. Control+P plays media, as in every Homer app.
- **The clipboard:** Copy Cell (Control+C) and Copy Append (Alt+C); Copy Append Record (Alt+Shift+C); and, on the Misc menu, Copy Column, Copy Grid, and Copy Visible Cells, as text that pastes into a spreadsheet. See "Separators for copies and text files" in Part 4.
- **Save As** (Control+Shift+S) copies the whole database, to keep it or to change its format.

### To automate what you repeat

A **script** is a file that does a task again, run with **Invoke Script** (Alt+V), written or changed with **Edit Script** (Alt+Shift+V), its name and key in EdSharp too. A database's own scripts sit beside it, and shared ones in DbDo's Scripts folder (**Open Script Folder** opens it). There are three kinds, from the simplest:

- **.sql -- a saved question.** One or more SQL statements: a Query you keep. Most templates come with some: ContactTrail's Emergency Contacts, RecipeTrail's Shopping List, JobTrail's Weekly Count.
- **.dbdo -- a saved sequence of DbDo commands,** one per line, as typed at the dot prompt: filter, order, select columns, export. For a routine you would otherwise do by hand each week, such as JobTrail's Stale Applications.
- **.js -- a program,** in JScript .NET, for work that needs decisions and loops: reading and changing records one by one, or bringing data in from another program, such as ContactTrail's Import Outlook Contacts.

The same JScript .NET works inside Evaluate Expression and in a report's {{js}} expressions, so learning it once serves all three.

A .js script can also drive the window it runs in. **frm.showTable("albums")** opens a table or view, with no filter. **frm.statistics("Frequency", "genre")** shows Generate Statistics' report, and **frm.graphics("Bar chart", "genre")** draws Generate Graphics' chart, from every record in view, with no dialog: the first word is one of the dialog's kinds, and the second names the columns, separated by commas, or is empty for the shown columns. The Statistics and Graphics scripts every database carries are written this way.

### Recording a macro

A **macro** repeats a sequence of moves you made, without writing a script. In this first version a macro holds the record moves: **First Record**, **Last Record**, **Next Record** and **Previous Record** on the Navigate menu, and **Go to Record** (Control+G) with a row number.

One key does it all: **Macro Actions** (Alt+Shift+M, on the Tools menu), M for Macro. It opens a short list of buttons, each with its own letter.

1. Press Alt+Shift+M, then **R** for **Record This View**, which keeps the macro to this database, table, filter and order, or **A** for **Record Any View**, which lets it play on any table with records.
2. Make your moves from the Navigate menu, or with Go to Record and a row number. DbDo says each one as usual.
3. Press Alt+Shift+M again to stop. DbDo says how many steps it recorded and asks for a name, which becomes the macro's file name in the Scripts folder. If you cancel, Alt+Shift+M and **S** for **Save Macro** saves it later.

To play the macro you recorded or loaded last, press Alt+Shift+M and **P** for **Play Macro**. It plays in the window you are in. Press Alt+Shift+M while it plays to stop it. A saved macro is also listed by **Invoke Script** (Alt+V), beside your scripts; choosing it plays it. **Record Macro**, **Play Macro** and **Save Macro** are also on the Tools menu by themselves, without keys.

**What makes a recording incomplete.** Only moves a macro can repeat are recorded. If you use another command while recording, press an arrow, Home, End or Page key in the grid, type a letter to jump to a row, or give Go to Record a percent, a relative amount or text, DbDo says so at once, and the recording will not play. Say commands are fine: they only listen. Cancelling Go to Record's prompt records nothing and keeps the recording complete.

**Every step is checked.** As a macro plays, DbDo works out the row each step should reach -- Next Record from row 3 should reach row 4 -- and compares it with the row it did reach. Both go into DbDo's log, and a step that lands somewhere else stops the macro there and says why. scripts\auditMacros.cmd --runtime reads your newest log and lists every step compared.

A macro is an .inix file you can read and edit in any text editor: a FileTask = macro header and one [step] section per move, each naming the command, such as Go to Record, and its row number when it has one.

### Ordering by one column, then another

**Add Column to Order** (Alt+A) orders the records by the column you are in, smallest or earliest first, and keeps the order that was already in force for breaking ties. **Alt+Shift+A** does the same, largest or latest first.

The column you add last counts most. To order contacts by state, and by city within each state, go to the City column and press Alt+A, then go to the State column and press Alt+A. It works the way a stack of index cards does: sort them by city, then sort them by state, and they end up by state, with each state's cards still in city order. DbDo says the result, such as "Ordered by state, then city."

Pressing Alt+A or Alt+Shift+A on the column that is already first just sets its direction. Order Records (Alt+O) shows the whole order and lets you start over from look or prime; Reverse Order (Alt+Shift+O) turns every column around.

### Hearing a whole record

**Say Whole Record** (Shift+W) says every field of the current record that has a value, each name followed by its value, including the columns that Show Columns hides. A link field says the linked record's look, not its number. Press Shift+W twice to read the same lines in a window, one box of text that you read with Down Arrow. That is the difference from Inspect Record and Record Properties, where Tab moves from field to field. The screen reader's own read-line command already says the columns you see; Shift+W is for the whole record without leaving the grid.

**Lean and whole.** Shift+L says the current record lean: just its look. Shift+W says it whole: every field with a value, then what it is related to. They follow the reading keys, where W is wide and L is lean: Alt+W and Alt+L read many records, and Shift+W and Shift+L say the one you are on.

### One file carries it all

A DbDo database can carry everything it needs besides its data -- its scripts, its report definitions, its transfer maps, its settings, and even its own audio, pictures and documents -- inside the .db itself, so sharing the one file shares everything you have built around it. The person you send it to gets it with Get Database (Control+Shift+G), and its reports, scripts, opening table and newest-first orders are there.

Think of a well-made database as a small app. A knowledgebase of guides can carry a welcome recording, a reading list as a web page, and saved searches for the questions people ask most. Anyone with DbDo can then search it by ear, play its audio with Control+P, and open its web addresses with Control+Shift+U.

- **Where each file goes.** The files table names each file by its path from the folder that holds the database, with forward slashes: `Most-Voted.sql` sits beside the database, and `audio/welcome.mp3` sits in an audio folder beside it. Unpacking puts every file back in the same place, and a name can never point outside that folder.
- **Text and other files.** A script, a report or a web page is kept as text. An audio file, a picture or a Word document is kept as its bytes, and its kind, such as BLOBMP3, says what it is.
- **Pack Files into Database** (Tools menu, P) puts the database's files into it. A database in a folder of its own name -- the way DbDo keeps every database it holds -- packs every file in that folder and its subfolders. A database lying among other files, in Downloads, say, packs only the scripts and .inix files beside it, so nothing unrelated is swept in. The database's own settings file travels as settings.inix, a name that survives renaming the database. Packing a file again replaces the copy it carried.
- **Unpack Files from Database** (Tools menu, U) writes the carried files back where they belong, folders and all, to read or change them; pack them again afterwards.
- **A file beside the database wins** over a carried file of the same name, so you can always override what a database carries with a copy of your own.
- **Your own choices stay yours.** The columns, orders and filters you pick are saved beside your copy, never inside the .db, so opening a shared database never changes it.
- **Every template carries its own files,** so a template copied anywhere keeps its scripts and reports.

Each carried file's **kind** names its format in the same words a column's declared type uses -- TEXTSQL for a question, TEXTDBDO for a routine, TEXTJSCRIPT for a program, TEXTMARKDOWN for a report, TEXTINIX for settings -- since one column holds them all. DbDo knows forty column types, from the kit's vocabulary, and offers every one when you define a table. A name's first word says how it is stored -- TEXT for text, BLOB for bytes -- and the rest names the format by its usual file extension, as downloads do: TEXTJSON, TEXTICS and TEXTSQL hold text in those formats and are edited on several lines; BLOBPNG, BLOBPDF and BLOBMP3 hold pictures, documents and sound; and TEXTURL, TEXTEMAIL, TEXTPHONE and TEXTPATH hold a single web address, email address, phone number or file path, each with its natural action.

The files are kept in DbDo's own table, **files**, beside defs and maps; DbDo leaves all three out of Open Table, as tables of its own, except in a design window, where Open Table lists only them. A program in another language, such as RadioTrail's fetchStations.py, which needs Python to refresh the station list, is not carried: it is a tool, not part of the database.

### Which one do I want?

- **To see some records:** Filter Records.
- **To answer a question once:** Query, Chat about Table, or Evaluate Expression.
- **To understand a column or a pair:** Generate Statistics.
- **To show a sighted colleague:** Generate Graphics.
- **To hand data on:** Export Data, or the clipboard.
- **To make a document:** Run Report.
- **To do it again next week:** a script -- .sql for a question, .dbdo for a routine, .js for a program.

---

## Part 4 — Importing, exporting, opening, saving

Four commands move data in and out of DbDo. Open and Save work on a whole file. Import and Export work on one table at a time.

- **Export Data** (Control+Shift+X) saves what you see -- the records in view, in the order shown, with the columns shown -- to a file, or to a table of a DbDo database. That works for the result of a query, too, so the records can come from more than one table. Choose a `.db` file as the type to keep them as a table: a new database gets a new table, and a database that already has tables asks **New table** or **Merge records**. A CSV or TSV file holds your values exactly as they are. Since a spreadsheet may run a value beginning with =, +, - or @ as a formula, DbDo asks before opening such a file, and an .xlsx export is the safe way into a spreadsheet: it keeps every text value as text, and writes a column the database keeps as numbers as Excel numbers, ready to sum and chart. Four everyday formats are there too: **contact cards** (.vcf), a **calendar** (.ics), a **playlist** (.m3u) and a **feed list** (.opml). ContactTrail's contacts become vCards that phones and email programs read, honorific, middle name, address and all, and RadioTrail's stations become a playlist any media player opens. These use the columns shown, so show All columns (Alt+S) first for a full contact card.
- **Import Data** (Control+Shift+I) brings one table of a file into the open database: a worksheet, a table of another database, or a CSV, Markdown, JSON or Inix file, and contact cards (.vcf), calendars (.ics), playlists (.m3u, .pls, .xspf) and feed lists (.opml). A merge of cards fills ContactTrail's own fields -- first_name, last_name, business_email, wireless_phone -- and a playlist fills RadioTrail's name and stream_url. If the file has more than one table, DbDo asks which. Then it asks **New table** or **Merge records**. A new table is shaped the DbDo way. A merge adds the records to the table in this window; it is offered when that window shows a table, not a query. A database file also offers **All tables**, which merges the whole database. With no database open, Import opens the file instead, as Open would.
- **Open Database** (Control+O) opens any of these files as a database. Each kind opens the one way it can:
  - A DbDo or SQLite database opens as itself. Every change is saved as you make it.
  - An Access database opens as itself, through Microsoft's Access Database Engine.
  - An Excel `.xlsx` workbook opens as a working copy of one worksheet. Control+S writes your changes back to the workbook and keeps its formulas.
  - A CSV or text file opens as a working copy. Control+S writes your changes back to the file.
  - An Excel `.xls` file or a dBASE `.dbf` file opens as itself through the engine, if the computer has it. If not, DbDo says why and offers a converted copy, which Control+S keeps as a DbDo database.
  - An Inix file becomes a DbDo database beside it.
- **Save** (Control+S) keeps your work in the file it came from: a workbook or CSV gets your changes written back. A converted copy asks where to keep it as a DbDo database. A database is already saved. **Save As** (Control+Shift+S) saves a copy of the whole database under a new name.

### Separators for copies and text files

Copy Grid, Copy Visible Cells, Copy Column and Copy Record put a **field separator** between values and a **record separator** between records. So do Export Data and Merge Data with a `.txt` file. Edit Settings, General Options, sets both. In General Options, each choice is a pick box: Control+F2, F4 or Alt+DownArrow opens its list, the same keys that pick a value in a record form and in Edit Settings in EdSharp and FileDir. They start as **Tab** and **Newline**, which paste well into a spreadsheet, a Word table or an editor.

DbDo never changes a value to fit. When a value holds a tab or a line break, as a note or a Markdown field may, that copy or file uses two characters made for this job instead: the ASCII **unit separator** (character 31) between values, and a **form feed** (character 12, then a line break) between records, the section break EdSharp moves by with Control+PageDown. When a value holds a form feed itself, as text from Word can for a page break, the ASCII **record separator** (character 30) separates the records instead. No one types these, so every value goes in whole -- several lines, Markdown, urls and all -- with nothing escaped. DbDo says when it does this. A spreadsheet will not split such text into cells, but Merge Data reads it back.

The choices are Tab, Newline, Blank line, Form feed, Unit separator, Record separator, Pipe, Comma and Semicolon. In DbDo.inix, under `[General]`, FieldSeparator and RecordSeparator may also hold any text of your own. A `.csv` or `.tsv` file keeps its own standard rules.

### How a merge decides

Import and Export merge the same way. Records are matched by the table's prime, the fields that say which record it is.

- A record found only in the source is added.
- For a record in both, DbDo asks which values are final. **Source values** takes the incoming values. **Target values** keeps the table's own and only fills its blanks.
- A blank never replaces a value.
- Columns are matched by name, ignoring case, spaces and underscores, so "First Name" fills first_name. A column the table lacks is left out.

When Import makes a new table from a CSV, TSV or Excel file, a column that holds only whole numbers becomes a column of whole numbers, and one that holds only numbers a column of numbers, so filters, orders and reports compare them as numbers; a blank in such a column stays empty, not zero. A number with a leading zero, such as the zip code 02134, keeps its column as text, so the zero is not lost. Column names become lowercase words joined by underscores: date.utc becomes date_utc. A table keeps one record for each set of values, so a row that repeats another exactly is left out; Import says how many it left out.

### When the Access Database Engine is missing

DbDo uses Microsoft's free Access Database Engine only for Access files, and to open `.xls` and `.dbf` files as themselves. Workbooks, CSV and everything else need nothing extra. A computer with 32-bit Office has the 32-bit engine, which DbDo, a 64-bit program, cannot use, and Microsoft will not install the 64-bit engine beside it. When a task needs the engine and it is missing, DbDo says so and what else works: a converted copy of an `.xls` or `.dbf` file, or, for an Access database, exporting its tables from Access to `.xlsx` or CSV files. With the 64-bit engine installed, nothing changes.

Supported formats include SQLite (`.db`, `.sqlite`, `.sqlite3`), Access (`.mdb`, `.accdb`), Excel (`.xlsx`, `.xls`), dBASE (`.dbf`), and delimited text (`.csv`, `.tsv`, `.tab`, `.txt`). The right driver is chosen from the extension.

---

## Part 5 — SQL and scripting

### Running SQL

- **Query** (Control+Q) opens a box where you type SQL and run it; the results open as a recordset you can navigate like any table. **Query History** (Alt+Shift+Q) recalls previous queries.
- The **dot prompt** (Enter Console, Control+GraveAccent) accepts both dBASE-style dot commands and short SQL inline. It is the fastest path for people who think in commands.
- **Sqlean Console** (Control+Shift+GraveAccent) opens a console with the SQLean extension functions available (see Part 6).

DbDo runs your SQL against the live connection, so queries see uncommitted context the way the rest of the program does. Because the cursor is client-side, result sets are fully navigable — forward, backward, and by position.

### The scripting engine

DbDo's scripting language is **JScript .NET**. The same engine powers three things, so learning it once pays off in all of them: **Invoke Script** for `.js` scripts, **Evaluate Expression** (Control+Equals) for one-off calculations, and the `{{js}}` expressions inside reports.

- **Evaluate Expression** (Control+Equals) prompts for an expression, evaluates it, and speaks and shows the result — `2+2*10`, string manipulation, date math. The result is shown rather than only copied, so it stays reachable even where clipboard access is restricted. The last expression is remembered for quick tweaking.
- In scripts and report expressions, field values are available for substitution and computation, so an expression can combine, format, or conditionally choose field values.

How the three kinds of script divide the work, and how to run them, is in Part 3, under "To automate what you repeat".

---

## Part 6 — Reference

### Command reference by menu

Chords use screen-reader-canonical key names. A command with no chord is reachable through its menu, the Context Menu (Shift+F10) or the Alternate Menu (Alt+F10).

#### File menu

| Command | Chord |
|---------|-------|
| New Database | — |
| Add Table | — |
| Open Database | Control+O |
| Open Template Database | Control+Shift+O |
| Get Database | Control+Shift+G |
| Design Database | Alt+Shift+D |
| Open Table | Control+T |
| Open View | Control+Shift+T |
| Recent Databases | Alt+R |
| Save | Control+S |
| Save As | Control+Shift+S |
| Close Database | — |
| Backup Database | — |
| Run Report | Alt+Shift+R |
| Export Data | Control+Shift+X |
| Print | — |
| Show in FileDir | Control+Shift+Backslash |
| Exit DbDo | Alt+F4 |

#### Edit menu

| Command | Chord |
|---------|-------|
| New Record | Control+N |
| Edit Record | Control+E |
| Edit Cell | F2 |
| Delete Record | Control+D |
| Delete without Confirmation | Control+Shift+D |
| Undo | Control+Z |
| Clear Field | Control+Backspace |
| Copy Record | Control+Shift+C |
| Copy Append Record | Alt+Shift+C |
| New Copy | Control+Shift+N |
| Mail Record | Control+M |
| Replace | Control+R |
| Replace with Regex | Control+Shift+R |
| Extract with Regex | Control+Shift+E |
| Yield with Regex | Control+Shift+Y |
| Mark Record | SemiColon |
| Say Marked | Shift+M |
| Toggle Mark | Control+Space or Space |
| Edit Notes | Alt+Shift+N |
| Edit Tags | Alt+Shift+T |
| Edit url | Alt+Shift+U |
| Unmark Record | Slash |
| Mark All | Control+A |
| Unmark All | Control+Shift+A |
| Invert Marked | Alt+Shift+I |
| Mark and Next / Previous | Shift+Down or Shift+Period / Shift+Up |
| Unmark and Next / Previous | Control+Shift+Down or Shift+Comma / Control+Shift+Up |
| Mark to First / Last | Control+Shift+Home / Control+Shift+End |
| Unmark to First / Last | Alt+Control+Shift+Home / Alt+Control+Shift+End |
| Next / Previous Marked | Control+Down / Control+Up |
| First / Last Marked | Control+Page Up / Control+Page Down |
| Start Mark / Complete Mark | F8 / Shift+F8 |
| Complete Unmark | Alt+Shift+F8 |
| Save Bookmark | Control+B |
| List Bookmarks | Alt+Shift+B |
| Clear Bookmark | Control+Shift+B |
| Say Bookmark | Shift+B |
| Open Cell Value | Control+Shift+Enter |
| Browse HTML | Control+Shift+H |
| Say What Content | Shift+Slash |
| Open url | Control+Shift+U |
| Pick Value | Control+F2 |

#### Navigate menu

| Command | Chord |
|---------|-------|
| First / Last Column of the Row | Home / End |
| First / Last Row of the Column | Control+Home / Control+End |
| First / Last Record | — |
| Next / Previous Record | — |
| Go to Record | Control+G |
| Forward Keywords | Control+K |
| Reverse Keywords | Control+Shift+K |
| Forward Jump | Control+J |
| Reverse Jump | Control+Shift+J |
| Forward Find with Regex | Control+F3 |
| Reverse Find with Regex | Control+Shift+F3 |
| Search Next / Previous | F3 / Shift+F3 |
| Related Tables | Enter |
| Exit Child Table | Backspace |
| Exit to Root Table | Alt+Backspace |

#### Query menu

The Query menu holds record inspection and the Say-X status family.

| Command | Chord |
|---------|-------|
| Inspect Record | Control+I |
| Record Properties | Alt+Enter |
| Table Properties | Alt+Shift+Enter |
| Related Records | — |
| Show Schema | — |
| Say Database | Shift+D |
| Say Order | Shift+O |
| Say Go to | Shift+G |
| Say Yield | Alt+Y |
| Say Yield Marked | Alt+Shift+Y |
| Say Yield from Current | Control+Y |
| Say Yield Marked from Current | — |
| Say Marked | Shift+M |
| Say Edited | Shift+E |
| Say Notes | Shift+N |
| Say Tags | Shift+T |
| Read Wide | Alt+W |
| Read Wide Marked | Alt+Shift+W or Shift+Space |
| Read Bookmarked Records | Alt+B |
| Read Jump Matches | Alt+J |
| Read Keywords Matches | Alt+K |
| Read Jump Matches Marked | Alt+Shift+J |
| Read Keywords Matches Marked | Alt+Shift+K |
| Read Wide from Current | Control+W |
| Read Wide Marked from Current | — |
| Read Lean | Alt+L |
| Read Lean Marked | Alt+Shift+L |
| Read Lean from Current | Control+L |
| Read Lean Marked from Current | — |
| Read Headed | — |
| Read Headed Marked | Alt+Shift+H |
| Read Headed from Current | Control+H |
| Read Headed Marked from Current | — |
| Say Filter and Order | Shift+8 |
| Say Position | Alt+Delete |
| Say Percent | Shift+5 |
| Say Clipboard | Alt+Apostrophe |
| Save Clipboard | Control+Apostrophe |
| Append Clipboard | Control+Shift+Apostrophe |
| Clear Clipboard | Alt+Shift+Apostrophe |
| Say Path | Alt+P |
| Say Added | Shift+A |
| Say Cell | Shift+C |
| Say Filter | Shift+F |
| Say Keywords | Shift+K |
| Say Shown | Shift+S |
| Say Query | Shift+Q |
| Say id | Shift+I |
| Say Look | Shift+L |
| Say Header | Shift+H |
| Say Replace Values | Shift+R |
| Say Invoke Script | Shift+V |
| Say Parent | Shift+Backspace |
| Say Related | Shift+Enter |
| Say url | Shift+U |
| Say Whole Record | Shift+W |
| Say Prime | Shift+P |
| Filter Records | Control+F |
| Clear Filter | Control+Shift+F |
| Clear Order | — |
| Order Records | Alt+O |
| Reverse Order | Alt+Shift+O |

#### Misc menu

| Command | Chord |
|---------|-------|
| Refresh Records | F5 |
| Read Only Toggle | Control+Shift+Z |
| Say Database, then its summary | Shift+D |
| Database Overview | Alt+D |
| Table Summary | Alt+T |
| Add Column to Order | Alt+A |
| Add Column to Order Descending | Alt+Shift+A |
| Show Columns | Alt+S |
| Unique Rows | Alt+U |
| Generate Graphics | Alt+Shift+G |
| Generate Statistics | Alt+Shift+S |
| Copy Append | Alt+C |
| Copy Cell | Control+C |
| Copy Visible Cells | — |
| Copy Column | — |
| Copy Grid | Control+F8 |
| Initial Change | — |
| Run Query | Control+Q |
| Query History | Alt+Shift+Q |
| Hotkey Summary | Help menu; Control+Slash pressed twice |
| Field Statistics | — |
| Open in Explorer | Alt+Backslash |
| Open Command Prompt | Control+Backslash |
| Open Dot Prompt | Control+GraveAccent |
| Sqlean Console | Control+Shift+GraveAccent |
| Invoke Script | Alt+V |
| Edit Script | Alt+Shift+V |
| Open Script Folder | — |
| Evaluate Expression | Control+Equals |
| Edit Settings | Alt+Shift+E |

#### Window commands, on the File menu

DbDo has no Window menu. These commands sit on the File menu, just before Exit DbDo.

| Command | Chord |
|---------|-------|
| Open Table | Control+T |
| Open View | Control+Shift+T |
| Current Windows | F4 |
| Next Window | Control+Tab |
| Previous Window | Control+Shift+Tab |
| Go Back | Alt+LeftArrow |
| Go Forward | Alt+RightArrow |
| Say Windows Open | Shift+F4 |
| Close Window | Control+F4 |
| Close All but Current Window | Control+Shift+F4 |

#### Help menu

| Command | Chord |
|---------|-------|
| Documentation | F1 |
| What This Does | Shift+F1 |
| History of Changes | Control+Shift+F1 |
| ReadMe | Alt+Shift+F1 |
| Alternate Menu | Alt+F10 |
| Key Describer Toggle | Control+F1 |
| Where Am I | Control+Slash |
| Email Log File | — |
| Copy Log | Control+F12 |
| Elevate Version | F11 |

When DbDo starts, it checks the web for a newer version. A few seconds after the window opens, it says "F11 to elevate" when a newer one is there, or "Latest version" when DbDo is the newest. When the computer is offline, it says nothing.

### Standard fields (summary)

| Field | Type | Role | Speak with |
|-------|------|------|-----------|
| added | TEXTDATETIME | creation time, automatic | Shift+A |
| edited | TEXTDATETIME | last-change time, automatic | Shift+E |
| marked | INTEGERBOOL | batch-operation state you toggle | Shift+M |
| notes | TEXTMARKDOWN | free-form Markdown note | Shift+N |
| tags | TEXTMEMO | keywords | Shift+T |
| url | TEXTURL | associated link | Shift+U |
| image (optional) | TEXTURL | a picture of the record, in some tables only; Alt+I describes, opens or copies it | none |
| look | derived | display label for the record | Shift+L |
| prime | derived | prime human-facing identity | Shift+P |

### Field types (summary)

| Type | Stored as | Editor |
|------|-----------|--------|
| TEXT | text | text box |
| TEXTLINE | text | single-line box |
| TEXTMEMO | text | multi-line box |
| TEXTMARKDOWN | text | multi-line, Markdown-aware |
| TEXTDATE | text | date, or year and month, or year |
| TEXTTIME | text | time of day |
| TEXTDATETIME | text | date and time |
| TEXTURL | text | web address |
| TEXTEMAIL | text | email address |
| TEXTPHONE | text | phone number |
| TEXTPATH | text | path of a file |
| TEXTFOLDER | text | path of a folder |
| INTEGER | integer | number |
| INTEGERBOOL | 1 or 0 | yes or no |
| REAL | real | number |
| NUMERIC | number | number |
| BLOB | binary | — |

### The report language

A report is one Markdown file named **Report-<Name>.md** beside the database, such as Report-Reading-Log.md, which Run Report (Alt+Shift+R) lists as Reading Log. It is written in Markdown with Handlebars tags, a language many people already know, and you read it top to bottom in the order its output takes.

**The front matter** comes first, between two lines of three hyphens:

- `table:` -- the table or view the report reads.
- `filter:` -- an optional Where condition, such as `status = 'favorite'`.
- `sort:` -- an optional order, such as `name`.
- `group:` -- an optional field to group by.
- `description:` -- one sentence, said by Shift+F1 in Run Report's list.

**The tags:**

- `{{field}}` -- the value of a field.
- `{{#each records}}` ... `{{/each}}` -- lines repeated for each record. `{{#each groups}}` repeats for each group, with `{{key}}` its value.
- `{{#if field}}` ... `{{/if}}` -- lines written only when the field has a value, so an empty field leaves no line.
- `{{count}}` -- how many records; `{{plural count "book"}}` -- book or books, to match.
- `{{sum records "pages"}}` -- a total; `avg`, `min` and `max` work the same way.
- `{{today}}` -- the date.
- `{{#eachSorted records "title"}}` ... `{{/eachSorted}}` -- the records again in another order, for an appendix. Titles are sorted as in a library, without a leading A, An or The; add `"surname"`, as in `{{#eachSorted records "author" "surname"}}`, to sort names by surname.
- `{{anchor "book" title}}` -- an id for a heading, such as book-the-wager, to link to: `[{{title}}](#{{anchor "book" title}})`. `{{headingId "book" title}}` writes the same id in braces, `{#book-the-wager}`, at the end of the heading's line, so the table of contents, the appendixes and the Word file can all reach it.
- `{{!-- a note --}}` -- a comment, omitted from output.

A tag alone on its line leaves no line behind, so spacing and indentation are yours to choose. Run Report saves a report as Markdown, a Word document or a web page; choose the kind in the Save as type box. A Word document or a web page comes with the Markdown beside it, under the same name, so one save gives you both. Developer.md describes the language in full, with examples.

**What each part of a database is for.** Every part can say what it is for in one sentence, which Shift+F1 says in the lists that offer it: Run Report's reports, Invoke Script's and Edit Script's scripts and macros, Open View's views, and the Database Overview's lists. Where the sentence lives depends on the part:

- **The database, its tables, views, fields, indexes and triggers** -- a row of defs, with tbl the part's name, fld the field's name or empty, and the sentence in descrip. DbDo's build gives each of its own indexes and triggers a sentence there; one you write yourself is never replaced.
- **A report** -- its front matter's `description:` line.
- **A macro** -- the Description that Save Macro asks for.
- **A script or a settings file** -- its first comment, such as `-- Ranked-Lists.sql -- TIME's numbered lists, best first.` The file's name and the dashes after it are left out when it is said. A line such as `-- Description: TIME's numbered lists, best first.` near the top works too.

A file keeps its own sentence, so the sentence goes with it when the file is copied or carried in the database's files table.

### The .inix configuration format

DbDo's own settings and several data files use **.inix**, an INI-style format: `[Section]` headers followed by `name = value` lines, with `;` or `#` beginning a comment and case-insensitive key names written in UpperCamelCase (usually two words). Global defaults live in **DbDo.inix** beside the program; a database may carry its own **`<DbName>.inix`** beside the database file for per-database overrides. Notable sections include `[General]` and `[Options]` for behavior toggles (such as the `ExtraKeys` convenience-key switch), `[Validation]` for per-field regex patterns, `[ConnectStrings]` for per-extension connection-string overrides, and `[Hotkeys]` which documents and can re-describe command chords. **Edit Settings** (Alt+Shift+E) exposes the common options in a dialog and can open the file directly for advanced editing.

Values are usually a single line, but a key may hold a **multi-line value** — a fenced block opened and closed by a line containing only `` ` `` (or a triple-quote fence, used when the content itself contains a `` ` ``), taken verbatim. A key may also hold an **array of values**. A few short items with no spaces or commas can sit inline, comma-separated (`SelectFields = last_name, first_name, enterprise`); otherwise each item goes on its own line inside a fence, most recent first. Either shape reads back as the same ordered list.

A `<DbName>.inix` holds the settings that belong to one database. Its `[Database]` section carries **InitialTable** (the table opened in the first window when the database opens, so there is always a starting window — other tables open via Open Table, Control+Shift+O) and the recent-input arrays **FindText**, **JumpText**, **ReplaceText**, **ReplaceRegex**, and **QueryText**, each up to ten items, most recent first, which populate the matching command's combo box. A `[Table:<name>]` section carries that table's saved view — **SelectFields**, **OrderFields**, and **WhereFilter** — recalled when the table is next opened.

### SQLean extensions

When the SQLean extension functions are available, they add a large library of SQL functions — string and text helpers, math, statistics, fuzzy matching, regular expressions, and more — usable in queries and reachable through the **Sqlean Console** (Control+Shift+GraveAccent). They extend what your `Query` and report expressions can compute without leaving SQL.

### Template databases

DbDo ships with six template databases, and twenty-five more install from its library with Get Database (Control+Shift+G). They follow the same column conventions as your own data, reachable with File, **Open Template Database**, or Control+Shift+O from anywhere. They are the fastest way to see the standard fields, defs, relationships, and reports working together on real records.

### Screen-reader settings

DbDo speaks directly to supplement your screen reader's own announcements. A command says its own name as it starts only when nothing else would tell you at once that it is under way. A command that opens a dialog does not, because the dialog's title says it. A Say command or a toggle does not, because it speaks its answer or its new state. A command that moves the focus does not, because your screen reader says where you landed. Others, such as Clear Filter, say their name at once, while the grid is being rebuilt. **Test Screen Reader Speech** verifies that DbDo can reach your screen reader.

### Persistence and logging

DbDo remembers per-database state in the database's own `<DbName>.inix` — the last table, sort, filter, and displayed columns, plus a pinned **InitialTable** and the recent Find, Jump, Replace, Regex, and Query inputs — so reopening a database returns you to where you were. Activity is written to a log for each session, named DbDo with the date and time it began, in `%LOCALAPPDATA%\DbDo\logs`; **Email Log File** in the Help menu reveals the log and starts an email with its path, for reporting issues.

---

## Part 7 — Topics in depth

This part takes up topics that reach across the program: what an empty value means, the Help menu, the ways to reach a record, sharing a database, the template databases, and more. Each section stands on its own.

### Nothing, and the two kinds of it

A field can be empty in two ways, and databases have always kept them apart.

- **null** means nobody has said. The value is unknown, or does not apply.
- **blank** means somebody said nothing: a real value, a string of no length.

#### What DbDo stores

**An empty box stores null.** When you leave a field alone, or clear it, DbDo
writes null rather than an empty string.

This is the settled practice, not a preference. Allowing both in one column
gives two values one meaning, so every search has to ask for both and every
search that forgets is quietly wrong. Oracle went as far as treating an empty
string AS null; MySQL and SQL Server guidance is to forbid the empty string with
a rule on the column. SQLite keeps the two apart and leaves the choice to the
program, so DbDo makes it once, where values are written, rather than leaving it
to each dialog.

You can still store an empty string on purpose -- a space is a value -- and a
database built elsewhere keeps whatever it already holds. DbDo changes nothing
it did not write.

#### What DbDo says

**A null field says "null". An empty one says "blank".**

Both words are borrowed rather than invented. Database tools print the literal
word NULL for a null and have done for decades: phpLiteAdmin shows it in italics
so it cannot be mistaken for the text "NULL", DB Browser and SQL Server
Management Studio do the same, and the sqlite3 shell has a setting for choosing
the word. "Blank" is what JAWS and NVDA say when they reach an empty cell, in
Excel and in any grid, so it is a word you have heard for years that already
means exactly this.

#### What the screen readers do, and what DbDo does about it

The three readers disagree about an empty cell, and DbDo settles it rather than
leaving it to them:

- **JAWS says "blank."**
- **NVDA says nothing** and moves to the next cell, though it still reads the
  column header.
- **Narrator** is its own case again.

Silence is the one answer a cell must not give, because it cannot be told from a
key that did not register or a column that is not there. So **DbDo puts the word
in the cell**: an empty cell reads "null" or "blank", and all three readers say
the same thing because all three are reading the same text.

Each word is **one syllable**, so the precise answer costs no more time than a
vague one -- and "blank" is the word JAWS would have said anyway, so nothing
contradicts what you already hear elsewhere in Windows.

Accessibility guidance for data tables says the same thing from the other side:
never leave a cell visually empty, and do not use a dash, which NVDA does not
read either.

**The word is shown, never stored or copied.** Copy a cell and you get what the
cell holds, not the word; the same is true of exports and reports. Set
**ShowEmptyWords** to No in DbDo.inix for the older, silent grid.

#### What Microsoft Access does, for comparison

Access reaches the same place from the other end. Its text boxes trim what you
type and save an empty box as null; a zero-length string cannot be typed into a
datasheet at all, and takes an update query to create. Its **Allow Zero Length**
property exists to forbid them outright, and long-standing Access guidance is to
set it to No, because -- in the words of the reference most Access developers
learned from -- there is no visible difference between a zero-length string and
a null, and the distinction should not be forced on the end user.

DbDo does the same thing at the point of writing and then, unlike Access, can
tell you which one you are on when you ask.

#### Why it is worth the distinction

- A job with no applied date has not been applied to. A job whose applied date
  was cleared has been un-applied. The first is a lead; the second is a mistake
  to look at.
- Searching for null finds what nobody has filled in. Searching for blank finds
  what somebody emptied.
- **Uniqueness does not see nulls.** SQLite, like every other SQL database,
  treats each null as different from every other, so a unique column accepts as
  many nulls as you like. DbDo's `prime` column is built with coalesce for that
  reason: it turns nulls into empty text before joining, so two records missing
  the same field still collide as duplicates rather than slipping past.
- **Sorting puts nulls first.** In SQLite a null sorts before every value, so
  the rows nobody has filled in arrive at the top of an ascending sort. That is
  usually what you want and always worth knowing.

### The Help menu

Every document that comes with DbDo opens from Help, in your web browser. The
F1 keys open the ones you will want most. F1 is help in every Windows program,
and each extra key picks a different kind of help.

- **Documentation, F1.** This guide.
- **What This Does, Shift+F1.** One sentence on what the control with focus does, here and in every dialog. The sentences live in configs\Hints.inix, where you can change them.
- **History of Changes.** What changed in each version; on the Help menu and the Alternate Menu, without a key of its own.
- **About, Alt+F1.** The version and the license.
- **Key Describer, Control+F1.** Press it, then any key, to hear what that key does.
- **ReadMe, Alt+Shift+F1.** The short start: installing and a first walk.
- **Hotkeys, Control+Shift+F1.** Every key, by menu, by key and by command. Control+F1 describes one key; adding Shift describes them all.
- **Frequently Asked Questions.**
- **Play Tutorials.** The spoken walkthroughs.
- **Update from Template.** Brings your copy of a template up to date from the one installed with DbDo: **Merge template** adds what the template has and keeps everything of yours, and **Replace copy** makes your copy the template again. **All copies** does one or the other for every copy of DbDo's templates at once: it names your copies, then offers **Replace all**, keeping each copy as it was beside it as a dated backup, or **Merge all**, asking once how records in both are treated. With no copy of a template open, the command goes straight to All copies. The database you had open is opened again afterwards, and a report names what happened to each copy. Files SQLite keeps beside a database while it works, such as a -wal file, are never copied. See the template databases, below.
- **More Documents.** The Announcement, the Developer Guide, the License, and the Tutorials Transcript. These are used rarely, so they sit one level down.

### Four ways to reach a record

Each has its own letter, and the letter is the first letter of its own word.

- **Jump, Control+J** -- type part of what you hear on the line and arrive there.
  No syntax, no dialog to fill in: three letters is usually enough.
- **Keywords, Control+K** -- search inside the records, every column, including
  ones not on screen. The cursor moves to the match; F3 finds the next one and
  Shift+F3 the one before. Shift+K says what you searched for.
- **Filter Records, Control+F** -- shorten the list to the records you want. It
  begins with a list of choices, the first already selected, so Enter takes it;
  each choice begins with its own letter, so typing the letter lands on it.
  - **Keywords match** asks for keywords and keeps every record where
    some field holds them, whatever the field and whatever the case: type Dallas
    Cowboys, and every station whose name, notes or tags mention the team stays.
    The box opens on the last keywords you searched for with Control+K.
    It takes a Homer pattern, as Keywords does: `red & blue` means
    both, `red | blue` either, `!red` not, and `re*d` lets a star stand for
    anything (see Homer patterns).
    Numbers and dates are searched as they read. Case is ignored for English
    letters; type accented letters as they appear. A search that finds nothing
    says so and leaves the list as it was.
  - **Full-text match** is offered only for a table with a full-text index,
    such as the books of TalkingBookTopics. It takes a Homer pattern, as Keywords
    does, but matches whole words through the index, so `art` finds art and not
    start. Every part works: `"guide uber"~10` words near each other,
    `title:convention` a word in one field, and `%brail`, `title%conv` and
    `title=Here and There`, which DbDo checks on the fields themselves, in the
    same search. The index's own language works too, for anyone who knows it:
    parentheses, and AND, OR, NOT and NEAR in capitals. Case and accents never
    matter. The records stay in the table's own order; for the best matches
    first, run a saved search instead.
  - **Fields** asks which fields: **Main** (the fields about the table's
    subject), **Standard** (the id, added, edited, notes, tags, url and
    marked) or **All** (every field but look and prime). It then opens a form with one box per field, in
    DbDo's natural order. A value on its own matches anywhere in the field,
    whatever the case; `=` in front means the field is exactly that; a symbol in
    front compares (`>`, `>=`, `<`, `<=`, `!=`). Type dates as year-month-day,
    such as 2026-10-29. Fill in several boxes and they all have to match.
  - **Marked** keeps the records you have marked, and **Unmarked** the rest.
  - With a filter in force, buttons for it come first: **New filter**, **And condition**
    (keep only records that also meet a new condition), **Or condition** (also take in
    records that meet one), **Edit filter** (the same boxes, filled in), **Invert filter**
    (the records the filter leaves out) and **Clear filter** (show every record).
  **Control+Shift+F** clears; **Shift+F** says what is in force.
- **Query, Control+Q** -- write SQL yourself, when you want to.

The first three need no SQL at all. The old name for Filter Records was "Where
Filter", which promised SQL to people who never write any; the dialog has not
changed.

### Sharing a database with somebody else

A DbDo database is one file, so sharing it is sending that file. A knowledgebase
you build -- your recipes, a collection of documents, a club's records -- can go to
anyone with DbDo, and it arrives with its saved searches, reports and scripts.

1. **Pack it.** Pack Files into Database (Tools menu, P) puts the files beside the
   database, its saved searches, scripts, report definitions and audio, inside it.
2. **Send it, or post it.** Attach the .db file to an email, put it on a shared
   drive, or put it on the web, such as a GitHub release, and send the address.
   A zip holding it works too.
3. **They get it.** The person you share it with presses **Control+Shift+G, Get
   Database**, and types or pastes the path or the web address. DbDo checks the
   database, copies it into a folder of its own name with every file it carries,
   and opens it. From then on, Open Template Database lists it with the others.

**Sharing through a cloud drive.** You need no GitHub account to share a large
database. If you have Google Drive, OneDrive, Dropbox or Box, put the .db file (or
a zip holding it) there, share it so anyone with the link can view it, and send
the link. The person you share it with pastes that link into Get Database as it
is; DbDo turns it into the address that downloads the file. In short:

- **Box:** select the file, choose Share, set the link to people with the link,
  and copy it. Box gives a direct download only on some plans.
- **Dropbox:** select the file, choose Share, then Copy link.
- **Google Drive:** select the file, choose Share, change General access to
  Anyone with the link, and copy the link.
- **OneDrive:** select the file, choose Share, choose that anyone with the link
  can view, and copy the link.

If a service sends a web page rather than the file, which OneDrive and Box do
for some links, Get Database says so. Open the link in your web browser,
download the file there, and give Get Database the file's path instead. Each
service's menus have a keyboard way in; its own help, in the
[App Help Guides](https://github.com/JamalMazrui/AppHelpGuides) collection, says where.

DbDo's own library works the same way: each of its databases is one file on the
web, listed in [DbDo's library](https://github.com/JamalMazrui/DbDoLibrary), which Open Template Database and Get Database read.

**If they would rather keep it where they saved it**, they open it with
Control+O from their documents, their desktop, anywhere. Nothing has to be copied
into a folder belonging to DbDo.

**If they want it in a database of their own**, they start one from a template:
File, **Open Template Database**, and pick BookTrail, which opens their own copy
under their own account. Then **Import Data, Control+Shift+I**, choose the file they
were sent, wherever they saved it, and choose **All tables**. DbDo folds the records in.

#### How a merge decides

Every record carries a **prime**, the computed key built from the fields that say
which record it is -- for books, the author and the title. That is what DbDo
compares. A prime never holds an id, whether the table's own number, a source's
code or a link's number: each differs from one database to another, so a prime
with one would never find the record already there.

- A record whose prime is **not** in your database is **new**, and is added.
- A record whose prime **is** there is the **same record**, and you decide what
  happens to it. DbDo asks once, before anything is written:
  - **Add new only** -- nothing you already have is touched. The safe choice.
  - **Update** -- records you already have take the incoming values.
  - **Fill blanks** -- incoming values fill your empty fields and nothing else.
  - **Newer wins** -- incoming values win only where they were edited later.

**Links between records survive**, because a link names its two ends by prime
rather than by row number: a link from the other database points at the same two
records in yours. Pick lists merge too, one entry per table, field and value.

**Nothing is ever deleted by a merge**, and DbDo copies your database first,
leaving it beside the original as `<name>-before-merge.db`.

#### A shared database knows how to present itself

The fields a row speaks, the order and the filter are kept inside the database as
well as in the settings file beside it. So a database you send somebody arrives
looking the way you left it. Your own settings file still wins on your own
computer, which means your column choices do not follow the file to everybody
else.

### Files that are not databases

Spreadsheets and text files are not databases, so DbDo treats them all the same
way, and the rule is one sentence: **the file you opened stays the file of
record.**

When you open a .xlsx, .csv, .tsv or .txt file with Control+O, DbDo reads it into a working copy
and opens that. You get the whole program -- sorting, filtering, the Say keys,
reports -- and your file is only read.

- **Control+S writes your changes back** to the file you opened. A spreadsheet
  keeps its formulas, its formatting and its other sheets. A text file is
  written out afresh, and the first time you save, DbDo leaves the file as it
  was beside it, named `<name>-before-dbdo.csv`.

  In a spreadsheet, a row you deleted has its cells cleared, not removed, so a
  formula elsewhere that points at that row still points at a row. A row you
  added goes below the others. Save never replaces or removes a formula: if you
  changed a cell that holds one, Save writes everything else and then shows you
  which cells it left alone, by row and column. Those changes stay only in DbDo;
  to make one, edit the formula in Excel.
- **Control+Shift+S, Save As, keeps the working copy as a database** instead, if
  you would rather leave the spreadsheet behind and work in DbDo from now on.
- **Nothing is copied into a hidden folder.** A file you opened from your
  documents stays in your documents.

Access and SQLite files are databases already, so DbDo opens them as they are
and your edits go straight into them.

### Bringing in a spreadsheet

There are two ways, and one of them is almost always the right one.

**Open, Control+O**, edits the workbook itself. DbDo reads it with no Excel and
nothing else installed. A workbook with more than one worksheet asks which one
to edit. Control+S writes your changes back to that worksheet, keeping formulas,
formatting and the other worksheets.

**Import, Control+Shift+I** -- I for Import, beside Control+Shift+X for Export --
makes a new DbDo database from the workbook. Each sheet with a header row
becomes a table named after the sheet, each column becomes a field, and an empty
sheet is skipped. The result opens as an unsaved copy; press Control+Shift+S,
Save As, to keep it. Your workbook is only read.

Open is for when the workbook stays the file you share; Import is for when you
want a new database and no further connection to the workbook.

### Where a database's files live

Everything that belongs to one database sits in one folder, named after the
database:

    BookTrail\BookTrail.db      the database
    BookTrail\BookTrail.inix    which table it opens on, and what each row says
    BookTrail\Report-*.md       its reports, if it has any
    BookTrail\*.dbdo, *.sql     its own scripts

DbDo finds them by the folder, so two databases never read each other's
settings even when the files inside have the same names. A script written for
one database appears in Invoke Script only while that database is open.

**Scripts that are not about one database** -- something you would run against
any of them -- go in your own scripts folder instead, which DbDo makes at
`%LOCALAPPDATA%\DbDo\scripts` and seeds with examples. Both lists are offered
together, and where a name appears in both, the database's own script wins.

The templates that come with DbDo follow the same rule: each is a folder under
`templates`, and DbDo copies them into `%LOCALAPPDATA%\DbDo\data` the first
time you run it, so your copies are yours to change.

### The template databases

Each template is a folder under `templates`, copied into your own folder the first
time you run DbDo, or the first time after an update that adds one. Your copy is
yours. An update refreshes it only while you have never changed it; once you have,
it stays exactly as you left it.

When a newer DbDo brings an improved template -- more stations, a new script, a
corrected record -- open your copy and choose **Update from Template** on the Help
menu (Alt+H, then U). It offers two buttons:

- **Merge template** adds what the template has and your copy lacks, and keeps everything of
  yours. A field the template has gained is added to your copy first, empty, so a copy
  made before it existed gets it too. It uses Merge Database, so it first asks what to do with records both have;
  Add new only, the first choice, changes none of yours. Your copy as it was is kept
  beside it, named with "before-merge".
- **Replace copy** makes your copy the template again. Your copy as it was is kept beside it
  as a dated backup, named with "before-update". DbDo keeps the two newest of these
  backups for each database and removes older ones, so they do not pile up.

Either way, a script, query or report the template has and your copy lacks is copied in
beside it; none of yours is overwritten. Merge is the first button, so Enter takes it.

**Your Outlook contacts, in one step.** ContactTrail and JobTrail each come with a script,
Import Outlook Contacts. Open the database, press Alt+V, Invoke Script, and choose
it. If Microsoft Outlook is on your computer, every person in its Contacts folder who is not
already in the database is added, with names, phones, email, address and job, and tagged
outlook so a filter finds them all. Nothing already there is changed, so running it again
adds only people who are new. Outlook's business phone becomes the Office Phone, and its
title, second address line, birthday and gender fill those fields. If Outlook is not on your
computer, the script says so and adds nothing. Press F5 afterwards to see them.

Every template earns its place in one of three ways: it carries real data worth
exploring, it serves a task people really do every day, or a recorded tutorial
teaches with it. Six earlier templates were retired in October 2026: CellarTrail,
CollectionTrail, FilmTrail and SchoolTrail for falling short of that, ConventionTrail
because its convention is past, and HowToTrail because how-to material reads better as
documents. If you already have one, it stays in your own folder and opens as it always
did; it just is no longer offered as a new template. For the next convention or
conference, HomerDev's convention-database skill builds one afresh from its agenda. Six come with DbDo, the ones the tutorials walk through:

- **BookTrail** -- books read, reading, and meant to be read. It comes with six sample books; bookFido fills your copy from your Audible, Kindle, Goodreads, Bookshare and BARD libraries, and removes the samples you have not touched once your own books are in. Reading-List shows what is next, series in order, and the reading_log report writes up what you have finished.
- **JobTrail** -- a job search: applications, contacts, and what you did, with the work search record an unemployment office asks for. Built for a job seeker who is blind or has low vision, it keeps accommodation requests, disclosure to each employer and the commute, and searches postings and stories by full text.
- **MusicTrail** -- 100 great albums and 200 great musicians across ten genres, from two books by DbDo's author, with who recorded what and who played in which band. Top-5-By-Genre lists each genre's best, Albums-By-Decade counts them by decade, and the listening_list report writes up the albums you mark.
- **RadioTrail** -- Internet radio, some 18,700 working stations in English, with a script that refreshes the catalog. Most-Voted gives the 100 stations listeners like best, News-and-Talk the news and talk stations of the United States, and Game-Day every station on an NFL team's radio network, by team, so on game day you can play the next station when one goes quiet. Many United States stations carry other programs on their web streams during NFL games; a station in another market, or outside the United States, often carries the game.
- **TalkingBookTopics** -- some sixty thousand talking books the National Library Service announced since 1997, searched by full text, with the magazine's own news articles
- **WCAG** -- WCAG 2.2, the latest official Web Content Accessibility Guidelines, in a database: the 86 success criteria with their W3C Understanding documents and techniques, the guidelines, the glossary, the W3C's techniques and failures, its ACT rules and its other WCAG 2.2 publications, linked together and searched by full text

Twenty-six more are in **DbDo's library**. Open Template Database lists them too, marked not installed, and opening one installs it; Get Database (Control+Shift+G) also lists each one with its size and a sentence on what it holds, and installs the ones you mark. Leaving them out keeps DbDo's installer smaller and its list of templates short. Ten are recommended, since they hold real data worth exploring:

- **ACBResolutions** -- the resolutions of the American Council of the Blind's national conventions, its official policy year by year: each one's full text, status, topics and convention, searched by full text; its own section below says more.
- **AccessICT** -- over 300 free publications on accessible information and communication technology: guides, checklists, toolkits and standards, each readable as a web page, searched by full text and sorted into 30 topics
- **AliMazrui** -- writings by and about Ali Mazrui (1933-2014), political scientist: his essays and lectures on Africa, Islam, culture and politics, his annual family newsletters, his centers' newsletters, a few poems, and biographies and tributes by others, each readable as a web page and searched by full text; its own section below says more.
- **BlindCreations** -- the apps, books, presentations and creators of the Blind directories on GitHub Pages, linked to the people who made them; its own section below says more.
- **BlindSkills** -- over 100 free videos and podcast episodes that teach blindness skills, from the Blind Skills directory: cane travel, guiding, braille, cooking, dressing, labeling, money, crafts and more, in twelve skill groups, each lesson with the task it teaches. Play Media (Control+P) plays a lesson and marked ones play as a list; none come marked. Control+Shift+Enter on transcript_url opens a transcript. Skill-Index lists lessons by task, With-Transcripts those you can read, and the skills_handbook report writes up the whole set by group. scripts\checkBlindSkillsMedia, in DbDo's development folder, asks every lesson for the start of its stream, with no sign-in, as an anonymous player would, and writes a play list of those that answer with audio or video.
- **BlindVibeCoding** -- a toolbox for building apps with AI by ear and by touch: 44 prompts to paste, 188 agent skills (the Homer Skills in full), 12 project files such as AGENTS.md, Claude Code's screen reader settings and editor settings, 29 guidelines that say why, the 64 resources of the Blind Vibe Coding directory, and 9 workflows that put them in order; its own section below says more.
- **DescribedFilms** -- about 10,000 English movies with audio description in the United States, documentaries included, from the Audio Description Project of the American Council of the Blind. Each film has its year, rating, genres and the services that carry it, and Enter lists each service's terms and link. Free-To-Watch finds the ones free with a subscription or ads.
- **DisabilityEmployment** -- over 450 publications on the employment of people with disabilities, from the Departments of Labor, Justice and Education, the EEOC, the Job Accommodation Network and others: hiring, accommodations, rights and careers, each readable as a web page, searched by full text and linked to about 100 conditions
- **LifeSkills** -- free, secular practice in planning, learning, communicating, deciding, money, stress and follow-through: fourteen short practice paths and 48 free sources, from classic books to talks, open courses, government fact sheets and research reviews, each with a summary, an exercise that needs nothing bought, and the kind of evidence it is, plus 34 open readings in full, 22 of them classics such as Walden, Marcus Aurelius's Meditations and Epictetus.
- **NFBResolutions** -- the resolutions of the National Federation of the Blind's national conventions, built the same way as ACBResolutions; its own section below says more.
- **TechTraining** -- over 1,200 free presentations on technology and accessibility, from the Tech Training directory, each with its year, length, description and source. Play Media (Control+P) plays the presentation itself, and marked ones play as a list; Quick-Lessons finds the ones of fifteen minutes or less. Each build adds transcripts to the transcript field, from the publisher's page, a video's captions, or speech recognition, so a word spoken in a presentation finds it with full-text search; Transcripts lists them.

Twenty-six are extras. AmericanPlaces is the country's places, from the Census Bureau; OpenKnowledge is a guide to collections anyone may reuse; OpenGov is public documents on open and digital government; MLB is Major League Baseball since 1871; BestBooks2026 is the year's best books as two magazines chose them, ranked; ArtAwards, BookAwards, FilmAwards, JournalismAwards, MusicAwards, ScienceAwards and SportsAwards are lists of prize winners; ContactTrail overlaps with JobTrail, which keeps the contacts of a job search; Beatles, Doors, Eagles, LedZeppelin, MichaelJackson, Queen, RollingStones, Tupac and VanMorrison are each one artist's career; RecipeTrail is a small sample to fill in; SpeechImpact is a small collection of a few historic speeches; and chinook and northwind are teaching databases:

- **AmericanPlaces** -- every state, county, city, town and ZIP code area of the United States and Puerto Rico, from the Census Bureau, with population, land and water area, and the point at its center. A place's notes name the places nearest it, with how far and which way, and Enter lists them for the larger places. Views find each state's largest place, the most crowded places and the places with no neighbor within 30 miles; Places-In-A-Box and Zip-Lookup are saved searches; Control+Shift+U opens a map at a record's center.
- **ArtAwards** -- artists who won a top prize in painting, sculpture, craft, photography, illustration, cartooning or architecture; its own section below says more.
- **Beatles** -- the Beatles' songs, their releases in 44 markets, recordings and credits, the people, and a dated history, all linked; its own section below says more.
- **BestBooks2026** -- the books that qualifying year-end lists named the best of 2026: 283 books on 23 lists from Publishers Weekly, TIME, The Atlantic, The New Yorker, ABC Arts, The Independent, Amazon's editors, The New York Times and The Guardian, each with its author, publisher, translator, any illustrator, and two sentences on what it is about. For the top books, listed formats name the e-book, audiobook and large print editions a publisher or library lists, with a link to that record and the date it was checked; Listed-Digital-Editions finds them. Enter on a book lists the lists that chose it, and Enter on a list its books; TIME's lists keep their ranks. Control+Shift+U opens a Kindle search for a book, and its audio_search field an Audible one. Each book has ranking points, the number of qualifying sources that chose it, and its standing among all the books; the round-up report explains the criteria and the method. Set a book's status to want to read, reading or read, or mark it, and the Reading-List report writes up your list; the Best Books of 2026 report writes the year's round-up, by kind of book in ranked order, each ending with a search for it on Amazon, ready to save as a Word document to send; On-Both-Publications finds the books more than one source chose. Each book also has the facts free public catalogs give, when they match it: its published date, pages and ISBN, and its e-book access, such as for print-disabled readers through the Internet Archive, which Accessible-Editions lists. Searches find it at WorldCat, OverDrive (Libby), Libro.fm and Audible. A writers table holds each writer's description, birth, countries, occupations and awards, from Wikidata, and the opening of their Wikipedia article.
- **BookAwards** -- English-language books that won a top book prize, from the Booker and the Pulitzer to the Hugo and the Newbery; its own section below says more.
- **Doors** -- the Doors' whole music career; the section on the band databases below says more.
- **Eagles** -- the Eagles' whole music career; the section on the band databases below says more.
- **ContactTrail** -- people, and the groups you sort them into. Emergency-Contacts gives the people to call with every number, Phone-List the short list to call from, Group-Roster each group's members, and the address_book report an address book to read through or print.
- **FilmAwards** -- English-language films that won Best Picture or another top film prize; its own section below says more.
- **JournalismAwards** -- journalists and newsrooms that won a Pulitzer Prize or another top prize for English-language journalism; its own section below says more.
- **LedZeppelin** -- Led Zeppelin's whole music career, with every concert, recording sessions, official videos and books; the section on the band databases below says more.
- **MLB** -- Major League Baseball from 1871 on, with the Negro Leagues, from the Lahman Baseball Database: every player, team season, batting, pitching and fielding line, manager, award and vote, All-Star selection, Hall of Fame ballot, postseason series, salary from 1985, college and ballpark. It opens on ballplayers; the question mark reads a player's life and career totals, and Enter lists his seasons. Views rank the career leaders in home runs, hits, stolen bases, wins, strikeouts and saves, and list every World Series, Most Valuable Player and Hall of Famer.
- **MichaelJackson** -- Michael Jackson's whole music career, the Jackson 5 and the Jacksons included; its own section below says more.
- **MusicAwards** -- English-language songs, recordings and albums that won a Grammy or another top music prize; its own section below says more.
- **OpenGov** -- about 140 current public documents on open, digital and accountable government: laws and circulars still in force, such as the Freedom of Information Act and OMB's guidance on a digital-first public experience; lasting guides from GAO, NIST and the National Archives; plain language and usability materials; Open Government Partnership guidance; and recent broadband and digital inclusion work. Each is a US government work, openly licensed, or a nonprofit's public report. Browse HTML (Control+Shift+H) reads one with its headings, Full-text match finds any word, and topics such as Open government and Plain language link the documents about them.
- **OpenKnowledge** -- large collections from around the world, cataloged in English, that anyone may download, reuse and share, even commercially, from the Open Knowledge directory: Wikipedia, Project Gutenberg, LibriVox, open textbook libraries, research archives, government reports, the official lists of historic places, museum and library collections, national open data catalogs and maps, and libraries of pictures, sound and film. Each has its group, what it holds, how to download from it, and its terms, one of four from No conditions to Choose the open items, so you can tell at a glance what reuse asks. Control+Shift+U opens a collection's site, and Least-Conditions lists those that ask nothing or only credit.
- **Queen** -- Queen's whole music career, with every concert, recording sessions, official videos and books; the section on the band databases below says more.
- **RecipeTrail** -- recipes of the Swahili coast of Mombasa, Kenya, and of Yorkshire, England, from the Wikibooks Cookbook and a Yorkshire cookery book of 1905, in English, with their ingredients and the amounts each needs. A Swahili dish keeps its Swahili name in parentheses, for the curious, and the notes of each recipe credit and link its page. Add your own recipes beside them. Mark the recipes you mean to cook, and Shopping-List gives what to buy, aisle by aisle, with the amount each recipe needs; Quick-Meals finds dinner in half an hour, and the cookbook report prints every recipe with its steps.
- **RollingStones** -- the Rolling Stones' whole music career; the section on the band databases below says more.
- **SpeechImpact** -- speeches with a documented effect on what followed, from Roosevelt's first fireside chat to Johnson on voting rights. Each has its original recording to play, its whole text, what it can fairly be said to have done, the limits of that claim, and the evidence; its own section below says more.
- **Tupac** -- Tupac Shakur's whole music career, with Thug Life; the section on the band databases below says more.
- **VanMorrison** -- Van Morrison's whole music career, from Them on; the section on the band databases below says more.
- **ScienceAwards** -- scientists who won a Nobel Prize, the Fields Medal, the Turing Award or another top prize in the natural or social sciences, mathematics, medicine or computing; its own section below says more.
- **SportsAwards** -- athletes who won a most valuable player award or another top sports prize; its own section below says more.

**chinook** and **northwind** keep their usual names. They are the two databases
most database tutorials use, so the names are how people recognise them.

#### BlindCreations gathers work by blind people

**BlindCreations** holds the apps, books, presentations and creators from the
Blind directories on GitHub Pages: about a hundred apps, a hundred books, sixty
presentations and over a hundred and twenty creators. It began with a proposal
on the BITS development list for one searchable place for software and books
made by or for blind people.

Each record names its makers in its **by** field, and the **maps** table links
each creator to their work: a creator is `author_of` a book, `developer_of` an
app, or `presenter_of` a presentation. On a creator, Shift+W ends with what they made,
and Enter goes to it. An app's **platform** is where it runs, so Fields in
Filter Records narrows the list to one system. Categories, platforms, formats and
roles are also in **tags**, one to a line, so Keywords finds them. Apps-By-Platform counts the apps for each system,
Kindle-Books lists the books you can read on a Kindle, and the app_list report writes
up the apps you mark.

#### BlindVibeCoding, a toolbox for building apps by ear

**BlindVibeCoding** is for blind vibe coders: people who build apps with AI by
ear and by touch. It is the working kit beside the book *Blind Vibe Coding* and
the Blind Vibe Coding directory: the text to paste, the files to drop into a
project, and the steps that put them in order.

It opens on **workflows**, nine routes from a first app in a chat window to a
long project, such as Set up an agent for screen reader work and A Windows
program with the Homer kit. Shift+W says a workflow whole; Enter goes to the
records its steps use, and Backspace comes back.

**prompts** holds 44 prompts to paste into an AI assistant, each with its
purpose and how to adapt it: plans before code, detailed logs, failure reports,
one AI auditing another, and the author's own prompts for testing tools,
spreadsheets and guides. **configs** holds twelve files to copy into a project,
among them AGENTS.md, CLAUDE.md, Claude Code's screen reader settings,
Copilot instructions, ACCESSIBILITY.md, .editorconfig and Visual Studio Code
settings; each body field is the file's
exact text. **guidelines** says why each practice matters, and Enter lists the
prompts and files that put it into practice. **skills** holds 188 agent skills
about accessibility: the 24 Homer Skills in full, and the rest by their
description, license and link. **resources** holds the Blind Vibe Coding
directory's 64 guides, tools, courses, communities, podcasts and papers.

Filter Records (Control+F) offers **Full-text match** on prompts, skills,
resources and configs. The saved searches (Invoke Script, Alt+V) include
Beginner-Resources, Find-Keyboard, Homer-Skills, Prompts-with-Answers and
Workflow-Steps, and Run Report (Alt+Shift+R) writes a prompt book, a workflow
guide or a guideline card.

#### TechTraining plays what it lists

Each presentation's **url** is the presentation itself, so Play Media
(Control+P) plays it in the Homer Player: an audio file directly, a video on
YouTube or a similar site through yt-dlp. Mark several with Space, and
Control+P plays them all, in order. The row speaks the title, the length in
minutes, and the **medium**: audio or video play this way, and a page -- a
presentation on its publisher's site -- opens in your browser with Control+Shift+Enter on
its url. Control+Shift+Enter on **source_url** opens the publisher's page about it, and
**resources** lists any slides, transcripts or handouts. Filter on **category**
to stay in one topic; its pick list gives each category's definition.

Presentations also have their words in **transcript**: a transcript the
publisher put on a web page, the English captions of a video, or, for a
recording with neither, what speech recognition heard on the computer that built
the database. The **transcript_source** field says which, since automatic captions
and speech recognition have some wrong words. Search the database's full-text
index to find a presentation by something said in it, and the **Transcripts**
script lists every presentation that has one, or links one. Preview Markdown in
Web Browser (Control+Shift+H) on **transcript** shows it as a page.

#### DescribedFilms says where to watch

**DescribedFilms** holds the English movies in the Film and Series Title Directory
of the Audio Description Project (ADP), run by the American Council of the Blind:
every movie ADP lists as available in the United States with audio description.
Documentaries are in, since ADP files them as movies; series are not. DbDo opens on
**films**, and each row says the title, the year and the **services** that carry
it, so Filter Records on services finds every film on one service, and on
**genres** every documentary, comedy or western. Control+Shift+U opens the film's
IMDb page.

Enter goes to the film's **offers**, one row a service. **terms** says what
watching it takes there, as ADP notes it: buy, rent, free with Prime, free with
ads, or a channel subscription. **voice** says "synthetic" when ADP marks the
description as text-to-speech, for people who would rather hear a human narrator.
Control+Shift+U on an offer opens the film on that service. Four scripts come with
it: Free-To-Watch, Documentaries, Newest, and Services-Count, which counts the films
each service carries. The watch_list report writes up the films you have marked.

The database is made from ADP's directory by **`scripts\makeDescribedFilms`** in
DbDo's development folder, which fetches its pages, fifty movies to a page, in
about five minutes. The build runs it when the database is missing.

#### TalkingBookTopics, searched by full text

**TalkingBookTopics** holds the books announced in Talking Book Topics, the
magazine of the National Library Service for the Blind and Print Disabled
(NLS): every issue that could be found, from 1997 on, some sixty thousand
books. DbDo opens on **books**. Each row says the title, the author and the
issue, and each book keeps its narrator, book number, length, year, category,
and advisories such as strong language in **tags**. A description NLS wrote is
in **annotation**; when NLS printed a publisher's, Goodreads' or Amazon's
instead, it is left out, and **annotation_source** says whose it was.
Control+Shift+U opens the book's page on BARD, where it can be downloaded.

The **authors** and **narrators** tables have one row a person, and Enter
goes from a book to its author and narrator and back. **issues** has one row an
issue. **updates** holds the magazine's own news, its In Brief articles, as
Markdown in **body**: Browse HTML (Control+Shift+H) shows
one as a web page, with its headings and links.

It is a reference database: the copy DbDo opens follows the template, so a
newer build replaces it, and notes and tags made in the copy do not last. Marks
are for the moment's list. Mark the books you want with Semicolon, and the Wish
List report (Run Report, Alt+Shift+R) writes them up with their BARD links.

#### Searching TalkingBookTopics

Filter Records (Control+F) on books offers **Full-text match**. It finds whole
words, across title, author, narrator, category, description and tags at once,
so `art` finds art and not start. The matches stay in the table, to read, mark
and open. The saved searches (Invoke Script, Alt+V) put the best matches first:
a word in a title counts most, then the author, narrator and category, then the
description and tags. Each reads the passage that matched.

Searches to try, each a Homer pattern:

- `civil war`: two words together are a phrase.
- `mystery & scotland`: both words, anywhere in the book's record.
- `baseball & !violence`: baseball books, leaving out the violent ones.
- `cook* | recipe*`: either word, in every form: cook, cooking, cookbook, recipes.
- `"guide dog"~5`: guide and dog within five words of each other.
- `author:king & !stephen`: authors named King, but not Stephen.
- `narrator:morgan`: books read by a narrator named Morgan.

Searches of In Brief, in Filter Records on updates:

- `bard`: every article that mentions BARD.
- `digital & player*`: the move to digital talking-book players.

Each build runs every search here and logs how many records it finds.

#### DisabilityEmployment, publications to read and search

**DisabilityEmployment** holds the Disability Employment collection: over 450
publications on hiring, accommodating, advancing and keeping workers with
disabilities. Most were gathered in 2019 from the Departments of Education, Health
and Human Services, Justice and Labor, the Equal Employment Opportunity Commission,
the National Council on Disability, the Office of Personnel Management and Social
Security. About 60 more, added in 2026, come from programs those agencies fund: the
Job Accommodation Network (JAN), the Employer Assistance and Resource Network
(EARN) and the Partnership on Employment and Accessible Technology (PEAT). All are
free to share.

DbDo opens on **pubs**, one row a publication, and each row says the title, its
kind and how many words it holds. **kind** is one of checklist, form, job
description, publication, slides, transcript or worksheet, so a filter on kind
finds every form or every checklist. Browse HTML (Control+Shift+H) shows the
publication as a web page, with its headings, lists and tables, and Control+Shift+U
opens it as published, a PDF or Word document. **tags** names the agencies its text
mentions, such as EEOC or ODEP, so Keywords finds a publication by agency.

Many publications were kept twice: as published, and as a web page made from it.
The copies are not equal. A web page made from a PDF can lose the boxes of text
on its pages, and one made from a Word document can turn a list into loose lines.
So each copy was read, and the one that kept the most words and structure, with
the fewest flaws, became the text you read. Page numbers, dot leaders, pictures
without a description, and tables used only for layout are left out.

The **conditions** table lists about 100 disabilities and conditions, such as
Blindness, Diabetes or Lupus. Each has a category, such as hearing, mental health
or mobility, and its other names, such as dyslexia for Learning Disability. Each
condition is linked to its guide, such as the Job Accommodation Network's
Employees with Blindness, and to every publication that names it at least three
times. Shift+W on a condition says the publications linked to it, and Shift+W on
a publication says the conditions it covers. Two publications that share half or
more of their text, such as two editions, are linked too. A publication saved twice
under two names is kept once.

Filter Records (Control+F) offers **Full-text match** on title, agencies and text.
The saved searches (Invoke Script, Alt+V) are Accommodation-Series, each condition
with its guide, by category; Hiring and Job-Seekers, best matches first with the
passage that matched; and By-Agency, how many publications name each agency.

Searches to try, each a Homer pattern:

- `reasonable accommodation`: two words together are a phrase.
- `autism | autistic`: either word.
- `telework* | telecommut*`: working from home, in every form of the words.
- `interview & disclos*`: both, anywhere in the publication.

#### JobTrail, a job search kept by ear

**JobTrail** keeps a job search in one place: the jobs, the people, each step
you take, the documents you send, and the stories you tell in interviews. It
opens on **actions**, newest first, because the first question of a working day
is what you owe somebody. Each step says its date, what happened and how it
turned out. With 1 in **counts**, a step is part of the work search record an
unemployment office asks for, and Weekly-Count totals them.

It is built for a job seeker who is blind or has low vision. The
DisabilityEmployment publications were read for what such a search has to keep
track of, and JobTrail keeps those things too:

- **Accommodations:** a step's **accommodation** offers common ones from the Job
  Accommodation Network's list for blind employees, such as screen reading
  software, a qualified reader, braille, a sighted guide or an accessible
  application form. Its **outcome** can say granted, alternative offered or
  denied, since asking is often a back and forth. Accommodation-Requests lists
  every request with its job, the open ones first.
- **Concerns:** a step of kind **concern** keeps a barrier or an improper
  question on record the day it happens, such as a test that would not work with
  a screen reader. Concerns lists them with the days since, since a charge with
  the EEOC usually has to be filed within 180 days, or 300 in many states. It is
  a reminder, not legal advice.
- **Disclosure:** a job's **disclosure** says whether and when you told that
  employer about your disability: not at all, on a self-identification form, in a
  Schedule A letter, to arrange the interview, at the interview, after the offer
  or after starting. It is your choice for each employer, and you can ask for an
  accommodation at any point. Disclosure-By-Job lists the jobs still in play with
  how you came in, what you told them and how you would get there.
- **Getting there:** a job's **commute** says how you would travel, such as
  public transit, paratransit or not needed for a remote job. Paratransit is
  booked a day or more ahead, so it decides which interview times you can take.
- **Stories:** each story is told as challenge, action and result, and its tags
  say which interview questions it answers, including how you do a task without
  sight. A **used_for** link ties a story to each job where you told it, so
  Shift+W on a job says which stories that employer has heard.

Filter Records (Control+F) offers **Full-text match** on jobs (employer, title,
the posting you pasted, notes), actions, stories and contacts, so `JAWS` finds
every posting that names it. The other saved searches (Invoke Script, Alt+V) are
Ats-Experience, how far applications got through each hiring system, and
Neglected-Contacts, the people you have not been in touch with lately.

**Add a job from its posting.** Rather than typing a job in, press Alt+V, Invoke Script,
and choose Add-Job-from-Posting. It reads the job from one of three places:

- **A web address you copied,** such as the job's page on the employer's site.
- **A saved page or email whose path you copied.**
- **A file you choose** in an Open dialog, which starts in your Downloads folder. Save a
  job page in your browser with Control+S, as a web page or as a single file. Save a job
  email in Outlook with Save As, as a web page or as text.

Most job pages carry their facts for search engines in a standard form, schema.org's
JobPosting, and the script reads that: the employer, title, place, pay, closing date,
reference and description. A job email, such as a match from Indeed or a listing a friend
forwards, has no such data, so the script reads the email instead: the title and employer
from its subject, then its job number, pay, place, date posted, the job's own web address
and its description. An email about no one job, such as LinkedIn's note that a company has
hired near you, adds nothing and says so. It adds the job as a lead, with the source, the hiring system
(such as Greenhouse or Workday) and a remote tag when it can tell. Then Edit Record opens
on the new job, so you can check it and add what no page knows, such as your commute. If
the job is already there, with the same employer and title, the script updates its posting
fields and leaves your status and notes alone. LinkedIn and Indeed usually refuse a
program, so for them, save the page and choose the saved file.

DbDo's build brings an older JobTrail up to date: it adds the new fields, choices
and indexes to your own copy, keeps the old one as JobTrail.db.before-upgrade.bak,
and never removes anything. A copy open in DbDo is left for the next build.

#### ACBResolutions and NFBResolutions, policy in the organizations' own words

**ACBResolutions** and **NFBResolutions** hold the resolutions adopted at the
national conventions of the American Council of the Blind and the National
Federation of the Blind. A resolution is how each organization sets its
policy: a few WHEREAS clauses that give the reasons, then RESOLVED clauses that
say what it will do. Both databases have the same tables, so what you learn in
one works in the other.

**resolutions** opens first, newest first, one row a resolution. Each has its
number, such as 2025-07, its title, its full text, and:

- **action**, what it resolves to do, such as urge, commend or call upon
- **adopted_on** and **place**, the day and city of the vote, or virtual
- **status**, adopted unless the organization says it failed, was withdrawn,
  referred or tabled
- **summary**, the organization's own summary when it wrote one, else the
  resolution's first resolved clause
- **topics**, its subjects, such as Braille, Employment or Transportation

Shift+W says a resolution whole. Enter goes to its topics, its convention, the
earlier resolutions it names, and the magazine articles that print or discuss
it; Backspace comes back. Filter Records (Control+F) offers **Full-text match**
on the full text.

**conventions** has a row a year, with where it met and how many resolutions it
considered and adopted. **topics** has a row a subject. **articles** lists the
Braille Forum or Braille Monitor articles about resolutions, each with its link;
their text stays at the organization's site.

The saved searches (Invoke Script, Alt+V) are Commendations, Find-Braille,
Latest-Convention, Most-Cited and Technology. Run Report (Alt+Shift+R) writes
the latest convention's resolutions in full, or the ones you have marked. The
views include resolutions by year, by topic, by action and by status, topics by
decade, and the resolutions later ones cite most.

The text comes from each organization's resolutions pages at acb.org and
nfb.org. Older years the sites lack come from the magazines that printed them.

#### AccessICT, guidance on accessible technology

**AccessICT** holds Access ICT, a collection by DbDo's author of over 300 free
publications on accessible information and communication technology (ICT):
guides, checklists, toolkits, standards, playbooks and reports. They cover web,
document, mobile and desktop accessibility, assistive technology, captions and
audio description, laws and procurement, education, and meetings. The collection
also holds help compendia for apps such as Chrome and Claude.

DbDo opens on **pubs**, one row a publication, and each row says the title, its
kind and how many words it holds. **kind** comes from the title: checklist,
compendium, guide, handbook, letter, playbook, report, standard, template,
toolkit, or publication when the title names none of those. Control+Shift+H
shows a publication as a web page, made from whichever of its files kept the
most structure: its PDF, Word document, EPUB or web page. Control+Shift+U opens it
as published.

The **topics** table lists 30 subjects in six categories, such as Screen readers
under technology or Procurement under law and management. A topic is linked to
each publication whose title names it, and to each publication that uses its
terms at least three times. Shift+W on a topic says its publications, and Shift+W
on a publication says its topics.

Filter Records (Control+F) offers **Full-text match** on title, tags and text.
The saved searches (Invoke Script, Alt+V) are By-Topic, each topic with its
publications; Checklists, every checklist, playbook, template and toolkit,
shortest first; and Screen-Reader-Testing, the publications on testing with a
screen reader, best matches first with the passage that matched.

#### Beatles, the band's music and history

**Beatles** holds the Beatles' songs, their releases in 44 markets with every
track, the recordings and who made them, the people, a dated history of some
3,500 sessions, concerts, broadcasts and releases, and the books and films about
them. It keeps to the group: what two or more of the Beatles made or did
together. Their solo careers are left out. The facts come from the Beatles Bible, Wikipedia, the band's official
site, Open Library and YouTube, and the releases are checked against
MusicBrainz. Each record's url is its source, so Control+Shift+U opens it.

DbDo opens on **songs**. Type the first letters of a title to land on it. Each
row says the title, the writers and which catalogue the song is from. The
question mark says a record's notes, and Control+Shift+H shows them as a web
page with links.

Everything is linked. Shift+W says a whole record, ending with what it is
related to. Enter goes from a song to its recordings, writers, sessions,
videos and the tracks that carry it; from a track to its release; from a
release to its tracks and the same release in other countries; and from a
person to what they are credited on. Backspace comes back.

Play Media (Control+P) plays a song with an official recording on the Beatles'
own YouTube channel, and every record in **videos**. Every other song, track and
recording holds a YouTube search for it, so Play Media plays the search's top
match, which is usually the song itself; Open url (Control+Shift+U) shows the
whole list of results in your browser. Dates are a day, a month or
a year, as the source knows them, so a sort on **event_date** reads the history
in order. Control+F2 offers each category, market, country and role.

Filter Records (Control+F) offers **Full-text match** on songs, recordings,
people, events and books. The saved searches (Invoke Script, Alt+V) include
Abbey-Road-Side-Order, George-Harrison-Songs, Playable-Songs,
Search-Recording-Credits (every recording that credits George Martin, with the
passage) and This-Week-in-History. January-1969 walks the Get Back sessions.
Run Report (Alt+Shift+R) writes a January 1969 timeline, your marked songs or
a bookshelf.

#### LifeSkills, practice that costs nothing

**LifeSkills** holds free, secular practice in planning, learning,
communicating, deciding, money, stress and follow-through. It opens on
**paths**, fourteen short practice sequences such as Plan one month, Set a money
goal, Prepare for an interview and Answer your inner critic, each a few
numbered steps. Shift+W says a
path whole and ends with its sources; Enter goes to them.

**resources** holds 48 free sources: classic books such as Franklin's
Autobiography and Smiles's Self-Help, talks, open university courses, government
fact sheets and tools such as the Department of Labor's career changer and the
University of Kansas's self-determination questionnaire, and research reviews. Each has a summary, an exercise
that needs nothing bought, and its **lens**, the kind of evidence it is, from
historical advice to a research synthesis; Control+F2 on lens lists the lenses.
Control+Shift+U opens a source, and Play Media (Control+P) plays one with a
stream.

**readings** holds 34 open works in full. Twenty-two are classics of self-help
and practical philosophy old enough to be free everywhere, from Epictetus and
Aristotle's Ethics to Franklin's Autobiography, Walden and The Prophet; the rest are
studies, reviews and guidance on optimism, strengths, stress and coping, such as
the World Bank's Mind, Society, and Behavior and the revised Ways of Coping
questionnaire. Each is public domain or openly licensed, and its **license**
says which. Browse HTML (Control+Shift+H) reads one with its
headings. Filter Records (Control+F) offers **Full-text match** on all three tables.
The saved searches (Invoke Script, Alt+V) are Compare-Planning,
Find-Listening, Government-Guidance and With-Playback, and Research-and-Practice
lists the research reviews and the techniques built on them.

#### AliMazrui, the writings of a scholar

**AliMazrui** holds the Ali Mazrui Sharable Collection, which his son, DbDo's
author, shares on GitHub: writings by and about Ali Al'Amin Mazrui
(1933-2014), who wrote and lectured on Africa, Islam, culture and politics for
half a century. It has his essays and lectures, the family newsletters he wrote
each year from Ann Arbor and Binghamton from 1979 to 2010, the newsletters of
his centers, a few personal poems, and biographies, tributes and studies by
others.

DbDo opens on **pubs**, one document a row. Each one's body is the best
Markdown its PDF, web page or text file gives, so Control+Shift+H shows it with
its headings, and the question mark reads it by ear or by touch without leaving
DbDo. Control+Shift+U opens the PDF as published. Control+F2 on kind lists the kinds:
essay, family newsletter, center newsletter, poem, and life and legacy, for the
documents on him and his family. The tags name the leaders and thinkers each
document mentions, such as Nkrumah, Nyerere or Obote.

**topics** holds his recurring subjects, such as the triple heritage, Islam,
Pan-Africanism, language and Uganda. Enter goes from a topic to the
documents about it or that name it often, and from a document to its topics.
Filter Records (Control+F) offers **Full-text match** on every word of the
collection. The saved searches (Invoke Script, Alt+V) are By-Topic,
Family-Newsletters and Triple-Heritage, and Poems lists his poems.

#### SpeechImpact, what a speech did

**SpeechImpact** holds speeches with a documented effect on what happened next,
from Roosevelt's first fireside chat in 1933 to Johnson's call for voting
rights in 1965. A speech is in only when a record shows its effect: a named
person's response, a government's recorded step, or a historian's account of
what followed. Fame alone is not enough. Each claim comes with its limits and the
other causes, so the database never says a speech did more than the sources
show.

DbDo opens on **speeches**, oldest first, each row saying the title, the
speaker and the date. Play Media (Control+P) plays the original recording; mark
several with Control+Space to hear them in turn. The question mark reads what
the speech did, the limits of that claim, and then its whole text, so you can
read the speech by ear or by touch without a connection. Control+Shift+H shows
the same as a web page. Enter goes to the evidence, in **citations**, and to
the speeches worth comparing it with; Control+Shift+U opens the archive's page
for the recording, or a source's own page.

Control+F2 on evidence_grade lists the kinds of evidence: documented uptake,
documented contribution, or a documented institutional step. Filter Records
(Control+F) offers **Full-text match**, which searches the speeches' words too.
The saved searches (Invoke Script, Alt+V) are Find-Transcript, Impact-Index and
Source-Trail, and Diplomatic-Responses lists the speeches another government
answered. Run Report (Alt+Shift+R) writes every speech with what it did.

The texts are public domain. The recordings are not included: each plays from
the archive that offers it for free listening, such as a presidential library or
the Internet Archive. A speech joins the database only after its recording has
answered with sound when the build checked it.

#### ArtAwards, BookAwards, FilmAwards, JournalismAwards, MusicAwards, ScienceAwards and SportsAwards, the winners

Seven databases in the library hold the winners of top prizes, one field each,
and they work alike. Only a win counts: a nomination, a shortlist, a runner-up,
an honor book or a place on a best-seller list does not.

- **ArtAwards** -- artists who won a prize in painting, sculpture, craft,
  photography, illustration, cartooning or architecture, such as the Archibald,
  the Turner, the Nasher, the Pritzker and the Pulitzer Prizes for photography.
- **BookAwards** -- English-language books that won the Booker, a Pulitzer, a
  National Book Award, the Hugo, the Newbery or one of some thirty more.
- **FilmAwards** -- English-language films that won Best Picture at the Oscars,
  the BAFTAs or the Golden Globes, or one of about twenty other film prizes.
- **JournalismAwards** -- journalists and news organizations that won a
  Pulitzer Prize for reporting, writing, photography or audio, or a Polk,
  duPont, Murrow, Loeb or another top prize for English-language journalism. A
  newsroom that won as a staff is a record of its own. Each win gives the
  outlet, the work where the prize names one, and the citation where there is
  one.
- **MusicAwards** -- English-language songs, recordings and albums that won a
  Grammy, an Oscar or Golden Globe for a song, a CMA award or another top prize.
- **ScienceAwards** -- scientists who won a Nobel Prize in physics, chemistry,
  medicine or economics, the Fields Medal, the Abel Prize, the Turing Award, a
  Kavli, Wolf, Lasker or Breakthrough Prize, or one of some thirty more. The
  social sciences are here too: economics, political science, anthropology,
  criminology, geography and cognitive science, with prizes such as the Skytte,
  Holberg and Kluge Prizes. Each
  win gives the prize committee's citation, what the prize was for, and where
  the winner worked at the time.
- **SportsAwards** -- athletes who won a most valuable player award, the Ballon
  d'Or, the Heisman or another top sports prize.

A book, film or recording is here only when it is in English: by its own
records, or, for a prize such as the Booker or the Pulitzer that takes only
English-language works, by the prize's rules. Journalism is here when it ran in
English. Artists, scientists and athletes have no language, so any of them can
be here.

Each database has the same three main tables. The first holds the winners, by title
or name: **books**, **films**, **recordings**, **artists**, **journalists**,
**scientists** or **athletes**.
**wins** holds each win, with the prize and the year, and **prizes** each prize,
with who presents it, what it covers and how English is decided. DbDo opens on
the winners. The question mark reads a winner's wins; Control+Shift+H shows the
same as a web page. Enter goes from a winner to its wins and from a win to
its prize. Control+Shift+U opens the winner's Wikipedia article, or a prize's
official list. Filter Records (Control+F) offers **Full-text match**. The saved
searches (Invoke Script, Alt+V) are the same in all seven: Multiple-Wins,
Prize-Counts, Wins-by-Year, a Find search by word, and Recent-Wins, the wins of
2020 and later. Run Report (Alt+Shift+R) writes every win, newest first.

Who the winners are. In ArtAwards, JournalismAwards, ScienceAwards and
SportsAwards, each winner also has a few words on who they are, the year they
died, what they do and their other awards, from Wikidata, and the question mark
reads the opening of their Wikipedia article. BookAwards, FilmAwards and
MusicAwards have a fourth table, **creators**: the authors and illustrators,
directors and screenwriters, performers, composers and lyricists of the winning
works, with the same facts. Enter on a winning book lists its author, and Enter
on the author lists the author's winning books. Filter Records (Control+F)
offers Full-text match on the creators, so you can find, say, every creator
whose notes mention Nigeria.

The facts come from Wikipedia's lists of winners and from Wikidata, each record
linked to its source. The fields follow two public
standards, schema.org's names for books, films, recordings and people, and
Wikidata's record of a prize won, so they say the same thing the same way in
every database: duration, released, writer, country, citation. None of the seven holds the works themselves, pictures,
recordings, summaries or reviews.

#### MichaelJackson, his whole music career

**MichaelJackson** holds Michael Jackson's music career, from the Jackson 5
and the Jacksons to his own releases: every official album, single and EP, the
tracks on each, the recordings and who produced, wrote, sang and played on them,
the songs and their writers, the people and groups, some 400 tour dates, award
shows and television specials, his official videos, and his films, music
videos and books with who made them. Most of it comes from MusicBrainz, the open
music encyclopedia, whose data is free for anyone to share; the events, videos
and films come from Wikipedia. After he left the Jacksons in 1984, only the
Jacksons tracks he is on are kept: those credited to him, and those first released while he was a
member. The Jackson 5's releases are kept whole. Each record's url is its source, so
Control+Shift+U opens it.

DbDo opens on **albums**, oldest first, each row saying the title, the artist
and the release date. Shift+W says a whole record, ending with what it is
related to. Enter goes from an album to its tracks, producers and artist;
from a track to its recording; from a recording to its song and its credits;
and from a person to what they made. Backspace comes back. Play Media
(Control+P) plays one of his official videos, in **videos**, or a song that has
one or a free official stream. Every other song, track and recording holds a
YouTube search for it by its artist, so Play Media plays the search's top match;
Open url (Control+Shift+U) shows the whole list of results in your browser.

Filter Records (Control+F) offers **Full-text match** on albums, songs,
recordings, people and works. The saved searches (Invoke Script, Alt+V) can include
Studio-Albums, Jackson-5-Years, Songs-He-Wrote, Quincy-Jones-Productions,
Most-Recorded-Songs, Playable-Songs, Longest-Tracks, Tour-Dates, Music-Videos
and Official-Videos; a search is left out
when it would find nothing. Run Report (Alt+Shift+R) writes the studio albums or
your marked songs.

#### RollingStones, Eagles, Doors, Queen, LedZeppelin, Tupac and VanMorrison, seven careers

**RollingStones**, **Eagles**, **Doors**, **Queen** and **LedZeppelin** each hold one band's music career, and **Tupac** and **VanMorrison** one artist's, with the groups he recorded with: Thug Life for Tupac Shakur and Them for Van Morrison. Each covers its career
from its first records to its latest: every official album, single and EP, the
tracks on each, the recordings and who produced, wrote, sang and played on them,
the songs and their writers, the members with their years and instruments, and
the concerts and tours MusicBrainz knows. All of it comes from MusicBrainz, the
open music encyclopedia, whose data is free for anyone to share. Each record's
url is its source, so Control+Shift+U opens it.

The seven are built alike, with the same tables and the same keys, so what you
learn in one works in the others. DbDo opens on **albums**, oldest first. Shift+W
says a whole record, ending with what it is related to. Enter goes from an album
to its tracks, producers and artist; from a track to its recording; from a
recording to its song and its credits; from a person to what they made; and from
a member to the band. Backspace comes back. Play Media (Control+P) plays a song,
track or recording: a free official stream when MusicBrainz knows one, else the
top match of a YouTube search for it by its artist.

Filter Records (Control+F) offers **Full-text match** on albums, songs,
recordings and people. The saved searches (Invoke Script, Alt+V) can include
Studio-Albums, Live-Albums, Members, Most-Recorded-Songs, Longest-Tracks,
Concerts and Playable-Songs in each, with the band's own songwriters and
producers: Jagger-Richards-Songs and Jimmy-Miller-Productions in RollingStones;
Henley-Frey-Songs, Bill-Szymczyk-Productions and Glyn-Johns-Productions in Eagles;
Jim-Morrison-Songs and Paul-Rothchild-Productions in Doors; Freddie-Mercury-Songs and Roy-Thomas-Baker-Productions in Queen; Page-Plant-Songs and Jimmy-Page-Productions in LedZeppelin; Tupac-Shakur-Songs and Johnny-J-Productions in Tupac; and Van-Morrison-Songs and Lewis-Merenstein-Productions in VanMorrison, where Groups takes the place of Members. A search is left
out when it would find nothing. Run Report (Alt+Shift+R) writes the studio albums
or your marked songs.

Queen and LedZeppelin hold more. Their **events** list every concert from the band's own concert archive, as well as the recording sessions and milestones, so Filter Records on category finds just the concerts or just the sessions. Their **videos** table holds the official videos from the band's YouTube channel: music videos, live performances and audio. Play Media (Control+P) plays a video, and Enter goes from it to the song it presents; a song with an official video plays that video, not a search. Their **works** table lists books about the band, with who wrote them and when.

#### WCAG, the accessibility guidelines

**WCAG** holds WCAG 2.2, the latest official version of the Web Content
Accessibility Guidelines, as a knowledgebase you can search, filter and follow
from rule to rule, with the W3C's own supporting publications. It is built from
the W3C's own source, and nothing from older versions or drafts is in it.

It opens on **criteria**, the 86 success criteria in WCAG's own order, and each
row says the number, the name and the level, such as 2.4.7, Focus Visible, AA.
WCAG 2.2 removed 4.1.1 Parsing, so the numbers skip from 3.3.9 to 4.1.2 in that
guideline, as WCAG's own do. Control+Shift+H shows a criterion's W3C
Understanding document as a web page: its intent, benefits, examples, resources,
and the techniques and failures for it. Control+Shift+Enter on its **url** opens it at
W3C.

Each criterion also has three short answers from the W3C, called In brief:
**goal**, what the criterion is for; **what_to_do**, what an author does; and
**why**, who it helps. **level** is A, AA or AAA, and **version** says which
version of WCAG added it: 2.0, 2.1 or 2.2. Control+F2 on either lists its values,
and a filter on version 2.2 finds what is new.

The other tables, each with its own first letter so typing it in Open Table
(Control+T) reaches it:

- **act_rules**, the W3C's approved ACT rules: tests that tools and people can
  run the same way, each linked to the criteria it tests.
- **definitions**, the WCAG glossary: each term, the other words WCAG uses for
  it, and its definition.
- **guidelines**, the 13 guidelines.
- **publications**, the rest of what the W3C publishes for WCAG 2.2: its
  introduction, conformance requirements and input purposes, the general
  Understanding documents, the errata and the requirements.
- **techniques**, the W3C's techniques and failures, such as H37, using alt
  attributes on images. Those the W3C marks obsolete are left out.

Links tie them together:

- **part_of** links a criterion to its guideline, so Shift+W on a guideline lists
  its criteria.
- **refers_to** links a criterion to each other criterion its Understanding
  document links, such as Contrast (Minimum) to Non-text Contrast.
- **sufficient_for**, **advisory_for** and **failure_of** link a technique to the
  criteria it serves, so Shift+W on a technique says where it applies.
- **tests** links an ACT rule to the criteria it tests.
- **uses_term** links a criterion to each glossary term WCAG links in its own
  words. Where a criterion uses a defined term, the definition applies, so
  Shift+W on a criterion says which terms to read.

Filter Records (Control+F) offers **Full-text match** on every one of these
tables. The saved searches (Invoke Script, Alt+V) are Level-AA-Checklist, the
55 criteria most laws and policies require, with what to do for each;
New-Since-2.0, the 26 criteria WCAG 2.1 and 2.2 added; By-Guideline, how many
criteria each guideline holds at each level; and Failures-By-Criterion, the 117
documented failures beside the criteria they fail, a checklist of mistakes to
look for.

The W3C text is used under the W3C Document License.

#### RadioTrail plays Internet radio

The template comes with the catalog already gathered. To refresh it, run
**`fetchStations`** in the template's folder, `templates\RadioTrail`. It begins
by measuring what is there -- how many stations, how recent the catalog, how
many are playable, asked, looked up -- and says so; then it fetches only what
is missing, and leaves a complete copy alone. `fetchStations --report` gives the
report by itself, and fetches nothing. Its log is named first thing, in the project's `logs`
folder. From nothing, one command does four things: a clean copy from the template; the whole catalog --
some fifty thousand working stations in every language from Radio Browser, a
volunteer-kept public directory, plus SomaFM's channels, a minute; each station asked what it says
about itself, an hour or two that can be stopped and picked up again; and, for
a station with a broadcast call sign in its name, its official record from
Wikipedia -- **call_sign**, **frequency**, **city** of licence, **owner**,
**format**, and the article's opening paragraph -- taken only when the
article's own call sign is in the station's name.

That third step is what makes searching work. The catalog knows a station's
name, tags and place, and no more. "Official home of the Seattle Seahawks" is in
the station's own stream headers and on its home page, and that is where
fetchStations reads it: the slogan into **slogan**, the rest into **description**,
new genre words into **genre**. Then Keywords, Control+K, finds "Seahawks".

**Full-text search.** Filter Records (Control+F) on stations offers **Full-text
match**. It finds whole words in a station's name, call sign, slogan, genre,
format, place, language, owner, description, notes and tags together, and it
answers at once even across tens of thousands of stations. Accents are folded, so `sao paulo` finds São Paulo
and `munchen` finds München. Put a phrase in quotes, use OR and NOT, or end a
word with a star to match its start. The saved search English-Around-the-World
lists the stations that say they broadcast in English, country by country.

**Language codes.** Besides **language**, the words a source wrote, each
station has **languagecode**: its language as a standard ISO 639 code in lower
case, such as `en` for English or `hi` for Hindi, with commas between codes
when it broadcasts in more than one. **countrycode** does the same for the
country. The table holds a station in any language, so stations you import
can carry their own codes, and Filter Records on languagecode finds them all,
whatever words a source used.

**English only in the copy DbDo ships.** The RadioTrail that comes with DbDo
holds English-language stations only, more than 17,000. DbDo's build takes the
others out with `fetchStations --english-only`, which asks, in this order:

- **Language codes.** A station stays when its codes include English, and goes
  when they do not. It also goes when its name names another language, such as
  Hindi or Spanish, even if a directory coded it English. A word in its tags
  alone does not count, since some directories tag English stations "Spanish".
- **Its own words.** With no codes, its slogan, description and name are read
  for twenty languages. "Tu música, tu radio" is enough to say Spanish.
- **Its home page.** When that says nothing, its home page is asked what
  language it is in. Each answer is kept, so a page is asked only once.
- **Its country.** Last, a station stays in a country where English is the main
  broadcast language, such as the United States, South Africa or Nigeria, and
  goes elsewhere for want of evidence.

Your own copy is yours: running fetchStations on it brings every language, and
the English rule touches it only if you run `fetchStations --english-only` on it.
notes are yours: the catalog's text goes into description, never into notes.

**A page for every station.** Every station has a **profile**: a page DbDo
makes from the station's other fields whenever you read it. It starts with
the station's name and slogan, lists its facts -- genre, call sign, frequency,
place, language, owner and home page -- then gives what the station says about
itself and its history, when it has one. On any station, Browse HTML
(Control+Shift+H) shows the profile as a web page, and Say What Content (the
question mark) reads it aloud. You cannot type in profile; it changes when the
fields it is made from change.

**A station's history.** About one station in five has a **history**: the
History section of the station's Wikipedia article, after its founding year and
owner from Wikidata, ending with a link to the article. Small internet stations
seldom have an article, so most have none. The history is part of the
profile, and Full-text match finds words in it. Stations outside the United States and Canada, which seldom use call
signs, are matched to their articles by their home pages. The text is Wikipedia's,
shared under the Creative Commons Attribution-ShareAlike 4.0 license.

Most stations that carry a team's games never say so themselves. A small
station in Medford, Oregon, may carry every Seahawks game while its stream and
home page talk only about local news. So the Wikipedia step also keeps each
station's **affiliations** -- the networks its article says it carries, such as
"Seahawks Radio Network" or "ESPN Radio" -- one per line in **tags**. Keywords
for `seahawks` then finds those stations too. Only some articles name a team's
network, so this finds some of a team's stations, not all: on 11 October it
added 4,059 network tags to 1,579 stations, but only KHTQ in Spokane and KIRO-FM
in Seattle for the Seahawks, out of the 65 or so stations the team lists. A copy looked up before this was
added gains its networks with `fetchStations --affiliations`, which takes
minutes, not hours.

Some networks have no stream that plays all day. Westwood One Sports, the national network for the NFL and the NCAA
basketball tournaments, streams a game only while it is on, so the radio directory leaves it out. RadioTrail gives
such a network a row of its own, from the source "network", with no stream address. Its tags match those of the
stations that carry it, so Keywords for `westwood one` finds the network beside its stations. Play Media says the
row has no stream address; **Control+Shift+U**, Open url, opens the network's web site, where its games play.

A station that moves its stream to a new server can leave two rows behind: one with the new address and one with
the old. Once a month the build asks every stream that shares a name and home page with another. When one answers
and the other does not, even when asked again a minute later, the dead row joins the live one, which keeps its tags
and notes, and the dead row goes. Rows that both answer are kept, since a station often streams at two quality
levels. A row you have rated, played, marked or given a status is never merged.

Finding a station is not the same as hearing the game. Leagues often require
a station to block game audio on its stream for listeners outside its own
broadcast area, and teams say so on their own pages. Some listeners report
hearing a game from one station one week and not the next. So treat a team's
stations as candidates: try several, and record what worked in **status** and
**notes**, which no refresh ever changes.

A row reads name, genre and country. State is left off the row because it is
empty for most of the world and an empty cell is spoken as "blank" on every
row; once you have filtered to one country, Show Columns adds it. Every other
field is there for Keywords and Filter Records, and Inspect shows them all.
Words that vary -- the catalog's tags, a stream's genre words, a page's
keywords, the article's format -- are in **tags**, one per line. Prose -- what
the station says of itself and the article's opening paragraph -- is in
**notes**. Both only grow: a line you add to either stays through every
refresh.

To listen, press **Control+P**, Play Media, on any station's row. The Homer
Player opens -- the same player FileDir has, built from the same code in the
kit -- with the station playing: Scroll Lock pauses and resumes, the Volume and
Rate sliders are ordinary controls, and Escape closes it. Mark several stations
first, with Semicolon, and Play Media queues all of them, as tagged files are queued
in FileDir, with the current one first. The first time, if mpv is not on your
computer, DbDo offers to fetch it.

A copy you have not marked up, or one not in the template's current shape, is
replaced by a clean one, so the structure is always the template's. Once you have set a **status** or a **rating**, or written in
**notes** or **tags**, the copy is yours: it is refreshed in place, status and
rating are never written by the script, and notes and tags are only added to. `fetchStations --country "United States"` keeps a run to
one country; `--catalog-only` skips the asking; `--enrich-only` does only that.

##### The spoken walks

RadioTrail is the database of the first spoken walks. Walk 1 shows how DbDo is
laid out, using RadioTrail's stations. Walk 2 installs DbDo and plays a station
found by name. Walk 3 finds the stations that carry the Seattle Seahawks by a
word they use about themselves, narrows them to Washington, plays one, and marks
stations to keep. The walks' scripts live in `help`; a database's own files --
its settings, its scripts -- live in its template folder.

##### Where RadioTrail's data and design come from

The stations are from **Radio Browser**, a public directory kept by
volunteers; **SomaFM**'s own channel list; **iHeartRadio**'s United States
stations; the curated network list of **BlindRadio**, a player by a blind
developer, with each channel on the stream its broadcaster publishes; and
**IPRD**, the International Public Radio Directory, for countries where English
is an official or main broadcast language. **Wikidata** adds stream addresses
and languages, and with **Wikipedia**, the official records and histories.
BlindRadio's list and IPRD are under the MIT license, whose notice travels
inside the database as the file credits.md. The ACB Media and NFB Radio Network addresses, and much of
the design -- keying stations by the catalog's own id rather than by a stream
address that many stations share, paging the catalog, never refreshing what a
listener has written -- follow **Quill Radio**, the successor to the ACB Radio
Tuner, whose published requirements and source were studied while RadioTrail
was built. RadioTrail owes it a debt, and its listeners the ten ACB Media
streams.

### BookTrail, for books

BookTrail is a template database for the books you have read, are reading, and
mean to read. One table, books, holds the author, title, subtitle, narrator,
series and volume, status, format, source, catalog number, genre, rating, the
dates added and read, why you chose it, a summary and your notes.

- **The list reads author, title, series, volume,** and is ordered by author,
  then series, then volume, so a series comes out in reading order.
- **Pick lists** on status, format, source and genre -- F4 in the field. A
  series spelled two ways is the commonest reason a book sorts out of place, so
  choose it from the list rather than typing it again.
- **Volume is kept as you type it.** 6.5 for a novella between 6 and 7 sorts
  between them, and 10 comes after 9.
- **Formats a blind reader uses**: BARD audio, commercial audio, braille,
  Bookshare text, large print, eBook and print.

### The spoken walkthroughs

**Help, Play Tutorials** (Alt+F12) opens ten spoken walks in the Homer Player,
paused on walk 0: Enter plays, and Down Arrow moves to the next walk. Most run
about four minutes; the one on analyzing a dataset runs about eight. In order,
they are the overview; the user interface; installing and tuning in a station;
finding a station; tracking job leads; cataloging books; exploring music;
searching a library, and WCAG; analyzing a dataset; and the conclusion.

The walks are mp3 files in the `tutorials` folder of DbDo's help folder, with a
playlist, `Tutorials.m3u`, so they can also be copied to a phone or a player.
The same walks are written out in `Tutorials.md`, in the help folder, for
reading rather than listening.

### Asking the model on your computer

**F12, Chat with AI**, asks a plain question. **Shift+F12, Chat about Table**,
asks the same kind of question with the table sent alongside it: its name, its
columns, how many rows it holds, and the record you are on. So "how do I write a
filter for the last thirty days" suits F12, and "which of these columns would
tell me whether I have applied" suits Shift+F12.

The keys are EdSharp's and FileDir's, unchanged, so one habit works across all
three. Nothing leaves your computer: Ollama runs locally and the model sits in
your own profile. If Ollama is not installed, either command says so and tells
you how to add it -- and it is shared with EdSharp and FileDir, so installing it
once covers all three.

### Two keys worth knowing early

**Shift+C, Say Cell**, says "Cell", then what is in the cell -- "Accessibility
Analyst". **Shift+H, Say Header**, says "Header", then which column you are in --
"title". **Shift+5, Say Percent** (the key with the percent sign), says which row
of how many, then how far through you are, such as "9 of 74", then "12%".
**Alt+Delete, Say Position**, says the same, on the key JAWS uses for where the
cursor is. Each key starts with its own word, or with words that say what kind of
answer it is, so you know which one ran.
Press a Say key twice quickly to hear its value spelled exactly as stored.

DbDo has no Say Status: your screen reader reads the status bar with its own
key, and the window's title names the table.

### Tables DbDo keeps for itself

Three tables in a DbDo database belong to DbDo rather than to you:

- **defs** fills the pick lists and holds each field's description and
  pattern. F4 in a field offers what this table holds for that table and field.
- **files** holds the scripts, reports and settings the database carries.
- **maps** records links between records, which is what Say Related reads.

None is offered when you open a table with Control+T. They are on a hidden list, and
anything NOT on that list is yours and is offered.

**Design Database (Alt+Shift+D)** is where you reach them, along with the other
parts of a database you build rather than fill. Its buttons are Add table, Defs
table, Files table, Maps table, Search index and Table properties. D is for Design and for
Database: Shift+D says the database, and Alt+Shift+D designs this one. **Search index**, the button between
Maps table and Table properties, gives the table in this window a full-text index over the text columns you
check, so Filter Records offers Full-text match on it, as it does in the knowledgebases DbDo ships. The index
keeps itself current as records change; on a table that has one, the button changes its columns or removes it. It is worth making when a table's records hold paragraphs a person searches by word -- a recipe's steps, a talk's summary -- or when the table holds hundreds of records with real text. It costs some space, about a third of the text's size, and a little time on each edit. A short list is found as quickly by Keywords (Control+K), which also finds letters inside words. With no database open, it offers New database and
Open template database.

DbDo also offers the index by itself. When you open a table of your own that earns one -- a long-text field of its own, or 500 records averaging 200 characters of their own text, the same rule the templates follow -- and it has none, DbDo asks once whether to make one. Yes opens Search index with the text columns already checked, so Enter makes it. No is remembered, so the question does not come back for that table. Nothing is asked of a read-only database or a small table.

Defs table, Files table and Maps table each open that table in its own window,
a **design window**, where every record key works: filter, edit, F4, export.
The window decides the family: in a design window, Open Table (Control+T) lists
defs, files and maps only; in a window on your own data, it lists your tables
and views only. Control+F4 closes the design window and takes you back. DbDo
never reopens a design window by itself the next time it starts.

Take care in maps: each link names its two records by table and prime, so a
mistyped prime points nowhere.

DbDo knows them by their columns as well as their names: its maps table has
`tbl1`, `prime1`, `kind`, `tbl2` and `prime2`, defs has `tbl`,
`fld` and `val`, and files has `name`, `kind` and `content`. (A table named views, which once kept a table's saved columns, sort
and filter, is retired: those live in the database's .inix file, and DbDo removes an
old views table when it opens the database. A database may still hold SQL views of
its own, which DbDo offers like tables.) A table of your own that only shares the name -- a table of
geographic maps, say -- is yours, is offered like any other, and is never read
as links.

They are not locked away. At the dot prompt, `select-table defs` opens any
of them by name, and any SQL statement can read or change them. The rule is about
what a person meets while browsing, not about permission.

SQLite's own tables -- anything beginning with `sqlite_`, and the `sqlean_`
tables the extensions create -- are filtered out earlier and are never offered
at all.

### look and prime: the two computed columns

Every table DbDo makes carries two columns that nobody types into. They are
computed from the fields beside them and kept up to date by the database itself.

#### look: a glimpse of a record from somewhere else

`look` is what a record looks like when it is mentioned somewhere other than its
own table.

The idea is older than DbDo. In Clipper, under DOS, a form with a foreign key in
it showed a number, and a number is not a record. So the practice was to put a
glimpse of the referenced record in parentheses after the id: enough to know
which one it is, and no more. Tab through a form of fields, reach the field that
points at another table, and hear something meaningful rather than "4".

That is what `look` holds. It joins the fields that identify a record to a
person, separated by a space, a vertical bar and a space:

    Example Widgets Company (template employer) | Accessibility Analyst | interviewing

The separator is chosen for the ear: a screen reader pauses at punctuation, so
the parts arrive as parts rather than as one run-on line.

A glimpse is deliberately not the whole record. When you need the rest, it is
one keystroke away: Enter opens the record, and Shift plus W ends by listing what this
record is related to, showing each related record by its own `look`.

#### prime: the primary key, computed

`prime` is short for primary key, and it is a primary key in the sense that
matters rather than the sense SQL means.

The table does have a formal key -- `<table>_id`, a number the database hands
out -- but that number says nothing about the record. What decides whether two
rows are the same job is the employer and the title. So `prime` is computed from
exactly the fields that make a record unique, joined with a vertical bar and
nothing else:

    Example Widgets Company (template employer)|Accessibility Analyst

Two things follow, and both are the reason it is done this way.

**The rule can be changed.** Deciding that a job is unique by employer, title
and location as well is a change to one expression, not a migration of a key.

**Matching becomes one comparison.** When a script asks whether to add a record
or update the one already there, it compares one value instead of three, in SQL
or in any language: `WHERE prime = ?`. The maps table works the same way -- it
records a link as `prime1`, a kind, and `prime2` -- so a relationship needs no
knowledge of how either table numbers its rows.

#### The difference in one line

`look` is for a person, joined with spaces so it reads aloud. `prime` is for a
program, joined without them so it matches exactly.

### How a Say command answers

Every Say command answers in one shape: first its word, then the answer, each
heard on its own. Shift+C says "Cell", then "Accessibility Analyst"; Shift+F says
"Filter", then "none". The word is the command's name after "Say", so the answer
says which question was asked, which matters when you are walking the alphabet
and lose your place.

An empty answer says none -- "Keywords", "none" -- and every count matches its
noun. Say Marked answers "yes" or "no". Say id gives the value, then the key
column when it is named something else: "Id", "3, in job_id".

One press speaks. A quick second press does not say the word again: it spells
the value, a character at a time, and spells it exactly as stored -- a date to
the second, a cell as the database holds it -- since a closer reading is what a
second press is for. A value too long to spell opens in a read-only window you
can read line by line and copy from. Every Homer app's Say keys work this way.

#### The Say keys

- Shift+A -- added
- Shift+B -- bookmark, how many are saved and the newest
- Shift+C -- cell, its value alone
- Shift+D -- database, as file and folder
- Shift+E -- edited
- Shift+F -- filter, the condition in force, or none
- Shift+G -- go to, what Go to Record (Control+G) would offer next
- Shift+I -- id
- Shift+J -- jump, the text Jump Record would search for next, and its column
- Shift+K -- keywords, the text Keywords would search for
- Shift+L -- look
- Shift+M -- mark
- Shift+N -- notes
- Shift+O -- order
- Shift+P -- prime
- Shift+Q -- query
- Shift+R -- replace values, what Replace (match and replace) and Replace with Regex (pattern and substitute) would offer, or none
- Shift+S -- columns, the columns shown
- Shift+T -- tags
- Shift+U -- url
- Shift+V -- script, the one Invoke Script (Alt+V) would choose
- Shift+W -- whole record, every field with a value, hidden fields too, then the related records

Shift plus a letter answers a question. A letter on its own moves: type the
first letters of a value and the list view goes there, in lower case and
without regard to case. The two layers do not collide, which is why the Say
commands live on Shift.

Three letters are unused -- H, X and Y -- and are kept that way on purpose, so a
new question can be added later without moving an answer somebody has learned.
W became Say Whole Record on 5 November 2026, and X was Say Regex Replace until
the same day, when Replace became one dialog and Shift+V took on its pattern too.
Pressing an unused letter says so -- "Shift+H: no Say command" -- rather than
staying silent: the say layer always answers, because silence cannot be told
from a key that did not register.

**A command that opens a dialog with a value already in it has a value worth
hearing first.** That is what Shift+B, Shift+J, Shift+R and Shift+V are: the bookmark
list, the text Jump would offer, the pairs Replace would offer, and the script Invoke Script would offer. Hearing the
answer is often enough, and the dialog never has to open.

**none and blank are different answers.** "none" means there is no value --
nothing was ever set. "blank" means there is a value and it is empty. A listener
cannot tell those apart from silence, and they are different facts.

Shift+J used to open the Jump dialog. It now says the jump text instead, which
is what Say Jump on that key was always meant to do. Jump keeps
Control+J.

### Credits for the tutorial voices

The spoken walks use two voices, both made on the build computer, offline:

- **The narrator** is Sarah, a US English voice of **Kokoro**, an open speech
  model released under the Apache 2.0 license.
- **The screen reader** is Russell, a voice of **Phonon**, spoken through
  [ptts](https://github.com/gradium-ai/xn-ptts). Phonon's 31m models and ptts
  are released under the Apache 2.0 license.

Both licenses allow the recordings to be published beside DbDo's MIT-licensed
code. These credits are here because the people who made and trained these
voices deserve them.

## Part 8 — Development

This part is for people building DbDo from source.

### Requirements

- .NET Framework 4.8, 64-bit.
- The build tools invoked by `build.cmd` (the .NET Framework C# compiler and Inno Setup for packaging).
- The SQLite ODBC driver and the bundled dependency DLLs the build fetches.

### Build

Compile with **`build.cmd`**, which builds `DbDo.exe`, converts this guide and the README to HTML with pandoc, and packages the installer with Inno Setup (`DbDo_setup.iss`). The dependency DLLs are gathered by `getDbDoDeps.ps1`. To replicate the development layout, keep the program and its subfolders under `C:\DbDo`.

### Architecture: one connection, two interfaces

DbDo maintains a single live database connection and presents it through both the graphical interface and the dot prompt, as described in Part 1. Each MDI child window owns its own manager and cursor, so tables are independent, while the connection and drivers are shared. The cursor is client-side, which is what makes instant sort, filter, and backward navigation possible on file-based databases.

### Coding style

DbDo is written in the "Camel Type" style. The full, authoritative description is a separate file in the help folder, **`CamelType_CSharp.htm`**; consult it for specifics rather than duplicating them here. In brief, it uses Hungarian-style prefixes, lower-camel method names, alphabetized declarations, double-quoted strings, and for-each iteration; database identifiers use lower_snake_case.

### Layout by Code

DbDo builds its dialogs and menus **in code** rather than with a visual designer, so that every control is a standard, screen-reader-friendly Windows control created and labeled explicitly. The label-based-controls helpers assemble a dialog from labels, input boxes, memo boxes, list boxes, and pick boxes with OK/Cancel or custom buttons, keeping tab order and accessible names correct by construction.

### File layout

The source is a single large `DbDo.cs`. Alongside it live the build script, the installer script, the dependency fetcher, the `.inix` configuration, this guide (`DbDo.md`), the README, the coding-style file, and the template databases with their scripts and `report.inix` definitions.
