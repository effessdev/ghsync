@echo off
setlocal

set "SHORTCUT_PATH=%APPDATA%\Microsoft\Windows\Start Menu\Programs\ghsync.lnk"

if not exist "%SHORTCUT_PATH%" (
    echo Shortcut not found: "%SHORTCUT_PATH%"
    exit /b 0
)

del /f /q "%SHORTCUT_PATH%"
if errorlevel 1 (
    echo Error: Failed to delete shortcut "%SHORTCUT_PATH%".
    exit /b 1
)

echo Shortcut deleted: "%SHORTCUT_PATH%"