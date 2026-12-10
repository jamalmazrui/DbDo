---
title: Visual Studio Code Settings for Screen Readers
file_name: .vscode/settings.json
kind: Editor settings
tool: Visual Studio Code
purpose: Turn on screen reader optimization, sounds for errors and finished tasks, and quiet the visual extras.
---

{
  // Settings for a screen reader user. Setting names change between versions: if one is greyed out,
  // search for its words in Settings (Control+Comma).
  "editor.accessibilitySupport": "on",
  "editor.minimap.enabled": false,
  "editor.quickSuggestions": { "other": "off", "comments": "off", "strings": "off" },
  "editor.insertSpaces": false,
  "files.encoding": "utf8bom",
  "files.eol": "\r\n",
  "accessibility.signals.lineHasError": { "sound": "on", "announcement": "auto" },
  "accessibility.signals.lineHasWarning": { "sound": "on", "announcement": "auto" },
  "accessibility.signals.taskCompleted": { "sound": "on", "announcement": "auto" },
  "accessibility.signals.taskFailed": { "sound": "on", "announcement": "auto" },
  "accessibility.signals.chatResponseReceived": { "sound": "on", "announcement": "auto" }
}
