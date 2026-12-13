@echo off
rem makeMLB.cmd -- builds templates\MLB\MLB.db from the Lahman Baseball Database; arguments go to the script.
python "%~dp0makeMLB.py" %*
