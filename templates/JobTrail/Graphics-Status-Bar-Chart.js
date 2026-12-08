// Graphics-Status-Bar-Chart.js -- a graphics example: a bar for each status of jobs, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with JobTrail open. It opens the jobs table and runs Generate Graphics with its choices made:
// Bar chart of status, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("jobs")) sResult = frm.graphics("Bar chart", "status");
  else sResult = "The jobs table is not in this database.";
}
sResult;
