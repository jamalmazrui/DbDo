// Graphics-Format-Bar-Chart.js -- a graphics example: a bar for each format of resources, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with LifeSkills open. It opens the resources table and runs Generate Graphics with its choices made:
// Bar chart of format, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("resources")) sResult = frm.graphics("Bar chart", "format");
  else sResult = "The resources table is not in this database.";
}
sResult;
