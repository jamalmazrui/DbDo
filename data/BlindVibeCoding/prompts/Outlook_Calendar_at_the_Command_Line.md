---
title: Outlook Calendar at the Command Line
task: Windows programs
platform: Windows
language: VBScript
origin: Jamal Mazrui's own prompt
purpose: List the day's calendar events at the command line, with plain words such as today and tomorrow.
adapt: The parameter rules are written out in full; do the same for any command you design.
---

Using Camel Type as the coding style, please write a VBScript program that can be run at the Windows command line, using the Microsoft Outlook object model to query the Outlook calendar for events occurring on any particular date. The date would be specified as a command-line parameter. It should accept values in either English or numeric form, e.g., "today", "tomorrow", or "yesterday", or a date-time in a standard string format like "2024-11-10t14:30:00". 

Make the time an optional part of the input parameter, which if specified, limits events described to only those that would be active at the particular time specified plus remaining events for the rest of the day.

If no parameter is specified, the value of "today" should be assumed. If the parameter is "rest", it means events occurring in the rest of today, excluding events that have already ended today. If an invalid parameter is specified, a help message should be printed to the console, describing the input options and their results.

The program should print to the console all calendar events that day, or for the rest of the day as appropriate, with whatever data is available, with each field on a new line. If a field of a calendar event lacks a value, it should not be printed to the console. Otherwise, its field name and value should be separated by a colon and a space.
A blank line should separate the data for each event.
