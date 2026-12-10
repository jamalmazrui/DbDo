---
title: Test Pages by Hand and by Automation
task: Accessibility testing
platform: Windows
language: Python
origin: Jamal Mazrui's own prompt
purpose: Build a program that lets you browse a page yourself, then tests it with axe-core and IBM's checker and saves JSON, Excel and HTML reports.
adapt: The naming rules at the end are Camel Type; replace them with your own style if you have one.
---

Please write a Python program using the Microsoft Playwright package to control the Edge browser. Use the synchronous version of the API with Python. The code should do the following:

* From the Windows command line, launch Edge via Playwright.

* Start a loop. Temporarily Disconnect from the running instance of Edge and present a console-mode input prompt.

* After the user operates Edge manually and opens a web page of interest, the user would then make the console window active again and press Enter at the input prompt. This should reconnect automated control of the browser.

* Via automation, inject and run the Axe web accessibility testing, JavaScript code base against the page content in the browser window.

* Save the Axe test results to disk in JSON format. 

* Also use these JSON results to create an Excel spreadsheet file (.xlsx extension) as another form of output. Base the Excel column names on the API fields returned by the Axe API. Each row should describe an Axe rule violation.

* Further create similar, tabular output as an HTML file, making use of a Handlebars or similar package if useful. Add suitable CSS to optimize styling for readability.

* Similarly, inject and run the code base from the "IBM Equal Access Toolkit", also called "Accessibility Checker", and save the results to disk in JSON format, as well as generating output as HTML and XLSX reports using the IBM API.

* Base the names of all output files on the title of the web page that was tested for accessibility. Remove or replace characters, as needed, in order for the file name to be valid on Windows. Add a numeric suffix before the file extension in order to avoid overwriting an existing file by the same name, e.g., adding "-001" as a suffix, then "-002", etc.

* Return to the input prompt again and disconnect temporarily from automation so the user can open another page to test and repeat the process.

* The user should be able to close the console-mode session by pressing the Control+C key.

For naming conventions, please use Hungarian notation for variable names with the following prefix characters in llower case, to be followed by the rest of the variable name in Pascal case: s for string, i for integer, b for boolean, l for list, d for dictionary, f for file, and n for real number. If an object is of a different type than the preceding ones listed, then use the llower case version of the class name as the prefix part of the variable name, or use a common abbreviation for the object as the prefix.

Use camel case for method names.
