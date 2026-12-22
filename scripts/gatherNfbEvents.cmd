@echo off
rem gatherNfbEvents.cmd -- gathers NFB event recordings as candidates for Blind Skills and Tech Training; arguments go to the script.
python "%~dp0gatherNfbEvents.py" %*
exit /b %errorlevel%
