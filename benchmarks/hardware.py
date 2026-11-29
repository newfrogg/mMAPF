"""Capture the machine at run time, so reports do not describe the analysis host."""
import os
import platform
import re
from datetime import datetime, timezone
from pathlib import Path


def capture_hardware():
    cpu = platform.processor() or "unknown"
    ram = None
    try:
        match = re.search(r"^model name\s*:\s*(.+)$", Path('/proc/cpuinfo').read_text(), re.M)
        if match:
            cpu = match.group(1)
        match = re.search(r"MemTotal:\s+(\d+) kB", Path('/proc/meminfo').read_text())
        if match:
            ram = int(match.group(1)) / 1024**2
    except OSError:
        pass
    return {"cpu": cpu, "ram_gb": ram, "os": platform.platform(),
            "logical_cpus": os.cpu_count(), "recorded_at": datetime.now(timezone.utc).isoformat()}
