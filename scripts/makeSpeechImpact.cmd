@echo off
rem makeSpeechImpact.cmd -- builds templates\SpeechImpact\SpeechImpact.db from the lists in data\SpeechImpact; arguments go to the script.
python "%~dp0makeSpeechImpact.py" %*
exit /b %errorlevel%
