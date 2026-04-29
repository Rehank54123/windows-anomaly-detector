@echo off
cd /d %~dp0\..
python -m src.build_dataset --input-dir data/raw --output data/processed/training_dataset.csv
python -m src.train_models --dataset data/processed/training_dataset.csv
pause
