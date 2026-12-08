// Statistics-Minutes-Summary.js -- a statistics example: the range, middle and spread of minutes in lessons.
//
// Run it with Invoke Script, Alt+V, with BlindSkills open. It opens the lessons table and runs Generate Statistics with its choices made:
// Summary of minutes, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("lessons")) sResult = frm.statistics("Summary", "minutes");
  else sResult = "The lessons table is not in this database.";
}
sResult;
