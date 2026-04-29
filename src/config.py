from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = PROJECT_ROOT / "models"
LOGS_DIR = PROJECT_ROOT / "logs"
REPORTS_DIR = PROJECT_ROOT / "reports"

FEATURE_COLUMNS = [
    "cpu_percent",
    "memory_percent",
    "available_memory_mb",
    "disk_read_mb_sec",
    "disk_write_mb_sec",
    "net_sent_kb_sec",
    "net_recv_kb_sec",
    "process_count",
    "thread_count",
    "open_connections",
]

LABEL_COLUMN = "label"

RANDOM_STATE = 42

for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR, LOGS_DIR, REPORTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
