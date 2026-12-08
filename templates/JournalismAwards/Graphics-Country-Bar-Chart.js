// Graphics-Country-Bar-Chart.js -- a graphics example: a bar for each country of journalists, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with JournalismAwards open. It opens the journalists table and runs Generate Graphics with its choices made:
// Bar chart of country, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("journalists")) sResult = frm.graphics("Bar chart", "country");
  else sResult = "The journalists table is not in this database.";
}
sResult;
