// Statistics-Words-Summary.js -- a statistics example: the range, middle and spread of words in criteria.
//
// Run it with Invoke Script, Alt+V, with WCAG open. It opens the criteria table and runs Generate Statistics with its choices made:
// Summary of words, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("criteria")) sResult = frm.statistics("Summary", "words");
  else sResult = "The criteria table is not in this database.";
}
sResult;
