import time
from datetime import datetime, timezone
from typing import Dict

import psutil


class SystemMonitor:
    """Collects Windows OS performance indicators.

    The monitor is intentionally lightweight and samples indicators that are
    meaningful for anomaly detection: CPU, memory, disk I/O, network I/O,
    processes, threads, and open network connections.
    """

    def __init__(self) -> None:
        psutil.cpu_percent(interval=None)
        self._last_time = time.time()
        self._last_disk = psutil.disk_io_counters()
        self._last_net = psutil.net_io_counters()

    def sample(self) -> Dict[str, float]:
        now = time.time()
        elapsed = max(now - self._last_time, 1e-6)

        disk = psutil.disk_io_counters()
        net = psutil.net_io_counters()
        memory = psutil.virtual_memory()

        disk_read_mb_sec = ((disk.read_bytes - self._last_disk.read_bytes) / elapsed) / (1024 * 1024)
        disk_write_mb_sec = ((disk.write_bytes - self._last_disk.write_bytes) / elapsed) / (1024 * 1024)
        net_sent_kb_sec = ((net.bytes_sent - self._last_net.bytes_sent) / elapsed) / 1024
        net_recv_kb_sec = ((net.bytes_recv - self._last_net.bytes_recv) / elapsed) / 1024

        process_count = 0
        thread_count = 0
        for proc in psutil.process_iter(attrs=["num_threads"]):
            process_count += 1
            try:
                thread_count += int(proc.info.get("num_threads") or 0)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        open_connections = self._safe_open_connection_count()

        self._last_time = now
        self._last_disk = disk
        self._last_net = net

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "cpu_percent": round(float(psutil.cpu_percent(interval=None)), 3),
            "memory_percent": round(float(memory.percent), 3),
            "available_memory_mb": round(float(memory.available / (1024 * 1024)), 3),
            "disk_read_mb_sec": round(float(disk_read_mb_sec), 6),
            "disk_write_mb_sec": round(float(disk_write_mb_sec), 6),
            "net_sent_kb_sec": round(float(net_sent_kb_sec), 6),
            "net_recv_kb_sec": round(float(net_recv_kb_sec), 6),
            "process_count": int(process_count),
            "thread_count": int(thread_count),
            "open_connections": int(open_connections),
        }

    @staticmethod
    def _safe_open_connection_count() -> int:
        try:
            return len(psutil.net_connections(kind="inet"))
        except (psutil.AccessDenied, PermissionError):
            # On Windows this may require an Administrator terminal.
            # Returning 0 keeps the monitor stable and the limitation can be
            # mentioned in the report.
            return 0
