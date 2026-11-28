@echo off
rem makeDisabilityEmployment.cmd -- builds templates\DisabilityEmployment\DisabilityEmployment.db from the Disability Employment collection; arguments go to the script.
python "%~dp0makeDisabilityEmployment.py" %*
exit /b %errorlevel%
