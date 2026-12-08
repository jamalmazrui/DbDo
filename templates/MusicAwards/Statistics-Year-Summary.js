// Statistics-Year-Summary.js -- a statistics example: the range, middle and spread of year in recordings.
//
// Run it with Invoke Script, Alt+V, with MusicAwards open. It opens the recordings table and runs Generate Statistics with its choices made:
// Summary of year, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("recordings")) sResult = frm.statistics("Summary", "year");
  else sResult = "The recordings table is not in this database.";
}
sResult;
