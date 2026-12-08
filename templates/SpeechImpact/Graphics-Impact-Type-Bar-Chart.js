// Graphics-Impact-Type-Bar-Chart.js -- a graphics example: a bar for each impact_type of speeches, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with SpeechImpact open. It opens the speeches table and runs Generate Graphics with its choices made:
// Bar chart of impact_type, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("speeches")) sResult = frm.graphics("Bar chart", "impact_type");
  else sResult = "The speeches table is not in this database.";
}
sResult;
