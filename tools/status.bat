@echo off
REM Read a BG02's live status over the network. Windows.
REM Usage: status.bat <miner-ip>
setlocal
set IP=%~1
if "%IP%"=="" (echo Usage: status.bat ^<miner-ip^> & exit /b 1)

curl -s -m 10 "http://%IP%/api/system/info" > status-raw.json
powershell -NoProfile -Command "try { $t = Get-Content -Raw 'status-raw.json'; $t = $t -replace '\"fanSpeed\"\s*:\s*\d+\s*,',''; $j = $t ^| ConvertFrom-Json; Write-Host ('Frequency      : {0} MHz' -f $j.frequency); Write-Host ('Core voltage   : {0} mV (actual {1})' -f $j.coreVoltage,$j.coreVoltageActual); Write-Host ('Hashrate now   : {0} GH/s' -f [math]::Round([double]$j.hashRate)); Write-Host ('Hashrate avg   : {0} GH/s' -f [math]::Round([double]$j.avgHashRate)); Write-Host ('Chip temp      : {0} C' -f $j.chipTemp); Write-Host ('VR temp        : {0} C' -f $j.vrTemp); Write-Host ('Power          : {0} W' -f [math]::Round([double]$j.power)); Write-Host ('Fan            : {0}%% / {1} RPM' -f $j.fanspeed,$j.fanrpm); Write-Host ('Shares acc/rej : {0} / {1}' -f $j.sharesAccepted,$j.sharesRejected); Write-Host ('ASICs          : {0}/{1} x {2}' -f $j.asicDetected,$j.asicCount,$j.ASICModel); Write-Host ('Uptime         : {0} min' -f [math]::Round([double]$j.uptimeSeconds/60,1)) } catch { Write-Host ('Error: ' + $_.Exception.Message) }"
echo.
pause
