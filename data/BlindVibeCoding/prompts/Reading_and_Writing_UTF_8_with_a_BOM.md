---
title: Reading and Writing UTF-8 with a BOM
task: Windows programs
platform: Windows
language: VBScript
origin: Jamal Mazrui's own prompt
purpose: Write a matched pair of functions that save and read UTF-8 text, with unit tests and an explanation of each step.
adapt: Ask for the same pair in each language you use, with the same names.
---

Create a VBScript function in Camel Type called fileWrite, taking two parameters, sFile and sText. The function should save the string of text in the variable sText to the file sFile, and then return true or false depending on success. The file should be UTF-8 encoded with a BOM. Please explain each step, including the ADODB stream, its properties, and functions used such as chr, chrb, or chrw.

Also create a companion function, fileRead, taking sFile as a single parameter. It should properly read a UTF-8 encoded text file, either with or without a BOM, and return the contents as a string. Include unit tests to ensure that the functions are working as intended.
