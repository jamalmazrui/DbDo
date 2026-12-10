---
title: A Workbook as an INIX File
task: Data and spreadsheets
platform: Windows
language: VBScript
origin: Jamal Mazrui's own prompt
purpose: Turn each sheet of a workbook into a section of a text file you can read line by line.
adapt: Use the format description as a model when you need any custom text format.
---

Using Camel Type for coding style, please write a command-line VBScript program. It takes a file path as a parameter corresponding to a .xlsx file. It creates a file in the current directory with the same root name as the Excel file but a .inix extension instead.

This .inix file is similar to the common .ini format but with significant extensions. Such a file is divided into sections, or records, where the name of a record is unique, and it is enclosed in square brackets. In each record are key-value pairs like the following:

[Record1]
key1 = value1
key2 = value2
key3 = value3

Space characters before or after the = sign between the key and value are not significant.

A feature extension of .inix over .ini format is that a value can contain multiple lines of text, enclosed with the grave accent mark, similar to a multiline string in JavaScript. In such a case, the syntax is as follows:

key = `
line1
line2
line3
`

The initial and terminating carriage return/line feeds are not considered to be part of the value.

In the output file, each record name should be the name of a sheet in the workbook (enclosed in square brackets). In each record, each key-value pair should correspond to a cell in the UsedRegion of the sheet. The key name is the cell address, e.g., "a1", "B1", "C1", etc. The value is the string version of the cell value, trimmed. If such a value is an empty string, that cell address should be skipped. Thus, only cells with non-empty values are listed in each record. The order of the cells in the UsedRegion is left-to-right and top-to-bottom. For example, all cells in the first row would be listed before all cells in the second row.
