#!/usr/bin/env python3
"""
scheduled_listener.py
----------------------
A simple tool that schedules a Netcat (nc) listener to start on a
target machine at a specific time (or after a delay) and listen on
a chosen port for an attacker-controlled connection.

This tool is built for a controlled lab environment as part of a
university cybersecurity course assignment. It does not exploit
anything by itself -- it simply automates starting/stopping `nc`
at a scheduled time and logs what happens.

Usage examples:
    # Start a listener on port 4444 at 14:30 (today, or tomorrow if
    # that time has already passed) and keep it running for 10 minutes
    python3 scheduled_listener.py --port 4444 --time 14:30 --duration 600

    # Start a listener 5 minutes from now, run until manually stopped
    python3 scheduled_listener.py --port 4444 --delay 300
"""

import argparse
import datetime
import logging
import shutil
import subprocess
import sys
import time

LOG_FILE = "listener.log"


def setup_logging():
    """Configure logging to both console and a log file."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler(sys.stdout),
        ],
    )


def find_netcat():
    """Locate an installed netcat binary (nc or ncat)."""
    for name in ("nc", "ncat"):
        path = shutil.which(name)
        if path:
            return path
    logging.error("No netcat binary (nc/ncat) found on this system. "
                   "Install netcat first, e.g. 'sudo apt install netcat'.")
    sys.exit(1)


def compute_start_time(target_time=None, delay_seconds=None):
    """Return a datetime for when the listener should start."""
    now = datetime.datetime.now()

    if delay_seconds is not None:
        return now + datetime.timedelta(seconds=delay_seconds)

    if target_time is not None:
        hour, minute = map(int, target_time.split(":"))
        start = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if start <= now:
            # Time has already passed today -> schedule for tomorrow
            start += datetime.timedelta(days=1)
        return start

    # Default: start immediately
    return now


def wait_until(start_time):
    """Sleep until the scheduled start_time, logging progress."""
    logging.info(f"Listener scheduled to start at {start_time}")
    while True:
        remaining = (start_time - datetime.datetime.now()).total_seconds()
        if remaining <= 0:
            break
        # Sleep in short chunks so we can be interrupted cleanly (Ctrl+C)
        time.sleep(min(remaining, 5))


def run_listener(nc_path, port, duration):
    """Start the netcat listener and let it run for `duration` seconds
    (or indefinitely if duration is None)."""
    cmd = [nc_path, "-lvnp", str(port)]
    logging.info(f"Starting listener: {' '.join(cmd)}")

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    try:
        if duration:
            deadline = time.time() + duration
            while time.time() < deadline:
                line = process.stdout.readline()
                if line:
                    logging.info(f"[nc] {line.rstrip()}")
                if process.poll() is not None:
                    break
                time.sleep(0.2)
        else:
            for line in process.stdout:
                logging.info(f"[nc] {line.rstrip()}")
    except KeyboardInterrupt:
        logging.info("Interrupted by user.")
    finally:
        if process.poll() is None:
            process.terminate()
            logging.info("Listener stopped.")


def main():
    parser = argparse.ArgumentParser(
        description="Schedule a netcat listener to start at a given time or after a delay."
    )
    parser.add_argument("--port", type=int, required=True, help="Port to listen on")
    parser.add_argument("--time", type=str, help="Start time today, 24h format HH:MM (e.g. 14:30)")
    parser.add_argument("--delay", type=int, help="Start after this many seconds instead of --time")
    parser.add_argument("--duration", type=int, default=None,
                         help="How long the listener should stay up, in seconds (default: until manually stopped)")
    args = parser.parse_args()

    if args.time and args.delay:
        parser.error("Use either --time or --delay, not both.")

    setup_logging()
    nc_path = find_netcat()

    start_time = compute_start_time(target_time=args.time, delay_seconds=args.delay)
    wait_until(start_time)
    run_listener(nc_path, args.port, args.duration)


if __name__ == "__main__":
    main()
