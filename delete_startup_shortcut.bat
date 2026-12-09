@echo off
setlocal

set "STARTUP_SHORTCUT_PATH=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\ghsync.lnk"

if not exist "%STARTUP_SHORTCUT_PATH%" (
    echo Startup shortcut not found: "%STARTUP_SHORTCUT_PATH%"
    exit /b 0
)

del /f /q "%STARTUP_SHORTCUT_PATH%"
if errorlevel 1 (
    echo Error: Failed to delete startup shortcut "%STARTUP_SHORTCUT_PATH%".
    exit /b 1
)

echo Startup shortcut deleted: "%STARTUP_SHORTCUT_PATH%"