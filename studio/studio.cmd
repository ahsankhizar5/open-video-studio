@echo off
setlocal
set "ROOT=%~dp0.."
set "VENV=D:\VideoStudio\video-analyzer-venv"
set "PATH=%VENV%\Scripts;%PATH%"
set "TEMP=D:\VideoStudio\temp"
set "TMP=D:\VideoStudio\temp"
set "PYTHONUTF8=1"
if not exist "%TEMP%" mkdir "%TEMP%"
"%VENV%\Scripts\python.exe" "%ROOT%\studio\cli.py" %*
exit /b %ERRORLEVEL%
