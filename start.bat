@echo off
REM Run beat-detect, e.g.: start.bat "D:\music\track.mp3" --out result.json
uv run --project "%~dp0." beat-detect %*
exit /b %ERRORLEVEL%
