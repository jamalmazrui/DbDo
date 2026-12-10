---
title: Editor Settings for Listening to Code
file_name: .editorconfig
kind: Editor settings
tool: Any editor with EditorConfig support
purpose: Keep files in one encoding, line ending and indentation, so a screen reader hears code the same way in every file.
applies: Read code by structure
---

# .editorconfig -- one encoding, line ending and indentation for the whole project.
# Tabs let a screen reader report indentation as a count of levels, one key press each.
root = true

[*]
charset = utf-8
end_of_line = crlf
indent_style = tab
insert_final_newline = true
trim_trailing_whitespace = true

[*.{cs,py,js,ps1,md,inix}]
charset = utf-8-bom

[*.{cmd,bat}]
charset = utf-8

[*.md]
trim_trailing_whitespace = false

[*.{yml,yaml}]
indent_style = space
indent_size = 2
