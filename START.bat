@echo off
setlocal
cd /d "%~dp0"
title Traceframe v2 - Multimedia Content Authentication Using Machine Learning
set "PYTHONUTF8=1"
set "PYTHONNOUSERSITE=1"
set "PIP_DISABLE_PIP_VERSION_CHECK=1"
set "P=.venv\Scripts\python.exe"
if exist "%P%" (
  "%P%" -c "import sys; assert sys.version_info[:2]==(3,12) and sys.maxsize>2**32" >nul 2>&1
  if not errorlevel 1 goto packages
)
echo Preparing the local environment for Python 3.12 x64...
py -3.12 -c "import sys; assert sys.maxsize>2**32" >nul 2>&1
if errorlevel 1 goto fallback
py -3.12 -m venv .venv
if errorlevel 1 goto error
goto packages
:fallback
python -c "import sys; assert sys.version_info[:2]==(3,12) and sys.maxsize>2**32" >nul 2>&1
if errorlevel 1 goto needpython
python -m venv .venv
if errorlevel 1 goto error
:packages
"%P%" -c "import flask,cv2,numpy,PIL" >nul 2>&1
if not errorlevel 1 goto ready
if exist "wheels\*.whl" (
 echo Installing local packages from the client kit. Please wait...
 "%P%" -m pip install --no-index --find-links wheels -r requirements.txt
) else (
 echo Installing packages. Internet is needed for this first setup.
 "%P%" -m pip install -r requirements.txt
)
if errorlevel 1 goto error
:ready
if not exist "model\classifier.json" (
  "%P%" train.py
  if errorlevel 1 goto error
)
if /i "%~1"=="test" (
  "%P%" -m unittest discover -s tests -v
  if errorlevel 1 goto error
  exit /b 0
)
"%P%" app.py --open
if errorlevel 1 goto error
exit /b 0
:needpython
echo Install Python 3.12 x64 with pip from python.org and enable Add Python to PATH.
:error
echo See the setup guide in START_HERE.html. Keep the whole extracted folder together.
if /i not "%~1"=="test" pause
exit /b 1
