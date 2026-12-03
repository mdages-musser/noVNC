@echo off
rem Double-click launcher for the B&R VNC tools: installs the pinned Python, builds .venv, starts the
rem proxy on 127.0.0.1:6080 and opens the launcher window. Same as `mise run start`; see utils\br\README.md.
setlocal
cd /d "%~dp0"

where mise >nul 2>&1
if errorlevel 1 (
	echo mise is not installed or not on PATH.
	echo Install it with:  winget install jdx.mise
	echo then open a new window and run this again.
	goto :fail
)

rem The person double-clicking this chose to run this repo, so trust its mise.toml without a prompt.
mise trust --quiet "%~dp0mise.toml" || goto :fail
mise install || goto :fail
mise run start || goto :fail
exit /b 0

:fail
echo.
echo Launch failed -- see the messages above.
pause
exit /b 1
