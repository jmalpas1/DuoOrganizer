@echo off
setlocal
cd /d "%~dp0"
set "ENGINE=%CD%\.venv\Scripts\iconshuffle.exe"
if not exist "%ENGINE%" goto fail
if "%~1"=="" (
 echo Drag the reviewed proposed.toml file from its runs folder onto Apply.cmd.
 pause
 exit /b 1
)
if not exist "%~1" goto fail
cd /d "%~dp1"
"%ENGINE%" check "%~1" || goto fail
echo Review all changes. Connect only the intended iPhone, unlock it, and keep it awake.
echo Hidden pages may become visible and exact widget placement is not guaranteed.
set /p "CONFIRM=Type APPLY to proceed to IconShuffle's own confirmation prompt: "
if /i not "%CONFIRM%"=="APPLY" exit /b 2
"%ENGINE%" push "%~1"
set "RC=%ERRORLEVEL%"
echo IconShuffle exit code: %RC%
echo 0=success, 3=rolled back, 4=rollback failed; inspect device and output if nonzero.
pause
exit /b %RC%
:fail
echo Validation failed or required files missing. Nothing was written by this script.
pause
exit /b 1
