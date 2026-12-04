@echo off
rem makeLifeSkills.cmd -- builds templates\LifeSkills\LifeSkills.db from the lists in data\LifeSkills; arguments go to the script.
python "%~dp0makeLifeSkills.py" %*
exit /b %errorlevel%
