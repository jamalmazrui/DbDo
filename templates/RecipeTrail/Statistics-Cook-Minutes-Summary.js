// Statistics-Cook-Minutes-Summary.js -- a statistics example: the range, middle and spread of cook_minutes in recipes.
//
// Run it with Invoke Script, Alt+V, with RecipeTrail open. It opens the recipes table and runs Generate Statistics with its choices made:
// Summary of cook_minutes, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("recipes")) sResult = frm.statistics("Summary", "cook_minutes");
  else sResult = "The recipes table is not in this database.";
}
sResult;
