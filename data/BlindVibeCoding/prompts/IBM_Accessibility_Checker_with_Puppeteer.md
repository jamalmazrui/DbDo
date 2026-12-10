---
title: IBM Accessibility Checker with Puppeteer
task: Accessibility testing
platform: Windows
language: JavaScript
origin: Jamal Mazrui's own prompt
purpose: Build a command-line tool that tests a web page with IBM's Accessibility Checker and saves JSON, HTML and Excel reports.
adapt: Change the engine or browser; keep the rule about never overwriting an earlier report.
---

Write a program that uses JavaScript and Node.js to run the Edge browser via the Puppeteer API on Windows. The program should take a URL as a command-line parameter. It should open the corresponding web page in Edge. It should then retrieve the Accessibility Checker code from a reliable CDN source, inject it into the page, run tests of all rules, and then produce output in multiple formats via the API: output files as JSON, HTML, and XLSX. 

Each output file should have its root name based on the title of the web page tested, eliminating illegal characters in a file name. If an existing file has the same name, do not replace it. Instead, add a suffix like "-01", "-02", etc., at the end of the root name of the file, just before the file extension.

Please also give instructions on how to install all needed packages, and how to produce a stand-alone Windows executable version of the program using the pkg package. 

Please produce all output files using methods of the IBM Accessibility Checker Engine (ACE) API, without additional packages for retrieving a web page or producing .json, .html, and .xlsx files. Native methods of this API can export to all three formats on disk.

Please only use "await" syntax for synchronous operations. Do not use "promise/resolve" syntax.
