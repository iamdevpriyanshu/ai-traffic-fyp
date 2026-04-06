from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from common import DIRECTIONS, CycleDecision


@dataclass
class SchedulerState:
    cycles_waited: Dict[str, int]


class DensityScheduler:
    def __init__(self, cfg: dict) -> None:
        scfg = cfg["scheduler"]
        self.base_green = int(scfg["base_green_sec"])
        self.min_green = int(scfg["min_green_sec"])
        self.max_green = int(scfg["max_green_sec"])
        self.fairness_boost = int(scfg["fairness_boost_sec"])
        self.starvation_threshold = int(scfg["starvation_threshold_cycles"])
        self.fallback_fixed = int(scfg["fallback_fixed_green_sec"])
        self.state = SchedulerState(cycles_waited={d: 0 for d in DIRECTIONS})

    def _normalize(self, densities: Dict[str, float]) -> Dict[str, float]:
        max_d = max(densities.values()) if densities else 0.0
        if max_d <= 0:
            return {k: 0.0 for k in DIRECTIONS}
        return {k: float(v) / max_d for k, v in densities.items()}

    def choose_phase(self, densities: Dict[str, float], low_confidence_mode: bool = False) -> CycleDecision:
        if low_confidence_mode or all(v <= 0 for v in densities.values()):
            direction = self._round_robin_fallback()
            green = self.fallback_fixed
            self._advance_wait_counters(direction)
            return CycleDecision(
                direction=direction,
                green_sec=green,
                densities=densities,
                fallback_used=True,
                reason="low_confidence_or_zero_density",
            )

        nd = self._normalize(densities)
        best_dir = max(DIRECTIONS, key=lambda d: nd[d] + self._fairness_term(d))
        green = int(self.base_green + (self.max_green - self.base_green) * nd[best_dir])
        green = max(self.min_green, min(self.max_green, green))
        self._advance_wait_counters(best_dir)
        return CycleDecision(direction=best_dir, green_sec=green, densities=densities, fallback_used=False)

    def _fairness_term(self, direction: str) -> float:
        waited = self.state.cycles_waited[direction]
        if waited < self.starvation_threshold:
            return 0.0
        return self.fairness_boost / max(1.0, (self.max_green - self.base_green))

    def _advance_wait_counters(self, selected: str) -> None:
        for d in DIRECTIONS:
            if d == selected:
                self.state.cycles_waited[d] = 0
            else:
                self.state.cycles_waited[d] += 1

    def _round_robin_fallback(self) -> str:
        waited_items: List[tuple[str, int]] = list(self.state.cycles_waited.items())
        waited_items.sort(key=lambda x: x[1], reverse=True)
        return waited_items[0][0]
