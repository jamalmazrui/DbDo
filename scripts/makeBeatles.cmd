@echo off
rem makeBeatles.cmd -- builds templates\Beatles\Beatles.db, fetching its pages when due; arguments go to the script.
python "%~dp0makeBeatles.py" %*
exit /b %errorlevel%
