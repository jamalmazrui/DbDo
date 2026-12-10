---
title: A Browser Extension That Runs Axe
task: Accessibility testing
platform: Web
language: JavaScript
origin: Jamal Mazrui's own prompt
purpose: Build a Chrome extension that tests the current page with axe-core on a hotkey, saves the results and returns focus to the page.
adapt: Pick a hotkey that does not clash with your screen reader.
---

Please help me create a Chrome browser extension, called "Pax" (standing for "practical accessibility"), that does the following:

* Is invoked via a relatively unique keyboard shortcut.

* Runs the Axe code base on the web page currently open in the browser, testing it for accessibility according to about 100 rules of this open source code base by Deque Systems, available on github.com.

* Automatically saves the Axe results in JSON format to the download folder on a Windows computer, using the technique of clicking a hidden anchor tag created for this purpose.

* Shows a messagebox indicating that the results have been saved.

* When the messagebox is dismissed with the Escape key, focus returns to the last position in the web page being viewed with the Chrome browser.

Please give instructions for all programming library packages that need to be installed for this project. Specify the steps to create the extension, the steps to test it locally, and the steps to publish it as a free extension on the Chrome web store.
