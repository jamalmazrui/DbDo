@echo off
rem makeRecipeTrail.cmd -- fills templates\RecipeTrail\RecipeTrail.db with Swahili-coast and Yorkshire recipes from the Wikibooks Cookbook; arguments go to the script.
python "%~dp0makeRecipeTrail.py" %*
exit /b %errorlevel%
