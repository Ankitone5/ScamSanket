@echo off
title ScamSanket
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
py -3 -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 goto usepy
python -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 goto usepython
echo Python 3.10 or newer is required. Install Python from https://www.python.org/downloads/windows/
echo Then reopen this launcher.
goto done
:usepy
py -3 main.py
goto done
:usepython
python main.py
:done
pause
