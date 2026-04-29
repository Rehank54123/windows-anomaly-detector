import argparse
import csv
import time
from pathlib import Path

from src.monitor import SystemMonitor


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Collect labelled Windows performance data.")
    parser.add_argument("--label", type=int, choices=[0, 1], required=True, help="0 = normal, 1 = anomaly")
    parser.add_argument("--scenario", type=str, required=True, help="Example: normal, cpu_anomaly, memory_anomaly")
    parser.add_argument("--duration", type=int, default=300, help="Collection duration in seconds")
    parser.add_argument("--interval", type=float, default=1.0, help="Sampling interval in seconds")
    parser.add_argument("--output", type=str, required=True, help="Output CSV file path")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    monitor = SystemMonitor()
    file_exists = output_path.exists()

    fieldnames = [
        "timestamp",
        "scenario",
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
        "label",
    ]

    print(f"Collecting scenario='{args.scenario}', label={args.label}, duration={args.duration}s")
    print(f"Output: {output_path}")
    print("Press Ctrl+C to stop early.")

    start = time.time()
    rows = 0

    try:
        with output_path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            if not file_exists:
                writer.writeheader()

            while time.time() - start < args.duration:
                time.sleep(args.interval)
                row = monitor.sample()
                row["scenario"] = args.scenario
                row["label"] = args.label

                writer.writerow(row)
                f.flush()

                rows += 1
                status = "ANOMALY" if args.label == 1 else "NORMAL"
                print(
                    f"[{rows:04d}] {status} | "
                    f"CPU={row['cpu_percent']}% | MEM={row['memory_percent']}% | "
                    f"DiskW={row['disk_write_mb_sec']} MB/s | "
                    f"NetSent={row['net_sent_kb_sec']} KB/s"
                )

    except KeyboardInterrupt:
        print("\nCollection stopped by user.")

    print(f"Finished. Rows collected: {rows}")


if __name__ == "__main__":
    main()
