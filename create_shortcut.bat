@echo off
setlocal

set "PROJECT_DIR=%~dp0"
if "%PROJECT_DIR:~-1%"=="\" set "PROJECT_DIR=%PROJECT_DIR:~0,-1%"
set "SCRIPT_PATH=%PROJECT_DIR%\main.py"
set "SHORTCUT_PATH=%APPDATA%\Microsoft\Windows\Start Menu\Programs\ghsync.lnk"

set "TARGET_EXE="
for /f "delims=" %%P in ('where pythonw.exe 2^>nul') do (
    if not defined TARGET_EXE set "TARGET_EXE=%%P"
)
if not defined TARGET_EXE (
    for /f "delims=" %%P in ('where python.exe 2^>nul') do (
        if not defined TARGET_EXE set "TARGET_EXE=%%P"
    )
)
if not defined TARGET_EXE (
    echo Error: Neither pythonw.exe nor python.exe was found in PATH.
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$ws = New-Object -ComObject WScript.Shell; " ^
    "$sc = $ws.CreateShortcut('%SHORTCUT_PATH%'); " ^
    "$sc.TargetPath = '%TARGET_EXE%'; " ^
    "$sc.Arguments = '\"%SCRIPT_PATH%\"'; " ^
    "$sc.WorkingDirectory = '%PROJECT_DIR%'; " ^
    "$sc.Save()"

if errorlevel 1 (
    echo Error: Failed to create shortcut.
    exit /b 1
)

echo Shortcut created: "%SHORTCUT_PATH%"