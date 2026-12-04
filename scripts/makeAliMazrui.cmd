@echo off
rem makeAliMazrui.cmd -- builds templates\AliMazrui\AliMazrui.db from a clone of github.com/JamalMazrui/AliMazrui; arguments go to the script.
python "%~dp0makeAliMazrui.py" %*
exit /b %errorlevel%
