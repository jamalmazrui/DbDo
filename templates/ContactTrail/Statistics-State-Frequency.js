// Statistics-State-Frequency.js -- a statistics example: how many contacts records hold each state.
//
// Run it with Invoke Script, Alt+V, with ContactTrail open. It opens the contacts table and runs Generate Statistics with its choices made:
// Frequency of state, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("contacts")) sResult = frm.statistics("Frequency", "state");
  else sResult = "The contacts table is not in this database.";
}
sResult;
