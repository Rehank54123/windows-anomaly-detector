# Final Report Structure (Max 5 Pages)

## Page 1: Problem Statement, Target System, Project Objective
*   **Problem Statement:** The objective of this project is to develop an end-to-end anomaly detector for a standalone laptop/workstation. 
*   **Target System:** Standalone laptop/workstation with full access to OS-level performance indicators.
*   **Supervised ML Justification:** This project uses supervised binary classification because the dataset is explicitly labelled during collection. Normal samples are labelled as `0` and injected anomaly samples are labelled as `1`. This allows for reliable evaluation using standard metrics.

## Page 2: Monitor Design, Features, Feature Justification
*   **Monitor Implementation:** A Python script using `psutil` samples system indicators every second.
*   **Features:** CPU (`cpu_percent`), Memory (`memory_percent`, `available_memory_mb`), Disk (`disk_read_mb_sec`, `disk_write_mb_sec`), Network (`net_sent_kb_sec`, `net_recv_kb_sec` - *Optional/Secondary*), and Processes/Threads (`process_count`, `thread_count`, `open_connections`).
*   **ML vs Rule-Based Detector:** The detector is not rule-based because it does not use fixed thresholds such as "CPU > 80%". Instead, CPU, memory, disk, network, process, and thread indicators are used as input features, and the model learns the relationship between these features and the normal/anomaly label from training data.

## Page 3: Dataset Generation
*   **Collection:** Normal behavior collected over an extended period.
*   **Injection:** Anomalies injected using controlled Python scripts (CPU spikes, memory allocation, disk I/O loops).
*   **Dataset Summary:** *Insert numbers generated from `reports/dataset_summary.txt` here.*
    *   Total rows, normal rows, anomaly rows breakdown (CPU, memory, disk).
    *   Feature list and 1-second sampling interval.

## Page 4: ML Training, Algorithms, Metrics, Results Comparison
*   **Algorithms:** Decision Tree, k-Nearest Neighbors (kNN), Random Forest, Logistic Regression.
*   **Evaluation Metrics:** Recall, Precision, F1-score, MCC, Confusion Matrix.
*   **Primary Metric (Recall):** Recall for the anomaly class is the primary metric because a false negative means the system failed to detect a real anomaly. Missing an actual anomaly is more dangerous than a false positive.

## Page 5: Runtime Integration, Final Model, Limitations, Conclusion
*   **Runtime Detector:** Loads the best saved model to classify live system data continuously.
*   **Alerting:** Raises alerts logging anomalous values in real-time.
*   **Limitations & Conclusion:** Discuss any edge cases or limitations (e.g., detecting stealthy anomalies). LLM Disclosure if applicable.
