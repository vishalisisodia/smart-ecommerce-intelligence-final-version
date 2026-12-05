@echo off
setlocal
cd /d "%~dp0"
title Smart E-Commerce Intelligence - Launcher
echo ========================================================
echo Smart E-Commerce Intelligence - Automatic Setup and Run
echo ========================================================
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -c "import sys; assert (3,11) <= sys.version_info[:2] <= (3,13)" >nul 2>&1
    if not errorlevel 1 goto existing
)
py -3.11 -c "import sys" >nul 2>&1
if not errorlevel 1 goto py311
py -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 goto py312
py -3.13 -c "import sys" >nul 2>&1
if not errorlevel 1 goto py313
python -c "import sys; assert (3,11) <= sys.version_info[:2] <= (3,13)" >nul 2>&1
if not errorlevel 1 goto python
if exist "%LocalAppData%\Programs\Python\Python311\python.exe" goto installed
where winget >nul 2>&1
if errorlevel 1 goto missing
echo Python not found. Installing Python 3.11 using Windows Package Manager...
winget install --id Python.Python.3.11 --exact --source winget --scope user --accept-package-agreements --accept-source-agreements
if errorlevel 1 goto missing
if exist "%LocalAppData%\Programs\Python\Python311\python.exe" goto installed
py -3.11 -c "import sys" >nul 2>&1
if not errorlevel 1 goto py311
echo Python installation may require reopening this window.
goto missing
:existing
".venv\Scripts\python.exe" launch.py
goto finish
:py311
py -3.11 launch.py
goto finish
:py312
py -3.12 launch.py
goto finish
:py313
py -3.13 launch.py
goto finish
:python
python launch.py
goto finish
:installed
"%LocalAppData%\Programs\Python\Python311\python.exe" launch.py
goto finish
:missing
echo Install Python 3.11, 3.12 or 3.13 from https://www.python.org/downloads/
echo Then double-click run.bat again. Internet is needed for the first setup.
pause
exit /b 1
:finish
if errorlevel 1 (
    echo Launch failed. Review the error above.
    pause
    exit /b 1
)
exit /b 0
