---
title: Build an EPUB Book from Public Web Pages
task: Documents and guides
platform: Any
language: Python
origin: Jamal Mazrui's own prompt
purpose: Have a program fetch public pages that allow it and build an EPUB 3 book with Pandoc, with credits, contents and a glossary.
adapt: Use only pages whose terms allow reuse, and give credit as this prompt does.
applies: Answer the questions before they are asked
---

I want you to create a Python program that creates an EPUB 3 format book for me using Pandoc and files that the program downloads, HTML, CSS, and images -- which are allowed by the website. The ebook should be based on the public web pages of the Web Content Accessibility Guidelines, version 2.2 on w3.org. I want a structure that has an h1 chapter page for each success criterion, where the content starts with its official definition. Subsequently on the page at h2, I then want the official, related "Understanding" page content inserted. 
Please include all freely usable public images in the ebook. Include appropriate front matter pages and a table of contents. Include the official WCAG "Glossary" age at h1 as the last page of the book.

All proper credits should be given to the W3C. In addition, please indicate my authorship of this ebook version, using the following metadata:

---
title: WCAG in a Book
subtitle: An Ebook Version of the Web Content Accessibility Guidelines
author: Jamal Mazrui (with AI assistance), Consultant, Access Success LLC
date: April 9, 2025
---

Here is some Q&A on the assignment where I answer questions that you might have:

Q. Should chapter titles indicate the WCAG level (A, AA, AAA), or just the Success Criterion number and name?
A. Chapter titles should not have numbers, but names only (they will have a natural sequence, but do not put "Chapter 1" in a chapter title. Each chapter corresponding to an SC should consist of its number, a space, its name, a space, then then its level in parens.

Q. Would you like me to include all success criteria from WCAG 2.2, or focus on a specific subset (e.g., only Level A and AA)?
A. All levels: A, AA, and AAA.
Q. For the images, should I include the image descriptions and alternative text as they appear on the W3C site?
A. Yes.
Q. Would you like me to include any additional sections beyond what you've specified (e.g., an introduction explaining WCAG 2.2, conformance levels, etc.)?
A. Yes. As mentioned in the Q&A directions I gave, there should be an h1 "Introduction" page with all overview information before the SC pages. There should also be an h1 "Glossary" page at the end. No pages should text like "Chapter 1" in the title -- names should be used instead).
Q. Would you prefer that I create the entire document at once, or would you like to see a sample chapter first to ensure it meets your expectations?
A. Please do your best to give me a quality first, complete draft to review.
Q. For techniques that apply to multiple success criteria, should I repeat them in each relevant chapter or cross-reference them?
A. Put the full content of the technique in the earliest index order, and then cross-reference to that section thereafter.

Q. For images, should I include the actual image file references or provide descriptions of what the images contain (since you mentioned you use a screen reader)?
A. Use the original URLs for the images and their original alt text from w3.org.

Q. Would you like me to include the "How to Meet" techniques sections for each success criterion, or just focus on the Understanding sections?
A. Just the "Understanding" sections.

Q. Do you want me to organize the success criteria by guideline (e.g., 1.1, 1.2, etc.) with headings, or just have all success criteria as sequential chapters?
A. All SCs should be sequential chapters, but at the start of each such chapter, start with a line like the following:

**Guideline number**: text of guideline

How do you plan to accomplish this assignment? What steps? Do you have questions for me to clarify your understanding?
