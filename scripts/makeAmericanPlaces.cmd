@echo off
rem makeAmericanPlaces.cmd -- builds templates\AmericanPlaces\AmericanPlaces.db from the Census Bureau's files; arguments go to the script.
python "%~dp0makeAmericanPlaces.py" %*
exit /b %errorlevel%
