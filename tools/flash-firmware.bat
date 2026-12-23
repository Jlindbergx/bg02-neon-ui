@echo off
REM Flash APP firmware (the mining application) to a BG02 over the network. Windows.
REM Usage: flash-firmware.bat <miner-ip> <path-to-app.bin>
REM
REM WARNING: this replaces the running firmware and reboots the miner.
REM A wrong/corrupt image may require recovery via the firmware's /recovery page.
setlocal
set IP=%~1
set FILE=%~2
set T=10000000000
set H=a35c10236a94a11a5f161f8081e5bf92

if "%IP%"=="" goto :usage
if "%FILE%"=="" goto :usage
if not exist "%FILE%" (
  echo File not found: %FILE%
  exit /b 1
)

echo This will replace the firmware on %IP% and reboot it.
set /p OK=Type YES to continue:
if /I not "%OK%"=="YES" (echo Aborted.& exit /b 1)

echo ==^> Unlocking OTA on %IP%
curl -s -m 15 "http://%IP%/api/system/up?t=%T%&h=%H%" >nul

echo ==^> Uploading firmware: %FILE%
curl -s -m 180 -X POST -H "Content-Type: application/octet-stream" --data-binary "@%FILE%" "http://%IP%/api/system/OTA"

echo ==^> Rebooting
curl -s -m 15 -X POST "http://%IP%/api/system/restart" >nul
echo ==^> Done. The miner is restarting. If it does not come back, use /recovery.
pause
exit /b 0

:usage
echo Usage: flash-firmware.bat ^<miner-ip^> ^<path-to-app.bin^>
exit /b 1
