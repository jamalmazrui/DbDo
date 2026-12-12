// Statistics-Population-Summary.js -- a statistics example: the range, middle and spread of population in places.
//
// Run it with Invoke Script, Alt+V, with AmericanPlaces open. It opens the places table and runs Generate Statistics with its choices made:
// Summary of population, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("places")) sResult = frm.statistics("Summary", "population");
  else sResult = "The places table is not in this database.";
}
sResult;
