@echo off
REM Flash the web UI (SPIFFS "www" image) to a BG02 over the network. Windows.
REM Usage: flash-ui.bat <miner-ip> [path-to-www.bin]
setlocal
set IP=%~1
set FILE=%~2
if "%FILE%"=="" set FILE=www-neon.bin
set T=10000000000
set H=a35c10236a94a11a5f161f8081e5bf92

if "%IP%"=="" (
  echo Usage: flash-ui.bat ^<miner-ip^> [path-to-www.bin]
  exit /b 1
)
if not exist "%FILE%" (
  echo File not found: %FILE%
  exit /b 1
)

echo ==^> Unlocking OTA on %IP%
curl -s -m 15 "http://%IP%/api/system/up?t=%T%&h=%H%" >nul

echo ==^> Uploading web UI: %FILE%
curl -s -m 120 -X POST -H "Content-Type: application/octet-stream" --data-binary "@%FILE%" "http://%IP%/api/system/OTAWWW"

echo.
echo ==^> Done. Wait ~15s and reload  http://%IP%
pause
