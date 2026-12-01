@echo off
chcp 65001 >nul
title Cinar Zil ve Muzik Otomasyonu v1.3

set "SCRIPTDIR=%~dp0"
if "%SCRIPTDIR:~-1%"=="\" set "SCRIPTDIR=%SCRIPTDIR:~0,-1%"
cd /d "%SCRIPTDIR%"

set "PYTHONW_EXE="
set "PYTHON_EXE="

for %%P in (
  "%LocalAppData%\Programs\Python\Python312\pythonw.exe"
  "%LocalAppData%\Programs\Python\Python311\pythonw.exe"
  "%LocalAppData%\Programs\Python\Python313\pythonw.exe"
  "C:\Python312\pythonw.exe"
  "C:\Python311\pythonw.exe"
  "C:\Python313\pythonw.exe"
) do (
  if not defined PYTHONW_EXE if exist %%P set "PYTHONW_EXE=%%~P"
)

for %%P in (
  "%LocalAppData%\Programs\Python\Python312\python.exe"
  "%LocalAppData%\Programs\Python\Python311\python.exe"
  "%LocalAppData%\Programs\Python\Python313\python.exe"
  "C:\Python312\python.exe"
  "C:\Python311\python.exe"
  "C:\Python313\python.exe"
) do (
  if not defined PYTHON_EXE if exist %%P set "PYTHON_EXE=%%~P"
)

if defined PYTHONW_EXE (
    start "" "%PYTHONW_EXE%" "%SCRIPTDIR%\main.py"
    exit /b 0
)

if defined PYTHON_EXE (
    start "" "%PYTHON_EXE%" "%SCRIPTDIR%\main.py"
    exit /b 0
)

py "%SCRIPTDIR%\main.py"
