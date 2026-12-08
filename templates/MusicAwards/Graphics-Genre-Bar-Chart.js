// Graphics-Genre-Bar-Chart.js -- a graphics example: a bar for each genre of recordings, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with MusicAwards open. It opens the recordings table and runs Generate Graphics with its choices made:
// Bar chart of genre, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("recordings")) sResult = frm.graphics("Bar chart", "genre");
  else sResult = "The recordings table is not in this database.";
}
sResult;
