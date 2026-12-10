@echo off
rem makeBlindVibeCoding.cmd -- builds templates\BlindVibeCoding\BlindVibeCoding.db from the lists in data\BlindVibeCoding and the kit's Homer Skills; arguments go to the script.
python "%~dp0makeBlindVibeCoding.py" %*
exit /b %errorlevel%
