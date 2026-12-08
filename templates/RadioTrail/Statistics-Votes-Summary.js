// Statistics-Votes-Summary.js -- a statistics example: the range, middle and spread of votes in stations.
//
// Run it with Invoke Script, Alt+V, with RadioTrail open. It opens the stations table and runs Generate Statistics with its choices made:
// Summary of votes, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("stations")) sResult = frm.statistics("Summary", "votes");
  else sResult = "The stations table is not in this database.";
}
sResult;
