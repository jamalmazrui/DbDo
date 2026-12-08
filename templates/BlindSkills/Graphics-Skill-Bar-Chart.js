// Graphics-Skill-Bar-Chart.js -- a graphics example: a bar for each skill of lessons, as tall as its count.
//
// Run it with Invoke Script, Alt+V, with BlindSkills open. It opens the lessons table and runs Generate Graphics with its choices made:
// Bar chart of skill, from every record. Change the kind or the column below to try another; the kinds are the ones the
// dialog offers.
// Written by scripts\templateExtras.py; delete this line to keep your own changes.

var sResult = "This script needs DbDo's window.";
if (frm != null) {
  if (frm.showTable("lessons")) sResult = frm.graphics("Bar chart", "skill");
  else sResult = "The lessons table is not in this database.";
}
sResult;
