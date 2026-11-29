@echo off
rem makeAccessICT.cmd -- builds templates\AccessICT\AccessICT.db from the Access ICT collection; arguments go to the script.
python "%~dp0makeAccessICT.py" %*
exit /b %errorlevel%
