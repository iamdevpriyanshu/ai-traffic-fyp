from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np

from common import DIRECTIONS, ensure_dir, load_config, now_ts, write_jsonl
from control.scheduler import DensityScheduler
from control.state_machine import SignalStateMachine
from hardware.gpio_controller import GPIOController
from perception.detector import DetectionStats, VehicleDetector


def _put_text(frame: np.ndarray, line1: str, line2: str = "") -> np.ndarray:
    cv2.putText(frame, line1, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2, cv2.LINE_AA)
    if line2:
        cv2.putText(frame, line2, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    return frame


def _compose_grid(frames: Dict[str, np.ndarray]) -> np.ndarray:
    h, w = next(iter(frames.values())).shape[:2]
    ordered = [frames[d] for d in DIRECTIONS]
    top = np.hstack([ordered[0], ordered[1]])
    bottom = np.hstack([ordered[2], ordered[3]])
    return np.vstack([top, bottom]).reshape(h * 2, w * 2, 3)


def _open_sources(cfg: dict, mode: str) -> Dict[str, cv2.VideoCapture]:
    caps: Dict[str, cv2.VideoCapture] = {}
    for d in DIRECTIONS:
        source = cfg["inputs"]["directions"][d]["video"] if mode == "video" else cfg["inputs"]["directions"][d]["camera_index"]
        cap = cv2.VideoCapture(source)
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open source for {d}: {source}")
        caps[d] = cap
    return caps


def run(mode: str, max_cycles: int = 30, config_path: str = "config.yaml") -> None:
    cfg = load_config(config_path)
    ensure_dir(cfg["app"]["output_dir"])
    timestamp = now_ts()
    cycle_log = str(Path(cfg["app"]["output_dir"]) / f"cycle_log_{mode}_{timestamp}.jsonl")
    metrics_csv = str(Path(cfg["app"]["output_dir"]) / f"metrics_{mode}_{timestamp}.csv")

    detector = VehicleDetector(cfg)
    scheduler = DensityScheduler(cfg)
    machine = SignalStateMachine(cfg["scheduler"]["yellow_sec"], cfg["scheduler"]["all_red_sec"])
    gpio = GPIOController(cfg)
    caps = _open_sources(cfg, mode)
    display = bool(cfg["app"]["display"])

    print(f"[INFO] Mode={mode}, logging to {cycle_log}")
    try:
        with Path(metrics_csv).open("w", newline="", encoding="utf-8") as fcsv:
            writer = csv.DictWriter(
                fcsv,
                fieldnames=["cycle", "selected", "green_sec", "fallback_used", "north", "south", "east", "west"],
            )
            writer.writeheader()

            for cycle in range(1, max_cycles + 1):
                densities: Dict[str, float] = {d: 0.0 for d in DIRECTIONS}
                overlay_frames: Dict[str, np.ndarray] = {}
                avg_conf_values: List[float] = []

                for d, cap in caps.items():
                    ok, frame = cap.read()
                    if not ok:
                        if mode == "video":
                            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                            ok, frame = cap.read()
                        if not ok:
                            frame = np.zeros((360, 640, 3), dtype=np.uint8)

                    stats, overlay = detector.detect_density(frame)
                    densities[d] = stats.weighted_density
                    avg_conf_values.append(stats.avg_confidence)
                    overlay_frames[d] = _put_text(
                        overlay,
                        f"{d.upper()} density={stats.weighted_density:.2f}",
                        f"counts={stats.raw_counts}",
                    )

                low_confidence_mode = (float(np.mean(avg_conf_values)) if avg_conf_values else 0.0) < 0.3
                decision = scheduler.choose_phase(densities, low_confidence_mode=low_confidence_mode)
                writer.writerow(
                    {
                        "cycle": cycle,
                        "selected": decision.direction,
                        "green_sec": decision.green_sec,
                        "fallback_used": decision.fallback_used,
                        "north": densities["north"],
                        "south": densities["south"],
                        "east": densities["east"],
                        "west": densities["west"],
                    }
                )

                write_jsonl(
                    cycle_log,
                    {
                        "cycle": cycle,
                        "decision": decision.direction,
                        "green_sec": decision.green_sec,
                        "densities": densities,
                        "fallback_used": decision.fallback_used,
                        "reason": decision.reason,
                    },
                )

                for snap in machine.run_phase(decision.direction, decision.green_sec):
                    gpio.apply_lights(snap.lights)
                    if display:
                        grid = _compose_grid(overlay_frames)
                        grid = _put_text(
                            grid,
                            f"Cycle {cycle} | Active={snap.phase_direction.upper()} | {snap.stage} {snap.seconds}s",
                            f"Fallback={decision.fallback_used} Reason={decision.reason}",
                        )
                        cv2.imshow("AI Traffic Management", grid)
                        key = cv2.waitKey(1) & 0xFF
                        if key == ord("q"):
                            raise KeyboardInterrupt
                    machine.sleep_tick()
    except KeyboardInterrupt:
        print("[INFO] Stopped by user.")
    finally:
        for cap in caps.values():
            cap.release()
        gpio.cleanup()
        cv2.destroyAllWindows()
        print(f"[INFO] Metrics saved: {metrics_csv}")
        print(f"[INFO] Cycle log saved: {cycle_log}")


def cli() -> None:
    parser = argparse.ArgumentParser(description="AI Traffic Management runtime")
    parser.add_argument("--mode", choices=["video", "live"], required=True, help="Run mode")
    parser.add_argument("--max-cycles", type=int, default=30, help="Maximum number of cycles")
    parser.add_argument("--config", type=str, default="config.yaml", help="Path to config")
    args = parser.parse_args()
    run(mode=args.mode, max_cycles=args.max_cycles, config_path=args.config)


if __name__ == "__main__":
    cli()
