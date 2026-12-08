// Statistics-Unit-Price-Summary.js -- a statistics example: the range, middle and spread of unit_price in products.
//
// Run it with Invoke Script, Alt+V, with northwind open. It opens the products table and runs Generate Statistics with its choices made:
// Summary of unit_price, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("products")) sResult = frm.statistics("Summary", "unit_price");
  else sResult = "The products table is not in this database.";
}
sResult;
