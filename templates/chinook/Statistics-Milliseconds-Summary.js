// Statistics-Milliseconds-Summary.js -- a statistics example: the range, middle and spread of milliseconds in tracks.
//
// Run it with Invoke Script, Alt+V, with chinook open. It opens the tracks table and runs Generate Statistics with its choices made:
// Summary of milliseconds, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("tracks")) sResult = frm.statistics("Summary", "milliseconds");
  else sResult = "The tracks table is not in this database.";
}
sResult;
