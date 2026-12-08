// Graphics-Category-Bar-Chart.js -- a graphics example: a bar for each category of events, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with Beatles open. It opens the events table and runs Generate Graphics with its choices made:
// Bar chart of category, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("events")) sResult = frm.graphics("Bar chart", "category");
  else sResult = "The events table is not in this database.";
}
sResult;
