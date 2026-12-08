// Statistics-Rating-Frequency.js -- a statistics example: how many films records hold each rating.
//
// Run it with Invoke Script, Alt+V, with DescribedFilms open. It opens the films table and runs Generate Statistics with its choices made:
// Frequency of rating, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("films")) sResult = frm.statistics("Frequency", "rating");
  else sResult = "The films table is not in this database.";
}
sResult;
