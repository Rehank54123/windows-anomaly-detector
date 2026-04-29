import argparse
import socket
import threading
import time


HOST = "127.0.0.1"
PORT = 50007


def server(stop_event: threading.Event) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen()
        s.settimeout(1.0)

        while not stop_event.is_set():
            try:
                conn, _ = s.accept()
            except socket.timeout:
                continue

            threading.Thread(target=handle_client, args=(conn, stop_event), daemon=True).start()


def handle_client(conn: socket.socket, stop_event: threading.Event) -> None:
    with conn:
        while not stop_event.is_set():
            try:
                data = conn.recv(65536)
                if not data:
                    break
            except OSError:
                break


def client(stop_event: threading.Event, chunk_size: int) -> None:
    payload = b"x" * chunk_size

    while not stop_event.is_set():
        try:
            with socket.create_connection((HOST, PORT), timeout=2) as s:
                while not stop_event.is_set():
                    s.sendall(payload)
        except OSError:
            time.sleep(0.2)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Localhost network anomaly injector.")
    parser.add_argument("--duration", type=int, default=300)
    parser.add_argument("--clients", type=int, default=2)
    parser.add_argument("--chunk-kb", type=int, default=64)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    stop_event = threading.Event()

    print(f"Starting localhost network anomaly injector: duration={args.duration}s")
    print(f"Host={HOST}, port={PORT}, clients={args.clients}")
    print("This only creates local loopback traffic. Press Ctrl+C to stop early.")

    threads = [threading.Thread(target=server, args=(stop_event,), daemon=True)]
    threads[0].start()
    time.sleep(0.5)

    for _ in range(args.clients):
        t = threading.Thread(target=client, args=(stop_event, args.chunk_kb * 1024), daemon=True)
        t.start()
        threads.append(t)

    try:
        time.sleep(args.duration)
    except KeyboardInterrupt:
        print("\nStopping network injector...")
    finally:
        stop_event.set()

    print("Network anomaly injector finished.")


if __name__ == "__main__":
    main()
