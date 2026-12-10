---
title: INIX: A Readable Settings Format in Three Languages
task: Windows programs
platform: Any
language: Python
origin: Jamal Mazrui's own prompt
purpose: Specify a text format precisely enough that an AI writes the same reader and writer, with tests, in JavaScript, Python and VBScript.
adapt: The sample file at the end doubles as the test data; give one for any format you design.
---

I want to define and support a text file format, INIX, which extends the common INI format. Every .ini file is also a .inix file in terms of data interpretation. A .inix file, however, can also represent several data types, not just single-line strings.

A .inix file is divided into sections, where the name of a section is unique, and it is enclosed in square brackets. In each section are key-value pairs like the following:

[Section1]
key1 = value1
key2 = value2
key3 = value3

The key is not case sensitive, but its original case should be preserved, not converted to all upper case or all lower case. Space characters before or after the = sign between the key and value are not significant. Also, quote characters can optionally surround the value.

A feature extension of .inix over .ini format is that a value can contain multiple lines of text, enclosed with the grave accent mark, similar to a multiline string in JavaScript. In such a case, the syntax is as follows:

key = `
line1
line2
line3
`

The initial and terminating carriage return/line feeds are not considered to be part of the value. The program should keep track of whether it is examining a line that is part of a multiline string, so it should not, for example, look for a section heading or a key-value pair inside this verbatim value.

Except for lines inside a multiline string, all lines of text should be fully trimmed. An initial semicolon character on a line indicates a comment, so that line should be ignored unless it is part of a multiline string value.

All .inix values are stored as strings of text. However, they can also indicate their intended type as follows:

- If double quote marks or grave accent marks surround the value, then it should be considered to have a type of string.

- If the value is true, false, y, n, 1, or 0, then it should be considered to be of Boolean type with an inference of true or false.

-If the value consists of digits only, then it should be considered to be of type integer. A leading zero is insignificant. Thus, 01 means an integer whereas 1 indicates a boolean value of true.

- If the value consists only of digits and a single decimal point, then it should be considered to be of type real number.

- If the value is in the ISO date-time format of yyyy-mm-ddThh:mm:ss, then it should be considered to be of type date-time.

- If the value consists of values separated by either commas or line endings, then the value should be considered to be of type list, where item types are inferred according to previous inference guidelines.

- If the value consists of key: value pairs, separated by either commas or line endings, then the value should be considered to be of type dictionary, where the keys are strings and the values are inferred according to previous inference guidelines.

- If the value is not enclosed in quotes and does not fit one of the specific templates mentioned above, then it should be considered a single-line string. 

Please note examples of these different value types in the content of the sample.inix file pasted at the end of this prompt.

Given this definition of INIX format, please write two complementary functions in three different programming languages: JavaScript, Python, and VBScript. Always use Camel Type for coding style. 

The inixRead function takes one parameter, sFile, corresponding to the .inix file to read. It returns a dictionary, dInix, which captures the .inix data in memory. dInix is a dictionary of dictionaries. At the top level, the keys correspond to section names in the .inix file. Each value associated with a key is of type dictionary, with keys corresponding to keys in that .inix section, and values corresponding to the associated values of those keys in the .inix file. Value types are inferred according to inference guidelines stated in the INIX definition.

The complementary function is inixWrite, which takes two parameters, sFile, and dInix, corresponding to the .inix file for saving the dInix dictionary of data.

The inixRead and inixWrite functions should call another pair of complementary functions: fileRead and fileWrite. fileRead takes a single parameter, sFile, corresponding to a utf-8 encoded text file, either with or without a BOM. The function returns a string. The inixRead function should call fileRead to get the string to parse into a dictionary of dictionaries.

The inixWrite function should call fileWrite, which takes two parameters, sFile and sText. The function saves sText to a utf-8 encoded text file, sFile, including an initial BOM.

The inixRead function should call a function called parseValue, which takes sValue as a parameter. The function infers the type from its string representation, and then returns that type. Conversely, inixWrite calls a function called formatValue, which takes vValue as data of any type, and then returns a string representation. A date-time should be returned as an ISO formatted string to be written to the .inix file. A Boolean should be returned as the letter 'y' or 'n' by itself. A multiline string should be enclosed by grave accents and line endings, as described above. A list or dictionary should be output in the multiline format with line endings, as opposed to the single line format with commas. A list or dictionary is not surrounded by quotes or grave accents. If the value does not meet the criteria for a value other than single-line string, then it should be output as such without enclosing quotes. If the type is string but its string representation could be misinterpreted as a different type, then the value should be enclosed in quotes to remove ambiguity.

For each of the three languages, please also create a program that runs unit tests to validate that the inixRead and inixWrite functions are working as intended. Since the same data can be represented in different ways within a .inix file, e.g, a single-line string either with or without quotes, or a list separated by commas or line endings, the test of accuracy should not be the literal text in a .inix file but the in-memory representation as a dictionary of dictionaries, and whether those comparison of values are the same from before and export and after an import.

Across languages, try to use the same constant, variable, and function names, as well as the same algorithms and logical flows.

Below is the content of a text file, sample.inix, which should be used in the unit tests for reading and writing between a .inix file on disk and a dictionary of dictionaries in memory:

[Section1]
; bare, single-line string value
sKey1 = value

; quoted, single-line string value
sKey2 = "value"

; multiline string value
sKey3 = `
line1
line2
line3
`

; integer value
sKey4 = 10

; real number value
sKey5 = 9.8

; Boolean value
sKey6 = true

; Boolean value
sKey7 = n

; Boolean value
sKey8 = 0

; date value
sKey9 = 2025-01-05

; date and time value
sKey10 = 2025-01-04t13:30
[Section2]
; single-line list value
sKey11 = item1, item2, item3

; multiline list value
sKey12 =
item1
item2
item3

; single line dictionary value
sKey13 = key1: value1, key2: value2, key3: value3

; multiline dictionary value
sKey14 =
key1: value1
key2: value2
key3: value3
