@echo off
rem makeWCAG.cmd -- builds templates\WCAG\WCAG.db from the W3C's WCAG repository; arguments go to the script.
python "%~dp0makeWCAG.py" %*
exit /b %errorlevel%
