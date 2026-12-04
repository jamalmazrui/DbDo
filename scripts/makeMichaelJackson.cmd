@echo off
rem makeMichaelJackson.cmd -- builds templates\MichaelJackson\MichaelJackson.db from MusicBrainz; arguments go to the script.
python "%~dp0makeMichaelJackson.py" %*
exit /b %errorlevel%
