@echo off
rem makeOpenKnowledge.cmd -- rebuilds templates\OpenKnowledge\OpenKnowledge.db from the Open Knowledge directory; arguments go to the script.
python "%~dp0makeOpenKnowledge.py" %*
exit /b %errorlevel%
