import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src.config import FEATURE_COLUMNS, LABEL_COLUMN, MODELS_DIR, RANDOM_STATE, REPORTS_DIR


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train and compare anomaly detection ML models.")
    parser.add_argument("--dataset", type=str, default="data/processed/training_dataset.csv")
    parser.add_argument("--test-size", type=float, default=0.30)
    return parser.parse_args()


def build_model_grids():
    return {
        "Logistic Regression": {
            "pipeline": Pipeline(
                [
                    ("scaler", StandardScaler()),
                    ("model", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=RANDOM_STATE)),
                ]
            ),
            "params": {"model__C": [0.1, 1.0, 10.0]},
        },
        "k-Nearest Neighbors": {
            "pipeline": Pipeline(
                [
                    ("scaler", StandardScaler()),
                    ("model", KNeighborsClassifier()),
                ]
            ),
            "params": {"model__n_neighbors": [3, 5, 7, 9], "model__weights": ["uniform", "distance"]},
        },
        "Decision Tree": {
            "pipeline": Pipeline(
                [
                    ("model", DecisionTreeClassifier(class_weight="balanced", random_state=RANDOM_STATE)),
                ]
            ),
            "params": {
                "model__max_depth": [3, 5, 8, None],
                "model__min_samples_leaf": [1, 3, 5],
                "model__criterion": ["gini", "entropy"],
            },
        },
        "Random Forest": {
            "pipeline": Pipeline(
                [
                    (
                        "model",
                        RandomForestClassifier(
                            n_estimators=250,
                            class_weight="balanced",
                            random_state=RANDOM_STATE,
                            n_jobs=-1,
                        ),
                    ),
                ]
            ),
            "params": {
                "model__max_depth": [5, 10, None],
                "model__min_samples_leaf": [1, 3, 5],
            },
        },
    }


def evaluate_model(name, model, X_test, y_test):
    y_pred = model.predict(X_test)
    tn, fp, fn, tp = confusion_matrix(y_test, y_pred, labels=[0, 1]).ravel()

    return {
        "model": name,
        "accuracy": accuracy_score(y_test, y_pred),
        "precision_anomaly": precision_score(y_test, y_pred, pos_label=1, zero_division=0),
        "recall_anomaly": recall_score(y_test, y_pred, pos_label=1, zero_division=0),
        "f1_anomaly": f1_score(y_test, y_pred, pos_label=1, zero_division=0),
        "mcc": matthews_corrcoef(y_test, y_pred),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }


def save_confusion_matrix_plot(best_name, best_model, X_test, y_test):
    y_pred = best_model.predict(X_test)
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])

    fig, ax = plt.subplots(figsize=(5, 4))
    im = ax.imshow(cm)
    ax.set_title(f"Confusion Matrix - {best_name}")
    ax.set_xlabel("Predicted label")
    ax.set_ylabel("True label")
    ax.set_xticks([0, 1], labels=["Normal", "Anomaly"])
    ax.set_yticks([0, 1], labels=["Normal", "Anomaly"])

    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center")

    fig.colorbar(im, ax=ax)
    fig.tight_layout()
    output = REPORTS_DIR / "confusion_matrix.png"
    fig.savefig(output, dpi=180)
    plt.close(fig)
    return output


def main() -> None:
    args = parse_args()
    dataset_path = Path(args.dataset)

    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    df = pd.read_csv(dataset_path)
    missing = [col for col in FEATURE_COLUMNS + [LABEL_COLUMN] if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in dataset: {missing}")

    X = df[FEATURE_COLUMNS].copy()
    y = df[LABEL_COLUMN].astype(int).copy()

    if y.nunique() < 2:
        raise ValueError("Dataset must contain both classes: 0=normal and 1=anomaly")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=args.test_size,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    print("Training samples:", len(X_train))
    print("Testing samples: ", len(X_test))
    print("Class distribution:")
    print(y.value_counts().sort_index().rename(index={0: "normal", 1: "anomaly"}))

    results = []
    best_model = None
    best_name = None
    best_score_tuple = None

    for name, spec in build_model_grids().items():
        print(f"\nTraining {name}...")

        grid = GridSearchCV(
            estimator=spec["pipeline"],
            param_grid=spec["params"],
            scoring="recall",
            cv=5,
            n_jobs=-1,
        )
        grid.fit(X_train, y_train)

        metrics = evaluate_model(name, grid.best_estimator_, X_test, y_test)
        metrics["best_params"] = json.dumps(grid.best_params_)
        results.append(metrics)

        # Main selection criterion: anomaly recall.
        # Tie-breakers: fewer false positives, then higher MCC.
        score_tuple = (metrics["recall_anomaly"], -metrics["fp"], metrics["mcc"])
        if best_score_tuple is None or score_tuple > best_score_tuple:
            best_score_tuple = score_tuple
            best_model = grid.best_estimator_
            best_name = name

        print(
            f"{name}: recall={metrics['recall_anomaly']:.4f}, "
            f"precision={metrics['precision_anomaly']:.4f}, "
            f"f1={metrics['f1_anomaly']:.4f}, mcc={metrics['mcc']:.4f}, "
            f"FP={metrics['fp']}, FN={metrics['fn']}"
        )

    results_df = pd.DataFrame(results).sort_values(
        by=["recall_anomaly", "fp", "mcc"],
        ascending=[False, True, False],
    )

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    model_path = MODELS_DIR / "best_model.joblib"
    metadata_path = MODELS_DIR / "model_metadata.json"
    comparison_path = REPORTS_DIR / "model_comparison.csv"
    report_path = REPORTS_DIR / "training_report.txt"

    joblib.dump(best_model, model_path)
    results_df.to_csv(comparison_path, index=False)

    cm_path = save_confusion_matrix_plot(best_name, best_model, X_test, y_test)

    metadata = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": str(dataset_path),
        "feature_columns": FEATURE_COLUMNS,
        "label_column": LABEL_COLUMN,
        "best_model": best_name,
        "selection_policy": "Maximize anomaly recall; break ties by fewer false positives and higher MCC.",
        "model_file": str(model_path),
        "comparison_file": str(comparison_path),
        "confusion_matrix_file": str(cm_path),
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    with report_path.open("w", encoding="utf-8") as f:
        f.write("DCML-CPS Windows Runtime Anomaly Detector - Training Report\n")
        f.write("=" * 70 + "\n\n")
        f.write(f"Dataset: {dataset_path}\n")
        f.write(f"Rows: {len(df)}\n")
        f.write(f"Features: {', '.join(FEATURE_COLUMNS)}\n")
        f.write(f"Best model: {best_name}\n")
        f.write("Selection criterion: anomaly recall first, then fewer false positives, then MCC.\n\n")
        f.write(results_df.to_string(index=False))
        f.write("\n\nViva note: Recall is prioritized because false negatives mean real anomalies were missed.\n")

    print("\nBest model:", best_name)
    print("Saved model:      ", model_path)
    print("Saved metadata:   ", metadata_path)
    print("Saved comparison: ", comparison_path)
    print("Saved report:     ", report_path)
    print("Saved CM plot:    ", cm_path)


if __name__ == "__main__":
    main()
