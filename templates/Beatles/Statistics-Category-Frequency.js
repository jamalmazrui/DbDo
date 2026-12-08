// Statistics-Category-Frequency.js -- a statistics example: how many events records hold each category.
//
// Run it with Invoke Script, Alt+V, with Beatles open. It opens the events table and runs Generate Statistics with its choices made:
// Frequency of category, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("events")) sResult = frm.statistics("Frequency", "category");
  else sResult = "The events table is not in this database.";
}
sResult;
