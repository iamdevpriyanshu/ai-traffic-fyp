# Test Checklist

## Pre-run
- [ ] Python virtual environment active.
- [ ] Dependencies installed from `requirements.txt`.
- [ ] 4 input videos available in `data/videos/`.
- [ ] `config.yaml` paths and camera indices are correct.

## Video mode tests
- [ ] App starts without exceptions.
- [ ] All 4 streams render in one window.
- [ ] Detection overlays appear on moving vehicles.
- [ ] Densities update over time.
- [ ] Scheduler switches green direction automatically.
- [ ] Logs are written to `logs/`.

## Live mode tests
- [ ] 4 USB cameras open successfully.
- [ ] Latency remains acceptable for demo.
- [ ] Automatic timing reacts to traffic changes.

## Safety tests
- [ ] Phase sequence includes yellow stage.
- [ ] All-red stage appears before next green.
- [ ] No conflicting green output.

## Fallback tests
- [ ] Low confidence triggers fixed-cycle fallback.
- [ ] Zero/invalid detections do not crash runtime.
- [ ] If GPIO unavailable, simulation mode continues correctly.

## Hardware tests (Raspberry Pi)
- [ ] GPIO initialization succeeds.
- [ ] Each direction's red/yellow/green pin mapping behaves correctly.
- [ ] Cleanup occurs on exit (Ctrl+C).

## Benchmark/report tests
- [ ] `evaluation/benchmark_compare.py` runs successfully.
- [ ] Comparison CSV is created.
- [ ] Report includes dynamic vs fixed interpretation.
