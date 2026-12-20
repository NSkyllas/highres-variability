"""Cooperate with other workloads on memory-constrained Linux machines."""

from pathlib import Path
import time


def wait_for_ram(minimum_mib, path=Path("/proc/meminfo")):
    if not path.exists():
        return
    paused = False
    while True:
        line = next(s for s in path.read_text().splitlines() if s.startswith("MemAvailable:"))
        available = int(line.split()[1]) // 1024
        if available >= minimum_mib:
            if paused:
                print("Memory available again, continuing", flush=True)
            return
        if not paused:
            print(
                f"Waiting for {minimum_mib} MiB available RAM, currently {available} MiB",
                flush=True,
            )
        paused = True
        time.sleep(30)
