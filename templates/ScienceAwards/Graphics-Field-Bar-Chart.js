// Graphics-Field-Bar-Chart.js -- a graphics example: a bar for each field of scientists, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with ScienceAwards open. It opens the scientists table and runs Generate Graphics with its choices made:
// Bar chart of field, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("scientists")) sResult = frm.graphics("Bar chart", "field");
  else sResult = "The scientists table is not in this database.";
}
sResult;
