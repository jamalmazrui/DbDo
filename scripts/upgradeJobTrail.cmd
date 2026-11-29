@echo off
rem upgradeJobTrail.cmd -- brings a JobTrail database up to the current design, adding and never removing; arguments go to the script.
python "%~dp0upgradeJobTrail.py" %*
exit /b %errorlevel%
