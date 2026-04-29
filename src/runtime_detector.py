import argparse
import csv
import json
import time
from pathlib import Path

import joblib
import pandas as pd

from src.config import FEATURE_COLUMNS, LOGS_DIR, MODELS_DIR
from src.monitor import SystemMonitor


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the trained anomaly detector at runtime.")
    parser.add_argument("--model", type=str, default=str(MODELS_DIR / "best_model.joblib"))
    parser.add_argument("--metadata", type=str, default=str(MODELS_DIR / "model_metadata.json"))
    parser.add_argument("--interval", type=float, default=1.0)
    parser.add_argument("--duration", type=int, default=0, help="0 means run forever")
    parser.add_argument("--log", type=str, default=str(LOGS_DIR / "runtime_predictions.csv"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    model_path = Path(args.model)
    metadata_path = Path(args.metadata)
    log_path = Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    if not model_path.exists():
        raise FileNotFoundError(f"Model not found: {model_path}. Run src.train_models first.")

    model = joblib.load(model_path)

    metadata = {}
    if metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    monitor = SystemMonitor()

    fieldnames = [
        "timestamp",
        *FEATURE_COLUMNS,
        "prediction",
        "prediction_text",
        "anomaly_probability",
    ]

    file_exists = log_path.exists()

    print("Runtime anomaly detector started.")
    print(f"Model: {model_path}")
    if metadata.get("best_model"):
        print(f"Best model name: {metadata['best_model']}")
    print(f"Log: {log_path}")
    print("Press Ctrl+C to stop.\n")

    start = time.time()
    rows = 0

    try:
        with log_path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()

            while args.duration <= 0 or time.time() - start < args.duration:
                time.sleep(args.interval)

                sample = monitor.sample()
                X = pd.DataFrame([{feature: sample[feature] for feature in FEATURE_COLUMNS}])

                prediction = int(model.predict(X)[0])
                prediction_text = "ANOMALY" if prediction == 1 else "NORMAL"

                anomaly_probability = ""
                if hasattr(model, "predict_proba"):
                    try:
                        anomaly_probability = round(float(model.predict_proba(X)[0][1]), 6)
                    except Exception:
                        anomaly_probability = ""

                row = {
                    **sample,
                    "prediction": prediction,
                    "prediction_text": prediction_text,
                    "anomaly_probability": anomaly_probability,
                }
                writer.writerow(row)
                f.flush()

                rows += 1
                marker = "!!!" if prediction == 1 else "   "
                print(
                    f"{marker} [{rows:04d}] {prediction_text:<7} | "
                    f"CPU={sample['cpu_percent']:>6}% | "
                    f"MEM={sample['memory_percent']:>6}% | "
                    f"DiskW={sample['disk_write_mb_sec']:>8} MB/s | "
                    f"NetSent={sample['net_sent_kb_sec']:>8} KB/s | "
                    f"P(anom)={anomaly_probability}"
                )

    except KeyboardInterrupt:
        print("\nRuntime detector stopped by user.")

    print(f"Rows logged: {rows}")


if __name__ == "__main__":
    main()
