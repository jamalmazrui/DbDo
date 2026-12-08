// Statistics-Born-Summary.js -- a statistics example: the range, middle and spread of born in scientists.
//
// Run it with Invoke Script, Alt+V, with ScienceAwards open. It opens the scientists table and runs Generate Statistics with its choices made:
// Summary of born, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("scientists")) sResult = frm.statistics("Summary", "born");
  else sResult = "The scientists table is not in this database.";
}
sResult;
