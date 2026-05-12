@echo off
REM PolyBrief one-touch start (Windows).
REM Double-click this file or run it from a terminal in the project root.
REM Internally calls PowerShell with execution-policy bypass.

setlocal
set "SCRIPT_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%start.ps1" %*
endlocal
