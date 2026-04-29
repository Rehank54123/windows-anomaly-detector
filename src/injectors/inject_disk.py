import argparse
import os
import shutil
import tempfile
import time
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Disk I/O anomaly injector for controlled dataset generation.")
    parser.add_argument("--duration", type=int, default=300)
    parser.add_argument("--file-size-mb", type=int, default=256)
    parser.add_argument("--chunk-mb", type=int, default=4)
    return parser.parse_args()


def write_temp_file(path: Path, file_size_mb: int, chunk_mb: int) -> None:
    chunk = b"0" * (chunk_mb * 1024 * 1024)
    chunks_to_write = max(1, file_size_mb // chunk_mb)

    with path.open("wb") as f:
        for _ in range(chunks_to_write):
            f.write(chunk)
        f.flush()
        os.fsync(f.fileno())


def main() -> None:
    args = parse_args()
    base_dir = Path(tempfile.gettempdir()) / "dcml_disk_anomaly"
    base_dir.mkdir(parents=True, exist_ok=True)

    start = time.time()
    counter = 0

    print(f"Starting disk anomaly injector in {base_dir}")
    print(f"duration={args.duration}s, file_size={args.file_size_mb}MB")
    print("Press Ctrl+C to stop early.")

    try:
        while time.time() - start < args.duration:
            file_path = base_dir / f"disk_anomaly_{counter}.bin"
            write_temp_file(file_path, args.file_size_mb, args.chunk_mb)
            file_path.unlink(missing_ok=True)
            counter += 1
            print(f"Completed disk write/delete cycle {counter}")

    except KeyboardInterrupt:
        print("\nStopping disk injector...")
    finally:
        shutil.rmtree(base_dir, ignore_errors=True)

    print("Disk anomaly injector finished.")


if __name__ == "__main__":
    main()
