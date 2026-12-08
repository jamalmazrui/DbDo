// Statistics-Seconds-Summary.js -- a statistics example: the range, middle and spread of seconds in resources.
//
// Run it with Invoke Script, Alt+V, with LifeSkills open. It opens the resources table and runs Generate Statistics with its choices made:
// Summary of seconds, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("resources")) sResult = frm.statistics("Summary", "seconds");
  else sResult = "The resources table is not in this database.";
}
sResult;
