// Statistics-Minutes-Summary.js -- a statistics example: the range, middle and spread of minutes in presentations.
//
// Run it with Invoke Script, Alt+V, with TechTraining open. It opens the presentations table and runs Generate Statistics with its choices made:
// Summary of minutes, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("presentations")) sResult = frm.statistics("Summary", "minutes");
  else sResult = "The presentations table is not in this database.";
}
sResult;
