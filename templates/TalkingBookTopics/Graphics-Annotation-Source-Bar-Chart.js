// Graphics-Annotation-Source-Bar-Chart.js -- a graphics example: a bar for each annotation_source of books, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with TalkingBookTopics open. It opens the books table and runs Generate Graphics with its choices made:
// Bar chart of annotation_source, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("books")) sResult = frm.graphics("Bar chart", "annotation_source");
  else sResult = "The books table is not in this database.";
}
sResult;
