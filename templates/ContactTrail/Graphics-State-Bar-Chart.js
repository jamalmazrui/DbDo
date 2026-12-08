// Graphics-State-Bar-Chart.js -- a graphics example: a bar for each state of contacts, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with ContactTrail open. It opens the contacts table and runs Generate Graphics with its choices made:
// Bar chart of state, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("contacts")) sResult = frm.graphics("Bar chart", "state");
  else sResult = "The contacts table is not in this database.";
}
sResult;
