# Scheduled Netcat Listener

A lightweight Python tool that schedules a `netcat` (`nc`) listener to start
on a target machine at a specific time (or after a delay), listens on a
chosen port, and logs any activity to a file. Built for a controlled lab
environment as part of a university cybersecurity course project.

## Features

- Schedule a listener to start at a specific clock time (`--time`) or after
  a delay (`--delay`)
- Listen on any TCP port
- Optionally auto-stop the listener after a set duration
- Logs every action (scheduling, start, incoming data, stop) to both the
  console and `listener.log`
- Works with either `nc` or `ncat`, whichever is installed

## Requirements

- Python 3.7+
- `netcat` (`nc`) or `ncat` installed and available on `PATH`
  - Debian/Ubuntu: `sudo apt install netcat-traditional`
  - macOS (Homebrew): `brew install netcat`
  - Windows: install `ncat` via [Nmap](https://nmap.org/ncat/) or use WSL

No third-party Python packages are required — the tool only uses the
standard library.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/CSEC-3355/Beta.git
   cd Beta
   ```
2. Confirm `nc` (or `ncat`) is installed:
   ```bash
   nc -h
   ```
3. No further setup needed — the script is a single file.

## Usage

**Start a listener on port 4444 at 14:30 today (or tomorrow if that time
has already passed), running for 10 minutes:**
```bash
python3 scheduled_listener.py --port 4444 --time 14:30 --duration 600
```

**Start a listener 5 minutes from now and leave it running until manually
stopped (Ctrl+C):**
```bash
python3 scheduled_listener.py --port 4444 --delay 300
```

### Arguments

| Flag | Description | Required |
|------|-------------|----------|
| `--port` | Port to listen on | Yes |
| `--time` | Start time today, 24h format `HH:MM` | No (use this or `--delay`) |
| `--delay` | Start after this many seconds | No (use this or `--time`) |
| `--duration` | How long to keep listening, in seconds | No — runs until stopped if omitted |

### Example Session

```
$ python3 scheduled_listener.py --port 4444 --delay 10 --duration 30
2026-08-07 10:00:00 [INFO] Listener scheduled to start at 2026-08-07 10:00:10
2026-08-07 10:00:10 [INFO] Starting listener: nc -lvnp 4444
2026-08-07 10:00:15 [INFO] [nc] Listening on 0.0.0.0 4444
2026-08-07 10:00:22 [INFO] [nc] Connection received on 192.168.1.20 51422
2026-08-07 10:00:40 [INFO] Listener stopped.
```

## Lab Use Notice

This tool is intended for use in an isolated lab environment on machines
you own or have explicit authorization to test. Running listeners against
systems without permission may violate computer misuse laws.

## Project Info

- Course: CSEC-3355
- Team: Beta
- Project: Scheduled Listener using Netcat
