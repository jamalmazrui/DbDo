---
title: Name the Tables in an Excel Workbook
task: Data and spreadsheets
platform: Windows
language: VBScript
origin: Jamal Mazrui's own prompt
purpose: Have a program give each table in a workbook a Title name, so a screen reader says its row and column headers.
adapt: The detection rules are spelled out step by step; keep that level of detail when you change them.
---

Please write a VBScript program that opens an Excel workbook, and then ensures that each area of tabular data has a unique, workbook-level name. The name could be like "Title" or "ColumnTitle", followed by a numeric suffix to assure the name is unique.

The program should loop through each worksheet. Within each sheet, it should loop through the Areas collection within the range defined by the UsedRange property. Each Area item should be examined to determine whether it contains table-like data. The program will check for a row of column headers. If it finds one, it will also check for a column of row headers. The data area will be named by defining a workbook-level name to the left, top cell of the area. If no column headers were found, no name will be defined. If column headers but not row headers were found, then the name will begin with "ColumnTitle". If row headers were found as well as column headers, then the name will begin with "Title".

The program should consider column headers to exist if the data area (1) has at least 3 rows; (2) has at least 3 columns; (3) has a non-empty string in each cell of the first row; and (4) each of the strings in that row is different from the others.

If column headers exist, the program should check for row headers in a similar manner: checking the first column and determining whether each cell is a non-empty, unique string. 

If row headers exist, the left, top cell of the data area should be named "Title-01", or "Title-02" if the candidate name already exists.

If column headers exist but row headers do not, the left, top cell should be named "ColumnTitle-01", etc.

Use the Names collection of the workbook object to check if a name has already been defined for the left, top cell of the data area. If a name has already been defined, and it contains the "Title" substring, then a new name should not be defined for that cell. If no name has been defined for a table-like data area, or if the name does not include "Title" within it, then a new name should be defined as previously specified.

For coding style, use Hungarian case for variable names: b for boolean, i for integer, n for real number, s for string, d for dictionary object, or o for other object. Use lower camel case for method names.
