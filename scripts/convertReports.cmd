@echo off
rem convertReports.cmd: runs convertReports.py with the arguments given; see that script.
python "%~dp0convertReports.py" %*
exit /b %errorlevel%
