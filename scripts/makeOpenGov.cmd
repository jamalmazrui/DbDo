@echo off
rem makeOpenGov.cmd -- builds templates\OpenGov\OpenGov.db from the opengov_doc collection; arguments go to the script.
python "%~dp0makeOpenGov.py" %*
exit /b %errorlevel%
