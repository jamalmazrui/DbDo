@echo off
rem refreshReferenceCopies.cmd -- puts back reference databases' working copies that have drifted from their templates; arguments go to the script.
python "%~dp0refreshReferenceCopies.py" %*
exit /b %errorlevel%
