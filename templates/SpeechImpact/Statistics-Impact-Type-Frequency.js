// Statistics-Impact-Type-Frequency.js -- a statistics example: how many speeches records hold each impact_type.
//
// Run it with Invoke Script, Alt+V, with SpeechImpact open. It opens the speeches table and runs Generate Statistics with its choices made:
// Frequency of impact_type, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("speeches")) sResult = frm.statistics("Frequency", "impact_type");
  else sResult = "The speeches table is not in this database.";
}
sResult;
