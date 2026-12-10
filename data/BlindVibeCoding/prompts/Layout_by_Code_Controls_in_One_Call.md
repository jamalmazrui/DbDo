---
title: Layout by Code: Controls in One Call
task: Interfaces
platform: Web
language: JavaScript
origin: Jamal Mazrui's own prompt
purpose: Build a small library that makes each native control, with its accessible name and state, in one function call, placing it for you.
adapt: The same idea works for desktop dialogs; the Homer kit's Lbc does it for Windows.
---

Please create a JavaScript library called "Layout by Code", abbreviated as "Lbc". Each function should begin with the "Lbc" prefix. There should be a single function call to create each of several types of native controls: button, checkbox, listbox, single-line textbox, multi-line textbox, and radio button.

For example, the function called "LbcCreateButton" would have a parameter called "name" for the name of the button to be created. The function "LbcCreateCheckbox" would have parameters for the "name" and "state" of the checkbox. The function "LbcCreateListbox" would have parameters for the "name" and "value" of a select list, where the "value" is an array indicating the content of each item in the list.

These functions should abstract the specifics of how each native control is created, since the syntax varies for creating an accessible name , value, or state, depending on the type of control. Every time such a function is called, it should append a control to the web page, either to the right of the previous control, or below the previous control. Each control added should also result in a JavaScript object that is added to a global array containing references to all the controls created.
