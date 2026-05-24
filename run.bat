@echo off
setlocal

set "SCRIPT_DIR=%~dp0"
set "SCRIPT=%SCRIPT_DIR%compres_gui.py"
set "DEPS=PyQt6 PyQt6-Qt6 PyQt6-sip"

where py >nul 2>&1
if %errorlevel% == 0 (
    set "PY=py"
    goto :check_deps
)

where python >nul 2>&1
if %errorlevel% == 0 (
    set "PY=python"
    goto :check_deps
)

echo Python not found. Downloading installer...
set "INSTALLER=%TEMP%\python_installer.exe"
powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.4/python-3.12.4-amd64.exe' -OutFile '%INSTALLER%'"
if not exist "%INSTALLER%" (
    echo Failed to download Python installer.
    pause
    exit /b 1
)
"%INSTALLER%" /quiet InstallAllUsers=0 PrependPath=1 Include_launcher=1
del "%INSTALLER%"

where py >nul 2>&1
if %errorlevel% == 0 (
    set "PY=py"
) else (
    where python >nul 2>&1
    if %errorlevel% == 0 (
        set "PY=python"
    ) else (
        echo Python installation failed. Please install Python manually from https://python.org
        pause
        exit /b 1
    )
)

:check_deps
%PY% -c "import PyQt6" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing dependencies...
    %PY% -m pip install --quiet PyQt6
    if %errorlevel% neq 0 (
        echo Failed to install PyQt6. Check your internet connection.
        pause
        exit /b 1
    )
)

%PY% -c "from PyQt6.QtSvgWidgets import QSvgWidget" >nul 2>&1
if %errorlevel% neq 0 (
    %PY% -m pip install --quiet PyQt6-Qt6 PyQt6-sip
)

start "" /b %PY% "%SCRIPT%"
exit
