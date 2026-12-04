@echo off
rem makeAwards.cmd -- builds templates\FilmAwards\FilmAwards.db and templates\BookAwards\BookAwards.db from data\Awards and Wikidata; arguments go to the script.
python "%~dp0makeAwards.py" %*
exit /b %errorlevel%
