"""
Batch data generator — produces CSV reference data and Parquet historical events.

Generates:
  sample_data/
    customers.csv
    sites.csv
    cameras.csv
    events/
      events_YYYY-MM-DD.parquet  (one file per day)
"""

import argparse
import csv
import os
import random
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CUSTOMERS = [
    ("CUST-001", "SecureTech Industries", "Retail", "Enterprise", "FR"),
    ("CUST-002", "CamGuard Solutions", "Logistics", "Premium", "DE"),
    ("CUST-003", "Eagle Eye Security", "Residential", "Standard", "US"),
    ("CUST-004", "VigiCorp", "Healthcare", "Enterprise", "GB"),
    ("CUST-005", "SightLine Inc.", "Retail", "Premium", "ES"),
]

CITIES = {
    "FR": [("Paris", "Europe/Paris"), ("Lyon", "Europe/Paris"), ("Marseille", "Europe/Paris")],
    "DE": [("Berlin", "Europe/Berlin"), ("Munich", "Europe/Berlin")],
    "US": [("New York", "America/New_York"), ("Los Angeles", "America/Los_Angeles")],
    "GB": [("London", "Europe/London"), ("Manchester", "Europe/London")],
    "ES": [("Madrid", "Europe/Madrid"), ("Barcelona", "Europe/Madrid")],
}

CAMERA_MODELS = ["CamX-100", "CamX-200Pro", "CamX-300PTZ", "CamX-50Lite"]

FIRMWARE_VERSIONS = ["3.1.0", "3.2.1", "3.3.0-beta", "4.0.0"]

EVENT_TYPES = [
    ("MotionDetected", "Low", 0.45),
    ("PersonDetected", "Medium", 0.25),
    ("TamperDetected", "Critical", 0.02),
    ("LowBattery", "High", 0.05),
    ("Offline", "High", 0.03),
    ("FirmwareUpdated", "Info", 0.20),
]

# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------


def generate_sites(customers: list) -> list:
    """Generate 2–4 sites per customer."""
    sites = []
    site_counter = 1
    for cust_id, _, _, _, country in customers:
        num_sites = random.randint(2, 4)
        for _ in range(num_sites):
            city, tz = random.choice(CITIES[country])
            sites.append({
                "site_id": f"SITE-{site_counter:04d}",
                "site_name": f"{city} Office {site_counter}",
                "address": f"{random.randint(1, 200)} Main Street",
                "city": city,
                "country": country,
                "timezone": tz,
                "customer_id": cust_id,
            })
            site_counter += 1
    return sites


def generate_cameras(sites: list) -> list:
    """Generate 3–8 cameras per site."""
    cameras = []
    cam_counter = 1
    for site in sites:
        num_cameras = random.randint(3, 8)
        for _ in range(num_cameras):
            cameras.append({
                "camera_id": f"CAM-{cam_counter:05d}",
                "camera_model": random.choice(CAMERA_MODELS),
                "firmware_version": random.choice(FIRMWARE_VERSIONS),
                "install_date": str(
                    date(2024, 1, 1) + timedelta(days=random.randint(0, 700))
                ),
                "site_id": site["site_id"],
                "customer_id": site["customer_id"],
                "is_active": random.random() > 0.05,  # 95% active
            })
            cam_counter += 1
    return cameras


def generate_event(camera: dict, ts: datetime) -> dict:
    """Generate a single camera event."""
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
        metadata = (
            f'{{"bounding_boxes": [{{"x": {random.randint(0, 300)}, '
            f'"y": {random.randint(0, 200)}, "w": {random.randint(30, 80)}, '
            f'"h": {random.randint(80, 200)}}}]}}'
        )
    elif event_type == "LowBattery":
        metadata = f'{{"battery_pct": {random.randint(1, 15)}}}'
    elif event_type == "FirmwareUpdated":
        metadata = f'{{"new_version": "{random.choice(FIRMWARE_VERSIONS)}"}}'

    return {
        "event_id": f"evt-{uuid.uuid4()}",
        "camera_id": camera["camera_id"],
        "site_id": camera["site_id"],
        "customer_id": camera["customer_id"],
        "event_type": event_type,
        "severity": severity,
        "timestamp": ts.isoformat() + "Z",
        "confidence": confidence,
        "metadata": metadata,
    }


def generate_daily_events(cameras: list, event_date: date, events_per_day: int) -> list:
    """Generate events for a single day spread across active cameras."""
    active_cameras = [c for c in cameras if c["is_active"]]
    events = []
    for _ in range(events_per_day):
        camera = random.choice(active_cameras)
        hour = random.choices(range(24), weights=[
            1, 1, 1, 1, 1, 2, 3, 5, 7, 8, 9, 9,
            8, 7, 7, 8, 9, 8, 6, 4, 3, 2, 1, 1
        ])[0]
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        ms = random.randint(0, 999)
        ts = datetime(
            event_date.year, event_date.month, event_date.day,
            hour, minute, second, ms * 1000,
        )
        events.append(generate_event(camera, ts))
    return sorted(events, key=lambda e: e["timestamp"])


# ---------------------------------------------------------------------------
# Writers
# ---------------------------------------------------------------------------


def write_csv(filepath: str, rows: list, fieldnames: list):
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"  ✓ {filepath} ({len(rows)} rows)")


def write_parquet(filepath: str, events: list):
    """Write events as Parquet using pyarrow if available, else fall back to CSV."""
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq

        table = pa.Table.from_pylist(events)
        pq.write_table(table, filepath)
        print(f"  ✓ {filepath} ({len(events)} rows, Parquet)")
    except ImportError:
        # Fallback: write as CSV with .parquet.csv extension
        csv_path = filepath + ".csv"
        if events:
            write_csv(csv_path, events, list(events[0].keys()))
        print(f"  ⚠ pyarrow not installed — wrote CSV fallback: {csv_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic batch data")
    parser.add_argument("--output-dir", default="./sample_data", help="Output directory")
    parser.add_argument("--days", type=int, default=30, help="Number of historical days")
    parser.add_argument("--events-per-day", type=int, default=5000, help="Events per day")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    random.seed(args.seed)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "events").mkdir(exist_ok=True)

    print("Generating reference data...")

    # Customers
    customers_rows = [
        {
            "customer_id": c[0], "customer_name": c[1],
            "industry": c[2], "tier": c[3], "country": c[4],
            "created_date": str(date(2023, 1, 1) + timedelta(days=random.randint(0, 365))),
        }
        for c in CUSTOMERS
    ]
    write_csv(
        str(out / "customers.csv"), customers_rows,
        ["customer_id", "customer_name", "industry", "tier", "country", "created_date"],
    )

    # Sites
    sites = generate_sites(CUSTOMERS)
    write_csv(
        str(out / "sites.csv"), sites,
        ["site_id", "site_name", "address", "city", "country", "timezone", "customer_id"],
    )

    # Cameras
    cameras = generate_cameras(sites)
    cameras_csv = [{**c, "is_active": str(c["is_active"])} for c in cameras]
    write_csv(
        str(out / "cameras.csv"), cameras_csv,
        ["camera_id", "camera_model", "firmware_version", "install_date",
         "site_id", "customer_id", "is_active"],
    )

    # Events (daily Parquet files)
    print(f"\nGenerating {args.days} days × {args.events_per_day} events/day...")
    end_date = date.today()
    start_date = end_date - timedelta(days=args.days - 1)

    current = start_date
    total_events = 0
    while current <= end_date:
        events = generate_daily_events(cameras, current, args.events_per_day)
        write_parquet(str(out / "events" / f"events_{current}.parquet"), events)
        total_events += len(events)
        current += timedelta(days=1)

    print(f"\n✅ Done: {total_events:,} events across {args.days} days")
    print(f"   Reference: {len(customers_rows)} customers, {len(sites)} sites, {len(cameras)} cameras")
    print(f"   Output: {out.resolve()}")


if __name__ == "__main__":
    main()
