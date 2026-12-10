---
title: An HTML Form That Saves JSON
task: Interfaces
platform: Web
language: JavaScript
origin: Jamal Mazrui's own prompt
purpose: Build a native HTML form that saves what you type as JSON and closes, so a command line can use it as a dialog.
adapt: Change the fields; keep native controls, which screen readers know best.
---

Please give me the steps to create a form with native HTML controls, asking for "first name", "last name", and "email address", with buttons to submit or cancel the input. If the submit button is activated, then embedded JavaScript code collects the values from the three input fields and saves that data to a file on disk in JSON format called "data.json". 

After saving the form results to disk, the JavaScript code should close the browser window and return control to the command line from which Chrome was launched with "form.html" as an argument. The action of the "Cancel" button should also close the browser window and return control to the command line.

The HTML and JavaScript of the page should be stored in a file called "form.html". To invoke the form, only a web browser is needed, e.g., running Chrome from the Windows command line with form.html as the single parameter.
