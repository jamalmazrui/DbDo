---
title: Git Line Endings for Windows Scripts
file_name: .gitattributes
kind: Version control
tool: Git
purpose: Keep Windows scripts in the line endings Windows needs, wherever the repository is cloned.
applies: Work in small steps you can undo
---

# .gitattributes -- let Git normalize text, but keep Windows scripts in CRLF so cmd.exe and PowerShell run them.
* text=auto
*.cmd text eol=crlf
*.bat text eol=crlf
*.ps1 text eol=crlf
*.iss text eol=crlf
*.exe binary
*.db binary
*.zip binary
