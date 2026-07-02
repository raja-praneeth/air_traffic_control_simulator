# Air Traffic Control Simulator

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-yellow)
![DSA](https://img.shields.io/badge/Topic-Data%20Structures%20%26%20Algorithms-orange)
![License](https://img.shields.io/badge/License-MIT-green)

A desktop simulation of an airport's landing-traffic controller, built to demonstrate core data structures working together in a realistic scheduling problem: **which plane lands next, and on which runway, when both emergencies and normal traffic are competing for limited resources?**

## Overview

Planes arrive with a flight number, fuel level, and status (Normal / Low Fuel / Emergency / Medical Emergency). The controller must always land emergencies first, then work through everyone else — while never double-booking a runway. This project implements that logic from scratch using four distinct data structures, each chosen for the job it's best at, plus a Tkinter GUI to drive and visualize the simulation live.

## Data Structures Used

| Structure | Implementation | Used For |
|---|---|---|
| **Priority Queue (min-heap)** | `heapq` via `EmergencyPriorityQueue` | Emergency/medical planes — always landed in strict priority order (lowest fuel first among emergencies) |
| **Queue (FIFO)** | Custom `LinkedListQueue` (hand-built linked list, not Python's `deque`) | Standard/low-fuel traffic — served in arrival order |
| **Stack (LIFO)** | `Stack` | Landed-planes history — supports "last 5 landed" lookups |
| **Queue (FIFO)** | `collections.deque` | Available runway pool — runways are handed out and returned in rotation |
| **Hash Map** | `dict` (`plane_registry`) | O(1) flight-number lookup for the search feature |

## Priority Logic

Each plane's landing priority (lower = lands sooner) is computed on registration:

```
Emergency / Medical Emergency  →  priority = max(0, 20 − fuel_level)   # critical fuel = highest priority
Low Fuel                       →  priority = 100 + fuel_level
Normal                         →  priority = 200 + fuel_level
```

This guarantees: **all emergencies land before any standard traffic**, and within each band, lower fuel means higher urgency.

## GUI

Built with Tkinter — start a simulation with a chosen number of runways, register planes manually or bulk-load them from an Excel file, then process landings in batches. Runway assignment and release are simulated with real time delays (`after()` callbacks) so you can watch traffic clear in real time.

![GUI Screenshot](docs/gui_screenshot.png)

*Screenshot: 8 planes loaded from `data/planes_input.xlsx` — 3 auto-sorted into the emergency queue, 5 into standard, ready for landing.*

## Bulk Loading from Excel

`data/planes_input.xlsx` is a sample input file with the required columns:

| FlightNumber | FuelLevel | Status |
|---|---|---|
| QR999 | 5 | Emergency |
| LH321 | 15 | Medical Emergency |
| AI202 | 30 | Normal |
| ... | ... | ... |

The loader validates each row, skips malformed entries with a logged reason, and reports how many planes were successfully registered.

## Running It

```bash
pip install -r requirements.txt
python atc_simulator.py
```

> Tkinter ships with most Python installations. On some Linux distros you may need to install it separately: `sudo apt-get install python3-tk`.

**Usage:**
1. Set the number of runways and click **Start Simulation**
2. Register planes manually, or click **Load from Excel...** and select `data/planes_input.xlsx`
3. Set a batch size and click **Process Batch** to land planes (emergencies always go first)
4. Use **Show System Status** to see queue states and recently landed planes, or **Search Flight** to look up any registered plane by flight number

## Repository Structure

```
.
├── atc_simulator.py         # Full implementation: data structures + Tkinter GUI
├── data/
│   └── planes_input.xlsx    # Sample bulk-load input
├── docs/
│   └── gui_screenshot.png
├── requirements.txt
└── LICENSE
```

## License

MIT — see [LICENSE](LICENSE).
