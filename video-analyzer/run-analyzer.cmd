@echo off
setlocal
set "VENV=D:\VideoStudio\video-analyzer-venv"
set "PATH=%VENV%\Scripts;%PATH%"
set "TEMP=D:\VideoStudio\temp"
set "TMP=D:\VideoStudio\temp"
set "PYTHONUTF8=1"
if not exist "%TEMP%" mkdir "%TEMP%"
"%VENV%\Scripts\python.exe" -m video_analyzer_mcp.analyze_video %*
exit /b %ERRORLEVEL%
