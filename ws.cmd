@echo off
rem ws <command> ...  - runs ws.py with Python 3.9+ (standard library only; nothing to download).
setlocal
set "WS_DIR=%~dp0"
py -3 -c "import sys; sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul
if not errorlevel 1 goto :py
python -c "import sys; sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul
if not errorlevel 1 goto :python
echo ws: Python 3.9+ not found. See docs\agent-init.md to build the workspace with your coding agent. 1>&2
exit /b 1
:py
py -3 "%WS_DIR%ws.py" %*
exit /b %ERRORLEVEL%
:python
python "%WS_DIR%ws.py" %*
exit /b %ERRORLEVEL%
