from __future__ import annotations

from typing import Dict

from common import DIRECTIONS


class GPIOController:
    def __init__(self, cfg: dict) -> None:
        hcfg = cfg["hardware"]
        self.enabled = bool(hcfg["enabled"])
        self.mapping = hcfg["mapping"]
        self.gpio = None
        self.simulation = True
        self._init_backend(hcfg.get("gpio_backend", "auto"))

    def _init_backend(self, backend: str) -> None:
        if not self.enabled:
            return
        try:
            import RPi.GPIO as GPIO  # type: ignore

            self.gpio = GPIO
            self.gpio.setmode(GPIO.BCM)
            self.gpio.setwarnings(False)
            for d in DIRECTIONS:
                for color in ("red", "yellow", "green"):
                    self.gpio.setup(self.mapping[d][color], GPIO.OUT)
            self.simulation = False
            print("[INFO] GPIO backend initialized.")
        except Exception as e:  # pragma: no cover - runtime branch
            print(f"[WARN] GPIO unavailable ({e}), using simulation output.")
            self.simulation = True

    def apply_lights(self, lights: Dict[str, str]) -> None:
        if self.simulation:
            return
        assert self.gpio is not None
        for d in DIRECTIONS:
            active = lights[d]
            for color in ("red", "yellow", "green"):
                pin = self.mapping[d][color]
                self.gpio.output(pin, self.gpio.HIGH if color == active else self.gpio.LOW)

    def cleanup(self) -> None:
        if not self.simulation and self.gpio is not None:
            self.gpio.cleanup()
