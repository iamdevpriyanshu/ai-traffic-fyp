from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Dict, Iterator, Tuple

from common import DIRECTIONS


@dataclass
class SignalSnapshot:
    phase_direction: str
    stage: str
    seconds: int
    lights: Dict[str, str]


class SignalStateMachine:
    def __init__(self, yellow_sec: int, all_red_sec: int) -> None:
        self.yellow_sec = int(yellow_sec)
        self.all_red_sec = int(all_red_sec)

    def run_phase(self, direction: str, green_sec: int) -> Iterator[SignalSnapshot]:
        for stage, dur in [
            ("green", int(green_sec)),
            ("yellow", self.yellow_sec),
            ("all_red", self.all_red_sec),
        ]:
            lights = self._build_lights(direction, stage)
            for t in range(dur, 0, -1):
                yield SignalSnapshot(
                    phase_direction=direction,
                    stage=stage,
                    seconds=t,
                    lights=lights,
                )

    def _build_lights(self, direction: str, stage: str) -> Dict[str, str]:
        lights: Dict[str, str] = {d: "red" for d in DIRECTIONS}
        if stage == "green":
            lights[direction] = "green"
        elif stage == "yellow":
            lights[direction] = "yellow"
        return lights

    @staticmethod
    def sleep_tick() -> None:
        time.sleep(1)
