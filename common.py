from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

import yaml


DIRECTIONS = ["north", "south", "east", "west"]


@dataclass
class CycleDecision:
    direction: str
    green_sec: int
    densities: Dict[str, float]
    fallback_used: bool = False
    reason: str = ""


def load_config(config_path: str = "config.yaml") -> Dict[str, Any]:
    with Path(config_path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def ensure_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def now_ts() -> str:
    return time.strftime("%Y%m%d_%H%M%S")


def write_jsonl(path: str, row: Dict[str, Any]) -> None:
    with Path(path).open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
