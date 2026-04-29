@echo off
cd /d %~dp0\..
python -m src.collect_data --label 0 --scenario normal --duration 300 --output data/raw/normal.csv
pause
