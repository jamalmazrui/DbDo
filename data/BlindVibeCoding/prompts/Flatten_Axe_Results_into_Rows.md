---
title: Flatten Axe Results into Rows
task: Accessibility testing
platform: Any
language: JavaScript
origin: Jamal Mazrui's own prompt
purpose: Turn axe-core's nested results into one record per finding, ready for a table or a database.
adapt: Answer the AI's questions in the prompt, as here, to get it right the first time.
applies: Answer the questions before they are asked
---

The axe-core web accessibility engine produces automated test results in different categories based on test outcome, including violations, passed, inapplicable, and needsreview. Using Camel Type for coding style, please write JavaScript that parses the output, dAxeResults, into an array of dictionaries, aAxeResults. Each item in the array is a dictionary, dResult with the following keys: rule_id, type, path, context, severity, and messages, defined as follows:

rule_id = the name of the rule tested.

type = the type of outcome, e.g., violation or passed.

path = an Xpath or CSS selector indicating the location of the HTML element addressed.

context = a code snippet containing the problem.

severity = the severity or impact of the problem on users with disabilities.

messages = any messages describing the problem or suggesting a solution.

Here are my answers to your questions:

Q. What format does the original dAxeResults come in? Is it the standard axe-core results object with properties like violations, passes, inapplicable, and incomplete?
A. Yes, the standard results object.

Q. For the messages field, should I combine all message types (like help, helpUrl, description) into a single field, or are you looking for specific message properties?
A. Combine all help messages, separated by blank lines. Add an additional "url" key, however for the HelpUrl data, rather than putting that data in the messages value.

Q. Should the code handle all four result categories (violations, passes, inapplicable, incomplete/needsreview), or focus on specific ones?
A. All categories.

Q. For elements that have multiple nodes (since axe can report multiple instances of the same rule violation), should each node become a separate dictionary in the array, or would you prefer them grouped somehow?
A. Each rule violation should be a separate dictionary in the array.
