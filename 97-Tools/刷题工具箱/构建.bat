@echo off
title Quiz Builder
cd /d "%~dp0"

REM Drag a .csv / .xlsx onto this file to convert it first,
REM or just double-click to rebuild from the existing 题库.json

if "%~1"=="" goto build
echo [1/2] Converting "%~nx1" ...
python csv2bank.py "%~1"
if errorlevel 1 goto err
echo.

:build
echo [2/2] Building single-file quiz page ...
python build_web.py --open
if errorlevel 1 goto err
echo.
echo Done. Closing in 3s...
timeout /t 3 >nul
exit /b 0

:err
echo.
echo FAILED - read the message above.
echo (If it says 'python' is not recognized, install Python 3 and tick "Add to PATH".)
pause
