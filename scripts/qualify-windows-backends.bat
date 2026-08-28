@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
set "WORKSPACE=%SCRIPT_DIR%..\.."
set "RAZ_COMPILER=%WORKSPACE%\raz\target\bootstrap\release\bin\raz.exe"
set "RAZ_RUNTIME=%WORKSPACE%\raz\build\release\src\runtime\raz_runtime.lib"

if not exist "%RAZ_COMPILER%" (
  echo ERROR: production compiler not found: %RAZ_COMPILER%
  echo Run raz\bootstrap.bat first.
  exit /b 1
)
if not exist "%RAZ_RUNTIME%" (
  echo ERROR: Raz runtime not found: %RAZ_RUNTIME%
  echo Run raz\bootstrap.bat first.
  exit /b 1
)

where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  python "%SCRIPT_DIR%qualify-windows-backends.py" --raz "%RAZ_COMPILER%" --runtime "%RAZ_RUNTIME%" %*
  exit /b %ERRORLEVEL%
)
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  py -3 "%SCRIPT_DIR%qualify-windows-backends.py" --raz "%RAZ_COMPILER%" --runtime "%RAZ_RUNTIME%" %*
  exit /b %ERRORLEVEL%
)

echo ERROR: Python 3 was not found on PATH.
exit /b 1
