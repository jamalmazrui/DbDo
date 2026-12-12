@echo off
rem makeBestBooks.cmd -- builds templates\BestBooks\BestBooks.db from the lists in data\BestBooks; arguments go to the script.
python "%~dp0makeBestBooks.py" %*
exit /b %errorlevel%
