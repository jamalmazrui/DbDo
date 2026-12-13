// Graphics-Position-Bar-Chart.js -- a graphics example: a bar for each position of fielders, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with MLB open. It opens the fielders table and runs Generate Graphics with its choices made:
// Bar chart of position, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("fielders")) sResult = frm.graphics("Bar chart", "position");
  else sResult = "The fielders table is not in this database.";
}
sResult;
