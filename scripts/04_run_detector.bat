@echo off
cd /d %~dp0\..
python -m src.runtime_detector --interval 1
pause
