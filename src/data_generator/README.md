"""
Synthetic Data Generator — Connected Cameras Platform
======================================================
Generates realistic demo data for all layers of the platform:
  1. Reference data: customers, sites, cameras (CSV)
  2. Historical events: camera_events (Parquet)
  3. Streaming simulator: real-time JSON-lines to stdout

Usage:
  # Generate all batch files
  python generate_batch.py --output-dir ./sample_data --days 30 --events-per-day 5000

  # Stream events to stdout (pipe to Event Hub, file, or test harness)
  python generate_stream.py --events-per-second 10 --duration-seconds 60
"""
