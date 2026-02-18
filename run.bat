@echo off
setlocal

set "VENV_DIR=venv"
set "OUTDIR=out"

REM --- Require Python 3.11 via py launcher ---
py -3.11 --version >nul 2>&1
if errorlevel 1 goto NO_PY

REM --- Create venv if missing ---
if exist "%VENV_DIR%\Scripts\python.exe" goto VENV_OK
echo [*] Creating venv with Python 3.11...
py -3.11 -m venv "%VENV_DIR%"
if errorlevel 1 goto FAIL

:VENV_OK
call "%VENV_DIR%\Scripts\activate.bat"
if errorlevel 1 goto FAIL

echo [*] Upgrading build tools...
python -m pip install --upgrade pip setuptools wheel
if errorlevel 1 goto FAIL

echo [*] Installing requirements...
python -m pip install -r requirements.txt
if errorlevel 1 goto FAIL

REM --- If no args, show usage and run example if exists ---
if "%~1"=="" goto NO_ARGS

echo [*] Running on: %*
python main.py %*
goto END

:NO_ARGS
echo Usage:
echo   run.bat "path\to\file.wav"
if exist "example\example_polyphonic.wav" (
  echo [*] No input given. Running example...
  python main.py "example\example_polyphonic.wav" -o "%OUTDIR%"
  goto END
)
goto END

:NO_PY
echo [!] Python 3.11 not found (py -3.11 failed).
echo     Install Python 3.11 x64 and rerun.
goto END

:FAIL
echo [!] Failed.
exit /b 1

:END
endlocal
