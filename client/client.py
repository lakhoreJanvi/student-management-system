from __future__ import annotations
import argparse
import asyncio
import json
from typing import Dict, Any
import websockets
from student_manager import StudentManager
from utils import timer, memory_usage_mb, logger

def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Student Client: load, process, send over WebSocket")
    p.add_argument("--file", default="data/students.txt", help="Input CSV file")
    p.add_argument("--server", default="ws://localhost:8765", help="WebSocket server URI")
    p.add_argument("--sort", default="name", help="Column to sort by (id,name,age,grade)")
    p.add_argument("--search-id", type=int, default=None, help="Search by id (optional)")
    p.add_argument("--search-name", type=str, default=None, help="Search by name (optional)")
    return p

async def send_records(uri: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    async with websockets.connect(uri, max_size=16_000_000) as ws:
        await ws.send(json.dumps(payload))
        ack = await ws.recv()
        return json.loads(ack)

async def main() -> None:
    args = build_arg_parser().parse_args()
    metrics: Dict[str, Any] = {}
    mgr = StudentManager()

    # Load
    with timer("load_parse", metrics):
        count = mgr.load_from_file(args.file)
    metrics["records_loaded"] = count

    if args.search_id is not None:
        with timer("search_id", metrics):
            found = mgr.search_by_id(args.search_id)
        logger.info("Search by id=%s → %s", args.search_id, found)

    if args.search_name is not None:
        with timer("search_name", metrics):
            found_by_name = mgr.search_by_name(args.search_name)
        logger.info("Search by name=%s → %d matches", args.search_name, len(found_by_name))

    # Sort
    with timer("sort", metrics):
        mgr.sort_by(args.sort)
        records = mgr.to_records()

        # Transmit
        payload = {
            "meta": {
                "action": "upload_records",
                "record_count": len(records),
            },
            "data": records,
        }
        with timer("transmit", metrics):
            ack = await send_records(args.server, payload)

        metrics["server_ack"] = ack
        metrics["memory_mb"] = memory_usage_mb()

        # Report
        logger.info("Client metrics: %s", json.dumps(metrics, indent=2))

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass