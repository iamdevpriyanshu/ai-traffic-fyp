from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import cv2
import numpy as np


@dataclass
class DetectionStats:
    weighted_density: float
    raw_counts: Dict[str, int]
    avg_confidence: float


class VehicleDetector:
    def __init__(self, cfg: dict) -> None:
        self.cfg = cfg
        det_cfg = cfg["detection"]
        self.conf_thr = float(det_cfg["confidence_threshold"])
        self.low_conf_thr = float(det_cfg["fallback_confidence_threshold"])
        self.weights = det_cfg["density_weights"]
        self.class_id_to_name = {v: k for k, v in det_cfg["classes"].items()}

        self.model = None
        self._init_model(det_cfg["model_name"])

    def _init_model(self, model_name: str) -> None:
        try:
            from ultralytics import YOLO

            self.model = YOLO(model_name)
        except Exception as e:  # pragma: no cover - runtime fallback
            print(f"[WARN] Could not initialize YOLO model ({e}). Using no-detection fallback.")
            self.model = None

    def detect_density(self, frame: np.ndarray) -> Tuple[DetectionStats, np.ndarray]:
        if self.model is None:
            stats = DetectionStats(weighted_density=0.0, raw_counts={}, avg_confidence=0.0)
            return stats, frame

        results = self.model(frame, verbose=False)
        result = results[0]
        boxes = result.boxes

        counts: Dict[str, int] = {}
        confs: List[float] = []
        overlay = frame.copy()

        if boxes is not None:
            for box in boxes:
                conf = float(box.conf[0])
                if conf < self.low_conf_thr:
                    continue

                cls_id = int(box.cls[0])
                name = self.class_id_to_name.get(cls_id, "")
                if name not in self.weights:
                    continue

                if conf >= self.conf_thr:
                    counts[name] = counts.get(name, 0) + 1
                confs.append(conf)

                xyxy = box.xyxy[0].cpu().numpy().astype(int)
                x1, y1, x2, y2 = xyxy
                color = (0, 200, 0) if conf >= self.conf_thr else (0, 165, 255)
                cv2.rectangle(overlay, (x1, y1), (x2, y2), color, 2)
                cv2.putText(
                    overlay,
                    f"{name}:{conf:.2f}",
                    (x1, max(20, y1 - 5)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    color,
                    1,
                    cv2.LINE_AA,
                )

        weighted_density = 0.0
        for cls_name, n in counts.items():
            weighted_density += self.weights.get(cls_name, 0.0) * n

        avg_conf = float(np.mean(confs)) if confs else 0.0
        stats = DetectionStats(weighted_density=weighted_density, raw_counts=counts, avg_confidence=avg_conf)
        return stats, overlay
