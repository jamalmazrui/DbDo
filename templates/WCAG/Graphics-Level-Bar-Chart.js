// Graphics-Level-Bar-Chart.js -- a graphics example: a bar for each level of criteria, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with WCAG open. It opens the criteria table and runs Generate Graphics with its choices made:
// Bar chart of level, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("criteria")) sResult = frm.graphics("Bar chart", "level");
  else sResult = "The criteria table is not in this database.";
}
sResult;
