// Graphics-Milliseconds-Histogram.js -- a graphics example: how milliseconds spreads across tracks.
//
// Run it with Invoke Script, Alt+V, with chinook open. It opens the tracks table and runs Generate Graphics with its choices made:
// Histogram of milliseconds, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("tracks")) sResult = frm.graphics("Histogram", "milliseconds");
  else sResult = "The tracks table is not in this database.";
}
sResult;
