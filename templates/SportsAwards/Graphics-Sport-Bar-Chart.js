// Graphics-Sport-Bar-Chart.js -- a graphics example: a bar for each sport of athletes, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with SportsAwards open. It opens the athletes table and runs Generate Graphics with its choices made:
// Bar chart of sport, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("athletes")) sResult = frm.graphics("Bar chart", "sport");
  else sResult = "The athletes table is not in this database.";
}
sResult;
