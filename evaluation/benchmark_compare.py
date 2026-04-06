from __future__ import annotations

import csv
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from control.scheduler import DensityScheduler


DIRECTIONS = ["north", "south", "east", "west"]


@dataclass
class QueueState:
    queues: Dict[str, float]


def _rand_arrival_profile(seed: int = 42, cycles: int = 120) -> List[Dict[str, float]]:
    random.seed(seed)
    profile = []
    for _ in range(cycles):
        profile.append(
            {
                "north": random.uniform(2, 9),
                "south": random.uniform(2, 9),
                "east": random.uniform(1, 8),
                "west": random.uniform(1, 8),
            }
        )
    return profile


def _simulate_dynamic(cfg: dict, arrivals: List[Dict[str, float]]) -> Dict[str, float]:
    sch = DensityScheduler(cfg)
    state = QueueState(queues={d: 0.0 for d in DIRECTIONS})
    total_wait = 0.0
    throughput = 0.0

    for arr in arrivals:
        for d in DIRECTIONS:
            state.queues[d] += arr[d]

        decision = sch.choose_phase(state.queues, low_confidence_mode=False)
        service = max(1.0, decision.green_sec / 4.0)
        served = min(state.queues[decision.direction], service)
        state.queues[decision.direction] -= served
        throughput += served
        total_wait += sum(state.queues.values())

    return {"avg_wait_proxy": total_wait / len(arrivals), "throughput_proxy": throughput}


def _simulate_fixed(cfg: dict, arrivals: List[Dict[str, float]]) -> Dict[str, float]:
    fixed_green = int(cfg["scheduler"]["fallback_fixed_green_sec"])
    state = QueueState(queues={d: 0.0 for d in DIRECTIONS})
    total_wait = 0.0
    throughput = 0.0

    i = 0
    for arr in arrivals:
        for d in DIRECTIONS:
            state.queues[d] += arr[d]

        direction = DIRECTIONS[i % len(DIRECTIONS)]
        i += 1
        service = max(1.0, fixed_green / 4.0)
        served = min(state.queues[direction], service)
        state.queues[direction] -= served
        throughput += served
        total_wait += sum(state.queues.values())

    return {"avg_wait_proxy": total_wait / len(arrivals), "throughput_proxy": throughput}


def run_benchmark(cfg: dict, out_csv: str = "logs/benchmark_comparison.csv") -> None:
    arrivals = _rand_arrival_profile()
    dynamic = _simulate_dynamic(cfg, arrivals)
    fixed = _simulate_fixed(cfg, arrivals)

    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    with Path(out_csv).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["policy", "avg_wait_proxy", "throughput_proxy"])
        writer.writeheader()
        writer.writerow({"policy": "dynamic_density", **dynamic})
        writer.writerow({"policy": "fixed_time", **fixed})
    print(f"[INFO] Benchmark written: {out_csv}")


if __name__ == "__main__":
    from common import load_config

    cfg = load_config("config.yaml")
    run_benchmark(cfg)
