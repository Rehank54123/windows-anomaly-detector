import argparse
import time


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Memory anomaly injector for controlled dataset generation.")
    parser.add_argument("--duration", type=int, default=300)
    parser.add_argument("--max-mb", type=int, default=512, help="Maximum memory to allocate")
    parser.add_argument("--chunk-mb", type=int, default=32, help="Allocation chunk size")
    parser.add_argument("--delay", type=float, default=0.5)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    chunks = []
    allocated = 0
    start = time.time()

    print(f"Starting memory anomaly injector: duration={args.duration}s, max={args.max_mb}MB")
    print("Press Ctrl+C to stop early.")

    try:
        while time.time() - start < args.duration:
            if allocated < args.max_mb:
                chunks.append(bytearray(args.chunk_mb * 1024 * 1024))
                allocated += args.chunk_mb
                print(f"Allocated approximately {allocated} MB")
            time.sleep(args.delay)

    except MemoryError:
        print("MemoryError reached. Holding allocated memory until duration ends.")
        while time.time() - start < args.duration:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping memory injector...")

    chunks.clear()
    print("Memory anomaly injector finished and memory released.")


if __name__ == "__main__":
    main()
