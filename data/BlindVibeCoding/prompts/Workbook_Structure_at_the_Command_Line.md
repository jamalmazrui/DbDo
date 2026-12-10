---
title: Workbook Structure at the Command Line
task: Data and spreadsheets
platform: Windows
language: VBScript
origin: Jamal Mazrui's own prompt
purpose: Print an overview of a workbook: its properties, sheets, data regions, headers, formulas and charts.
adapt: Trim the list of facts to what helps you find your way.
---

Please write a VBScript program, xlsxProperties.vbs, that can be run at the Windows command line, printing to the console an overview of the structure and important attributes of an Excel workbook, passed as a parameter on the command line.

The output should include the following information:

* The name and value of all non-empty builtin document properties of the workbook, including the name of its creator and the date and time last modified (e.g., November 11, 2024 at 2:30 PM).

* The full name (including path) of each recent file opened.

* The number of sheets in the workbook, followed by a summary of each sheet.

* Each summary of a sheet should include its name, the address of its UsedRange property, and the number of columns and rows in that range.

Each summary of a sheet should include the number of data regions it contains, followed by a synopsis of each region. The list of regions should be calculated based on the Cell.currentRegion property of every cell with a value. A data region should be included in the list of regions by specifying its range address. The currentRegion address should be considered for every non-empty cell on the sheet. A region should be dropped from consideration if it is wholly enclosed by another, larger region.

* Each synopsis of a data region should indicate its title if present, its range, number of columns, number of rows, whether it is a data table, pivot table, or chart, whether it appears to have column headers, whether it appears to have row labels, and whether it includes formulas, comments, or hyperlinks. If column headers or row labels appear to be present, their names should be stated sequentially.
