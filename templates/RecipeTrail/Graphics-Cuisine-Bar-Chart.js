// Graphics-Cuisine-Bar-Chart.js -- a graphics example: a bar for each cuisine of recipes, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with RecipeTrail open. It opens the recipes table and runs Generate Graphics with its choices made:
// Bar chart of cuisine, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("recipes")) sResult = frm.graphics("Bar chart", "cuisine");
  else sResult = "The recipes table is not in this database.";
}
sResult;
