@echo off
setlocal
cd /d "%~dp0"
py -3 -c "import sys; assert sys.version_info >= (3,11)" || goto fail
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv || goto fail
if not exist ".venv\Scripts\iconshuffle.exe" (
  echo Installing IconShuffle from its official GitHub repository...
  ".venv\Scripts\python.exe" -m pip install "https://github.com/YakupEmreYerli/IconShuffle/archive/refs/heads/main.zip" || goto fail
)
set "ENGINE=%CD%\.venv\Scripts\iconshuffle.exe"
if not exist runs mkdir runs
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss-fff"') do set "STAMP=%%i"
set "RUN=%CD%\runs\%STAMP%"
mkdir "%RUN%" || goto fail
cd /d "%RUN%"
echo Connect only the target iPhone, unlock it and tap Trust if asked.
pause
"%ENGINE%" pull original.toml || goto fail
"%ENGINE%" apps --json > inventory.json || goto fail
"%~dp0.venv\Scripts\python.exe" "%~dp0organize.py" original.toml inventory.json proposed.toml || goto fail
"%ENGINE%" check proposed.toml > validation.txt 2>&1
if errorlevel 1 (type validation.txt & goto fail)
type validation.txt
echo.
echo SUCCESS: preview generated. Nothing was written to your iPhone.
echo Results: %RUN%
notepad proposed.txt
explorer "%RUN%"
pause
exit /b 0
:fail
echo.
echo Stopped. No device write was attempted by Start.cmd.
echo Review the error above. If Python is missing, install Python 3.11 or newer.
pause
exit /b 1
