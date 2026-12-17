@echo off
rem makeBestBooks2026.cmd -- builds templates\BestBooks2026\BestBooks2026.db from the lists in data\BestBooks2026; arguments go to the script.
python "%~dp0makeBestBooks2026.py" %*
exit /b %errorlevel%
