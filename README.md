# DCML-CPS Windows Runtime Anomaly Detector

This project implements an end-to-end anomaly detector for a standalone Windows laptop/workstation.

It performs three main tasks:

1. Monitor Windows OS performance indicators.
2. Build a labelled training dataset with normal and injected anomalous behaviour.
3. Train binary machine learning classifiers and run the best model at runtime.

## 1. Open in VS Code / Antigravity IDE

This project is IDE-independent. VS Code or Antigravity IDE is fine as long as the terminal uses the same Python environment.

Open the root folder:

```text
dcml-windows-anomaly-detector/
```

## 2. Create and activate a virtual environment

In the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Collect normal data

Run this while using the laptop normally:

```powershell
python -m src.collect_data --label 0 --scenario normal --duration 1200 --output data/raw/normal.csv
```

This collects 20 minutes of normal data at 1 row per second.

## 4. Collect anomaly data

Open two terminals.

Terminal A: start the labelled collector.

```powershell
python -m src.collect_data --label 1 --scenario cpu_anomaly --duration 300 --output data/raw/cpu_anomaly.csv
```

Terminal B: start the matching injector.

```powershell
python -m src.injectors.inject_cpu --duration 300
```

Repeat for memory, disk, and network anomalies:

```powershell
python -m src.collect_data --label 1 --scenario memory_anomaly --duration 300 --output data/raw/memory_anomaly.csv
python -m src.injectors.inject_memory --duration 300 --max-mb 512
```

```powershell
python -m src.collect_data --label 1 --scenario disk_anomaly --duration 300 --output data/raw/disk_anomaly.csv
python -m src.injectors.inject_disk --duration 300 --file-size-mb 256
```

```powershell
python -m src.collect_data --label 1 --scenario network_anomaly --duration 300 --output data/raw/network_anomaly.csv
python -m src.injectors.inject_network --duration 300
```

## 5. Build one training dataset

```powershell
python -m src.build_dataset --input-dir data/raw --output data/processed/training_dataset.csv
```

## 6. Train and compare ML algorithms

```powershell
python -m src.train_models --dataset data/processed/training_dataset.csv
```

This saves:

```text
models/best_model.joblib
models/model_metadata.json
reports/model_comparison.csv
reports/training_report.txt
reports/confusion_matrix.png
```

## 7. Run the runtime anomaly detector

```powershell
python -m src.runtime_detector --interval 1
```

To test it, run an injector in another terminal:

```powershell
python -m src.injectors.inject_cpu --duration 60
```

The runtime detector will log predictions to:

```text
logs/runtime_predictions.csv
```

## Important methodology note

This project is not rule-based. It does not classify an anomaly using a fixed condition such as:

```python
if cpu_percent > 80:
    anomaly
```

Instead, monitored indicators are used as features for machine learning models. The trained model learns the relationship between system behaviour and the normal/anomaly label from collected data.

## Suggested report title

Runtime Anomaly Detection for a Windows Laptop Using OS Performance Indicators and Supervised Machine Learning
