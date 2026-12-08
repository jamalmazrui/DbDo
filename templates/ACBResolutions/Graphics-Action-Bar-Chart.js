// Graphics-Action-Bar-Chart.js -- a graphics example: a bar for each action of resolutions, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with ACBResolutions open. It opens the resolutions table and runs Generate Graphics with its choices made:
// Bar chart of action, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("resolutions")) sResult = frm.graphics("Bar chart", "action");
  else sResult = "The resolutions table is not in this database.";
}
sResult;
