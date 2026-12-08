// Graphics-Kind-Bar-Chart.js -- a graphics example: a bar for each kind of articles, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with BrailleMonitor open. It opens the articles table and runs Generate Graphics with its choices made:
// Bar chart of kind, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("articles")) sResult = frm.graphics("Bar chart", "kind");
  else sResult = "The articles table is not in this database.";
}
sResult;
