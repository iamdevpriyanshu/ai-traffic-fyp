# Final Demo Script (5-7 minutes)

## 1) Problem Statement (30-45 sec)
- Fixed-time traffic signals waste green time and increase waiting.
- Goal: autonomous AI-based timing based on real traffic density.

## 2) Architecture Walkthrough (60 sec)
- 4 camera feeds -> object detection -> density estimator -> scheduler -> state machine -> GPIO.
- Safety gates: yellow and all-red between phase changes.

## 3) Video Demo (2 min)
- Run `python video_demo_runner.py`.
- Show:
  - Detections on all 4 directions.
  - Density values per direction.
  - Current phase (active direction, stage, countdown).
  - Automatic green allocation changes when traffic pattern changes.

## 4) Live Camera Demo (2 min)
- Run `python live_camera_runner.py` with 4 USB cameras.
- Move vehicles/objects in one direction and show timing shifts automatically.

## 5) Hardware Control Proof (1 min)
- Enable GPIO in `config.yaml` on Raspberry Pi.
- Show traffic LEDs changing with scheduler states.
- If hardware unavailable, show software timings and explain fallback.

## 6) Research Comparison (45 sec)
- Run `python evaluation/benchmark_compare.py`.
- Present output CSV showing dynamic policy vs fixed-time baseline.
- Explain metrics:
  - average wait proxy (lower is better)
  - throughput proxy (higher is better)
