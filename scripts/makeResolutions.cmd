@echo off
rem makeResolutions.cmd -- builds templates\ACBResolutions and templates\NFBResolutions from acb.org, nfb.org and the magazines; arguments go to the script.
python "%~dp0makeResolutions.py" %*
exit /b %errorlevel%
