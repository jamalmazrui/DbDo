// Statistics-Words-Summary.js -- a statistics example: the range, middle and spread of words in resolutions.
//
// Run it with Invoke Script, Alt+V, with ACBResolutions open. It opens the resolutions table and runs Generate Statistics with its choices made:
// Summary of words, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("resolutions")) sResult = frm.statistics("Summary", "words");
  else sResult = "The resolutions table is not in this database.";
}
sResult;
