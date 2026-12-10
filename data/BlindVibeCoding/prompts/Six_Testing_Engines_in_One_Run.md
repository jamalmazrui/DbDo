---
title: Six Testing Engines in One Run
task: Accessibility testing
platform: Any
language: JavaScript
origin: Jamal Mazrui's own prompt
purpose: Build a Node program that runs six accessibility engines on a page or a list of pages, saving each engine's own JSON with a log.
adapt: Its answered questions show how to settle details before the AI starts; reuse that pattern.
applies: Answer the questions before they are asked; Keep a detailed log, and a short console
---

Please write a Node.js JavaScript program, testWeb.js, that runs six web accessibility testing engines against a URL, or a text file containing a list of URLs, one per line. I want you to use Playwright to drive the Edge browser, open a URL, and then run each test engine in alpha order:

Alfa (SiteImprove Alfa)
Axe (Deque axe-core)
Checker (IBM Accessibility Checker Engine)
Continuum (LevelAccess Continuum)
QualWeb (University of Lisbon QualWeb)
Sniffer (SquizLabs HTML Code Sniffer)

Please create a new subdirectory of the current directory for each page tested. The name of the directory should be based on the title of the web page tested, sanitized for the file system. If a directory by the same name already exists, then a sequential suffix should be added to make a new, unique name, e.g., example-01, example-02, etc.

In .json format, please save the results of each engine's automated tests of the page. Depending on the API of the engine, it may want to process the Playwright page object, the HTML content as a string, or the DOM document inside the browser. Some engine APIs work in the Node/Playwright context, while others work in the browser context via the page.evaluate capability, where the engine JavaScript code is injected into the page and then evaluated.

The output file names should be the engine name plus a .json extension: Alfa.json, Axe.json, Checker.json, Continuum.json, QualWeb.json, and Sniffer.json. Also in that directory, please create page.html, the HTML content of the page saved to disk, and screenshot.png, a screenshot of the page.

Please make sure to only run Playwright/Edge in headless mode. Make the whole code synchronous, using a single instance of Playwright for all engines, which are to be visited sequentially in alpha order. Add debugging and logging support. The program should trap errors so that it continues even if an attempt fails with a particular engine. Ensure that all .json and .log output files are UTF-8 encoded with a BOM.

Here are my answers to questions that you might have:

Q. Should the program automatically detect if the input is a URL or a file path, or should I expect a command-line argument to specify the input type?
A. Check if a file exists by that name, and if not, assume a URL. Catch errors if the argument is invalid for both a file name and a URL.

Q. Should I log the error details for each failed engine, or simply note that it failed?
A. Log the error details.

Q. Are there any specific fields or structure you prefer in the JSON results for each engine, or should I use the default output format provided by the engine's API?
A. Only use JSON data provided by the engine API -- do not create any new data by yourself. However, if there are API parameters that permit you to retrieve more test result data than the default, then please retrieve as much data as possible -- using only JSON names and values provided by the source engine.

Q. Should I assume that the required npm packages (Playwright, siteimprove-alfa, axe-core, accessibility-checker, qualweb, html_codesniffer) are already installed, or should the program include installation instructions or a package.json file?
A. In a comment block, include installation instructions for all packages needed, and create a package.json file for this project as well.

Q. What characters should be sanitized from the page title when creating the directory name? Should I replace spaces with hyphens, remove special characters, or use a more specific sanitization method?
A. Make the output directory name As close to the page title verbatim as possible, except for removing illegal characters on major OS file systems. Remove duplicative space or punctuation sequences if they result from the dropping of illegal characters, e.g., reduce a sequence of multiple spaces into a single one.

Q. What level of logging detail do you require? Should I log every step, or only errors and significant events?
A. Only errors and significant events.

Q. Should the program overwrite an existing output directory (e.g., "example-01") if one already exists and the same page title comes up again in a future run?
A. No. The program should create a new, unique directory by incrementing a sequential suffix, e.g., example-02, example-03, example-04.

Q. Do you want the logs printed to the console, saved to a file, or both?
A. Save the log to a file called session.log in the output directory. Use status messages like the following printed to the console:

Opening http://example.com
Running Axe
Results: 3 inapplicable, 4 pass, 5 unknown, 6 violations

The Results line will vary by engine, but each should include issue types and counts according to the engine API. Issue types should be listed in alpha order.

Before you proceed with this assignment, please tell me the steps of your execution plan. Do you have clarification questions for me?

N
