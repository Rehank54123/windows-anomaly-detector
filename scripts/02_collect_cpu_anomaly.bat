@echo off
cd /d %~dp0\..
echo Starting CPU injector in a new terminal...
start "CPU Anomaly Injector" cmd /k "python -m src.injectors.inject_cpu --duration 300"
echo Starting data collector...
python -m src.collect_data --label 1 --scenario cpu_anomaly --duration 300 --output data/raw/cpu_anomaly.csv
pause
