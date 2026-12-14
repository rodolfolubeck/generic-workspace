@echo off
rem ws <command> ...  - uses Python 3.9+ when present, otherwise bin\ws.exe (no install needed).
setlocal
set "WS_DIR=%~dp0"
py -3 -c "import sys; sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul
if not errorlevel 1 goto :py
python -c "import sys; sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul
if not errorlevel 1 goto :python
if exist "%WS_DIR%bin\ws.exe" goto :exe
echo ws: no Python 3.9+ and no bin\ws.exe. See docs\agent-init.md to build the workspace with your coding agent. 1>&2
exit /b 1
:py
py -3 "%WS_DIR%ws.py" %*
exit /b %ERRORLEVEL%
:python
python "%WS_DIR%ws.py" %*
exit /b %ERRORLEVEL%
:exe
set "WS_ROOT=%WS_DIR:~0,-1%"
"%WS_DIR%bin\ws.exe" %*
exit /b %ERRORLEVEL%
