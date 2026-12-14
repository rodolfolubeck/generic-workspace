@echo off
rem Thin wrapper: ws <command> ...
where py >nul 2>nul && (py -3 "%~dp0ws.py" %* & exit /b %errorlevel%)
python "%~dp0ws.py" %*
