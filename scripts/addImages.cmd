@echo off
rem addImages.cmd -- gives template tables with Wikidata ids an image field; arguments go to the script.
python "%~dp0addImages.py" %*
exit /b %errorlevel%
