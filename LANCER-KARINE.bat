@echo off
title Karine
cd /d %~dp0
rem --- Moteur : le demarrer s'il ne repond pas deja (port 5001)
powershell -NoProfile -Command "try { Invoke-RestMethod -Uri 'http://localhost:5001/api/extra/version' -TimeoutSec 3 | Out-Null; exit 0 } catch { exit 1 }"
if errorlevel 1 (
  echo Le moteur demarre, ca prend environ une minute...
  start "Moteur Karine" /min moteur\koboldcpp.exe --model modeles\cognitivecomputations_Dolphin-Mistral-24B-Venice-Edition-IQ3_M.gguf --port 5001 --contextsize 8192 --gpulayers 999 --usecublas
  powershell -NoProfile -Command "for ($i=0; $i -lt 36; $i++) { try { Invoke-RestMethod -Uri 'http://localhost:5001/api/extra/version' -TimeoutSec 3 | Out-Null; exit 0 } catch { Start-Sleep -Seconds 5 } }; exit 1"
)
start "" http://localhost:5002
python karine.py --web
