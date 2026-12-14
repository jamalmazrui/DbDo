// Statistics-Terms-Frequency.js -- a statistics example: how many collections records hold each terms.
//
// Run it with Invoke Script, Alt+V, with OpenKnowledge open. It opens the collections table and runs Generate Statistics with its choices made:
// Frequency of terms, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("collections")) sResult = frm.statistics("Frequency", "terms");
  else sResult = "The collections table is not in this database.";
}
sResult;
