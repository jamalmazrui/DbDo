@echo off
rem makeBand.cmd -- builds a band's database for DbDo's library from MusicBrainz: makeBand <Band> or makeBand --all;
rem arguments go to the script.
python "%~dp0makeBand.py" %*
exit /b %errorlevel%
