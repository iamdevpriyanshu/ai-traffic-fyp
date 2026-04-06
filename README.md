# AI-Based Traffic Management System (FYP)

## What this project does
This project implements an AI-driven traffic signal controller for a 4-way intersection.

It:
- Runs vehicle detection on 4 directions using a pretrained Ultralytics YOLO model.
- Computes a per-direction traffic density score from detected vehicles.
- Dynamically selects the next green direction and green duration using a density-based scheduler.
- Applies safe signal transitions using a phase state machine: `green -> yellow -> all-red`.
- Optionally controls Raspberry Pi GPIO outputs for a hardware demo (otherwise it runs in software simulation).

The system supports:
- `video_demo_runner.py`: guaranteed demo using prerecorded videos (no camera dependency).
- `live_camera_runner.py`: live operation using 4 USB cameras.

## Features (demo-friendly)
- Automatic operation (no manual timing input).
- Live density-based timing decisions.
- Fail-safe fallback to a fixed cycle if detections are low-confidence or unavailable.
- Logged outputs to prove that the AI scheduler is working (even if hardware is not connected).
- Cross-platform development support (Windows/macOS). Hardware GPIO works on Raspberry Pi Linux.

## Folder Structure
- `runtime.py`: main orchestration loop (capture -> detect -> schedule -> signal -> log).
- `video_demo_runner.py`: runs `runtime.py` in `video` mode.
- `live_camera_runner.py`: runs `runtime.py` in `live` mode.
- `perception/detector.py`: detection and density score calculation.
- `control/scheduler.py`: density-to-green-time logic + fairness/anti-starvation.
- `control/state_machine.py`: conflict-safe phase transitions.
- `hardware/gpio_controller.py`: Raspberry Pi GPIO output layer (simulation fallback included).
- `evaluation/benchmark_compare.py`: dynamic-vs-fixed baseline comparison (runs without cameras).
- `config.yaml`: all settings for inputs, detection, scheduling, and GPIO mapping.
- Output:
  - `logs/`: cycle logs (JSONL) and metrics (CSV).
  - `data/videos/`: videos used for the demo in `video` mode.

## Setup (Windows / macOS)
1. Create and activate a virtual environment:
   - Windows (PowerShell):
     - `python -m venv .venv`
     - `.venv\\Scripts\\Activate.ps1`
   - macOS:
     - `python3 -m venv .venv`
     - `source .venv/bin/activate`

2. Install dependencies:
   - `pip install -r requirements.txt`

3. Prepare demo videos:
   - Place your videos here: `data/videos/`
   - File names expected by default in `config.yaml`:
     - `north.mp4`, `south.mp4`, `east.mp4`, `west.mp4`

4. Configure runtime:
   - Edit `config.yaml`:
     - For live mode: set `camera_index` for `north/south/east/west`
     - For detection: adjust `confidence_threshold` if needed
     - For scheduling: adjust `base_green_sec`, `min_green_sec`, `max_green_sec`
     - For hardware: set `hardware.enabled: true` and update `hardware.mapping`

## Run the project
### 1) Video demo (recommended for first successful run)
`python video_demo_runner.py`

### 2) Live camera mode
`python live_camera_runner.py`

Notes for live mode:
- Connect 4 USB cameras and ensure indices in `config.yaml` match your device order.
- The app will open one OpenCV window showing a 2x2 grid of all directions.

### 3) Benchmark comparison (dynamic vs fixed)
`python evaluation/benchmark_compare.py`

This produces: `logs/benchmark_comparison.csv`

## Raspberry Pi GPIO Hardware Demo
1. On the Raspberry Pi (Linux), enable GPIO:
   - Set in `config.yaml`: `hardware.enabled: true`
2. Wire your LEDs/relays to the BCM pins defined in:
   - `hardware.mapping.north/red|yellow|green` (and similarly for south/east/west)
3. Run the same Python scripts on the Pi:
   - `python live_camera_runner.py` (or `video_demo_runner.py`)

If GPIO is not available (e.g., running on Windows/macOS), the system automatically switches to simulation mode and still logs decisions.

## Outputs and logs
The runtime creates files in `logs/`:
- `cycle_log_<mode>_<timestamp>.jsonl`
  - One record per cycle: selected direction, green time, densities, fallback reason.
- `metrics_<mode>_<timestamp>.csv`
  - Tabular summary of densities and decisions across cycles.
- `evaluation/benchmark_compare.py` creates `logs/benchmark_comparison.csv`.

## How the timing decision works (short)
For each cycle, the system:
1. Detects vehicles per direction and computes a weighted density score.
2. Normalizes density and chooses:
   - `green_i = clamp(minGreen, maxGreen, base + k * normalized_density_i)`
3. Enforces fairness:
   - If a direction waits too many cycles, it gets a boost (anti-starvation).
4. Applies safe transitions:
   - Green for computed duration, then Yellow, then All-red.

## Troubleshooting
- Cameras not opening: verify `camera_index` in `config.yaml`.
- Video demo shows no detections: adjust `detection.confidence_threshold` (lower it slightly) and confirm videos include visible vehicles.
- Slow inference on edge device:
  - Switch model in `config.yaml` (`detection.model_name`)
  - Reduce FPS via `app.frame_skip` (and/or ensure small video resolution)
- GPIO not working:
  - Keep simulation mode and show logs for the demo if wiring is not ready.

