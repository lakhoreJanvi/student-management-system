from __future__ import annotations
import argparse
import asyncio
import json
import logging
from pathlib import Path
from typing import Dict, Any, List
import pandas as pd
import websockets

LOGGER_FORMAT = "%(asctime)s | %(levelname)s | server | %(message)s"
logging.basicConfig(level=logging.INFO, format=LOGGER_FORMAT)
logger = logging.getLogger("server")

OUTPUT_PATH = Path("data/output.csv")

def save_csv(rows: List[Dict[str, Any]], path: Path) -> None:
    df = pd.DataFrame(rows)
    # Ensure column order if present
    cols = [c for c in ["id", "name", "age", "grade"] if c in df.columns]
    if cols:
        df = df[cols]
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)

async def handler(websocket):
    import time
    metrics: Dict[str, Any] = {}

    start_recv = time.perf_counter()
    msg = await websocket.recv()
    end_recv = time.perf_counter()

    metrics["time_receive_sec"] = round(end_recv - start_recv, 6)

    start_parse = time.perf_counter()
    payload = json.loads(msg)
    records = payload.get("data", [])
    end_parse = time.perf_counter()

    metrics["record_count"] = len(records)
    metrics["time_parse_sec"] = round(end_parse - start_parse, 6)

    start_save = time.perf_counter()
    save_csv(records, OUTPUT_PATH)
    end_save = time.perf_counter()

    metrics["time_save_csv_sec"] = round(end_save - start_save, 6)

    logger.info("Server handled %d records. Metrics=%s", len(records), metrics)

    ack = {"status": "ok", "saved": len(records), "output": str(OUTPUT_PATH)}
    await websocket.send(json.dumps(ack))

async def main() -> None:
    parser = argparse.ArgumentParser(description="Student Server: receive over WebSocket and save to CSV")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    async with websockets.serve(handler, args.host, args.port, max_size=16_000_000):
        logger.info("WebSocket server listening on ws://%s:%d", args.host, args.port)
        await asyncio.Future()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
