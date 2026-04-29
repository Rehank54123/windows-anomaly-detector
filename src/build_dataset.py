import argparse
from pathlib import Path

import pandas as pd

from src.config import FEATURE_COLUMNS, LABEL_COLUMN


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Combine raw labelled CSV files into one training dataset.")
    parser.add_argument("--input-dir", type=str, default="data/raw", help="Folder containing raw CSV files")
    parser.add_argument("--output", type=str, default="data/processed/training_dataset.csv", help="Output dataset path")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_dir = Path(args.input_dir)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    csv_files = sorted(input_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {input_dir}")

    frames = []
    for csv_file in csv_files:
        df = pd.read_csv(csv_file)
        df["source_file"] = csv_file.name
        frames.append(df)
        print(f"Loaded {csv_file}: {len(df)} rows")

    dataset = pd.concat(frames, ignore_index=True)

    required = ["timestamp", "scenario", *FEATURE_COLUMNS, LABEL_COLUMN]
    missing = [col for col in required if col not in dataset.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    dataset = dataset[required + ["source_file"]].copy()
    dataset[FEATURE_COLUMNS] = dataset[FEATURE_COLUMNS].apply(pd.to_numeric, errors="coerce")
    dataset[LABEL_COLUMN] = pd.to_numeric(dataset[LABEL_COLUMN], errors="coerce")

    before = len(dataset)
    dataset = dataset.dropna(subset=FEATURE_COLUMNS + [LABEL_COLUMN])
    dataset[LABEL_COLUMN] = dataset[LABEL_COLUMN].astype(int)
    after = len(dataset)

    dataset.to_csv(output_path, index=False)

    print("\nFinal dataset created.")
    print(f"Rows before cleaning: {before}")
    print(f"Rows after cleaning:  {after}")
    print(f"Output: {output_path}")
    print("\nClass distribution:")
    print(dataset[LABEL_COLUMN].value_counts().sort_index().rename(index={0: "normal", 1: "anomaly"}))

    # Generate Dataset Summary Report
    report_path = Path("reports/dataset_summary.txt")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w") as f:
        f.write("Dataset Summary Report\n")
        f.write("========================\n\n")
        f.write(f"Total Rows: {after}\n")
        f.write(f"Normal Rows: {len(dataset[dataset[LABEL_COLUMN] == 0])}\n")
        f.write(f"Anomaly Rows: {len(dataset[dataset[LABEL_COLUMN] == 1])}\n\n")
        
        f.write("Breakdown by Scenario:\n")
        for scenario, count in dataset["scenario"].value_counts().items():
            f.write(f"- {scenario}: {count}\n")
            
        f.write("\nFeature List:\n")
        for feat in FEATURE_COLUMNS:
            f.write(f"- {feat}\n")
            
        f.write("\nSampling Interval: 1 row per second\n")
        
    print(f"\nDataset summary saved to {report_path}")

if __name__ == "__main__":
    main()
