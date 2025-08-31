from __future__ import annotations
import contextlib
import time
import logging
from typing import Dict, Any

try:
    import psutil
except Exception:
    psutil = None

# -------- Logging setup --------
LOGGER_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
logging.basicConfig(level=logging.INFO, format=LOGGER_FORMAT)
logger = logging.getLogger("client")

# -------- Timing helpers --------
@contextlib.contextmanager
def timer(section: str, metrics: Dict[str, Any]):
    start = time.perf_counter()
    try:
        yield
    finally:
        duration = time.perf_counter() - start
        key = f"time_{section}_sec"
        metrics[key] = round(duration, 6)

def memory_usage_mb() -> float | None:
    if psutil is None:
        return None
    process = psutil.Process()
    return round(process.memory_info().rss / (1024 * 1024), 2)