// Statistics-Status-Frequency.js -- a statistics example: how many jobs records hold each status.
//
// Run it with Invoke Script, Alt+V, with JobTrail open. It opens the jobs table and runs Generate Statistics with its choices made:
// Frequency of status, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("jobs")) sResult = frm.statistics("Frequency", "status");
  else sResult = "The jobs table is not in this database.";
}
sResult;
