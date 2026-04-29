import argparse
import multiprocessing as mp
import time


def burn_cpu(stop_time: float) -> None:
    x = 0.0001
    while time.time() < stop_time:
        x = (x * 1.000001 + 3.14159) % 1000003


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="CPU anomaly injector for controlled dataset generation.")
    parser.add_argument("--duration", type=int, default=300)
    parser.add_argument("--workers", type=int, default=max(1, (mp.cpu_count() or 2) - 1))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    stop_time = time.time() + args.duration

    print(f"Starting CPU anomaly injector: duration={args.duration}s, workers={args.workers}")
    print("Press Ctrl+C to stop early.")

    processes = [mp.Process(target=burn_cpu, args=(stop_time,)) for _ in range(args.workers)]

    try:
        for p in processes:
            p.start()
        for p in processes:
            p.join()
    except KeyboardInterrupt:
        print("\nStopping CPU injector...")
        for p in processes:
            if p.is_alive():
                p.terminate()
    finally:
        for p in processes:
            p.join(timeout=1)

    print("CPU anomaly injector finished.")


if __name__ == "__main__":
    main()
