"""
Real-time event streaming simulator.

Produces JSON-lines to stdout simulating live camera events.
Can be piped to:
  - A file for testing: python generate_stream.py > events.jsonl
  - Event Hub via Azure CLI or SDK
  - Fabric Eventstream Custom App endpoint

Usage:
  python generate_stream.py --events-per-second 10 --duration-seconds 60
  python generate_stream.py --events-per-second 50 --duration-seconds 0  # run forever
"""

import argparse
import json
import random
import sys
import time
import uuid
from datetime import datetime, timezone

# ---------------------------------------------------------------------------
# Configuration — keep aligned with generate_batch.py
# ---------------------------------------------------------------------------

CAMERA_IDS = [f"CAM-{i:05d}" for i in range(1, 81)]  # 80 cameras

SITE_MAP = {}
_site_counter = 1
for cust_idx in range(1, 6):
    for _ in range(random.randint(2, 4)):
        site_id = f"SITE-{_site_counter:04d}"
        # Assign ~5-8 cameras per site
        start = (_site_counter - 1) * 5
        end = min(start + random.randint(3, 8), len(CAMERA_IDS))
        for cam_id in CAMERA_IDS[start:end]:
            SITE_MAP[cam_id] = {
                "site_id": site_id,
                "customer_id": f"CUST-{cust_idx:03d}",
            }
        _site_counter += 1

EVENT_TYPES = [
    ("MotionDetected", "Low", 0.45),
    ("PersonDetected", "Medium", 0.25),
    ("TamperDetected", "Critical", 0.02),
    ("LowBattery", "High", 0.05),
    ("Offline", "High", 0.03),
    ("FirmwareUpdated", "Info", 0.20),
]


def generate_event() -> dict:
    """Generate a single random camera event."""
    camera_id = random.choice(CAMERA_IDS)
    mapping = SITE_MAP.get(camera_id, {"site_id": "SITE-0001", "customer_id": "CUST-001"})

    rand = random.random()
    cumulative = 0.0
    event_type, severity = "MotionDetected", "Low"
    for et, sev, prob in EVENT_TYPES:
        cumulative += prob
        if rand <= cumulative:
            event_type, severity = et, sev
            break

    confidence = None
    if event_type in ("MotionDetected", "PersonDetected"):
        confidence = round(random.uniform(0.5, 1.0), 4)

    metadata = None
    if event_type == "PersonDetected" and confidence:
        metadata = {
            "bounding_boxes": [{
                "x": random.randint(0, 300),
                "y": random.randint(0, 200),
                "w": random.randint(30, 80),
                "h": random.randint(80, 200),
            }]
        }
    elif event_type == "LowBattery":
        metadata = {"battery_pct": random.randint(1, 15)}
    elif event_type == "FirmwareUpdated":
        metadata = {"new_version": random.choice(["3.2.1", "3.3.0-beta", "4.0.0"])}

    return {
        "event_id": f"evt-{uuid.uuid4()}",
        "camera_id": camera_id,
        "site_id": mapping["site_id"],
        "customer_id": mapping["customer_id"],
        "event_type": event_type,
        "severity": severity,
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "confidence": confidence,
        "metadata": json.dumps(metadata) if metadata else None,
    }


def main():
    parser = argparse.ArgumentParser(description="Stream synthetic camera events")
    parser.add_argument("--events-per-second", type=float, default=10)
    parser.add_argument("--duration-seconds", type=int, default=60,
                        help="0 = run forever")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    interval = 1.0 / args.events_per_second if args.events_per_second > 0 else 0.1
    start_time = time.time()
    count = 0

    try:
        while True:
            event = generate_event()
            print(json.dumps(event, default=str), flush=True)
            count += 1

            if args.duration_seconds > 0:
                elapsed = time.time() - start_time
                if elapsed >= args.duration_seconds:
                    break

            time.sleep(interval)
    except KeyboardInterrupt:
        pass

    print(f"\n--- Streamed {count} events ---", file=sys.stderr)


if __name__ == "__main__":
    main()
