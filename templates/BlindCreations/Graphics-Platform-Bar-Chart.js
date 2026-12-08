// Graphics-Platform-Bar-Chart.js -- a graphics example: a bar for each platform of apps, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with BlindCreations open. It opens the apps table and runs Generate Graphics with its choices made:
// Bar chart of platform, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("apps")) sResult = frm.graphics("Bar chart", "platform");
  else sResult = "The apps table is not in this database.";
}
sResult;
