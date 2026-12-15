@echo off
rem Spin Rivals Asset Review - local review page. Double-click to start.
cd /d "%~dp0"
where py >nul 2>nul && (py -3 serve.py %* & goto end)
where python >nul 2>nul && (python serve.py %* & goto end)
echo Python was not found. Install it from https://www.python.org/downloads/ (or the Microsoft Store) and try again.
pause
:end
