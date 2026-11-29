@echo off
rem makeWCAG.cmd -- builds templates\WCAG\WCAG.db from WCAG in a Book; arguments go to the script.
python "%~dp0makeWCAG.py" %*
exit /b %errorlevel%
