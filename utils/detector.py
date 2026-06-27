"""
YOLOv8 + ByteTrack vehicle detector.

Supports:
    - Frame-by-frame detection with tracking
    - Configurable confidence / IoU thresholds
    - Returns structured DetectionResult objects
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import cv2
import numpy as np

# Vehicle class names from COCO dataset
VEHICLE_CLASSES = {
    2:  "Car",
    3:  "Motorcycle",
    5:  "Bus",
    7:  "Truck",
    1:  "Bicycle",
}

# Color palette per class (BGR)
CLASS_COLORS = {
    "Car":        (52,  168, 83),
    "Motorcycle": (251, 140, 0),
    "Bus":        (25,  118, 210),
    "Truck":      (194, 24,  91),
    "Bicycle":    (0,   151, 167),
}
DEFAULT_COLOR = (100, 100, 100)


@dataclass
class Detection:
    track_id:      int
    vehicle_class: str
    confidence:    float
    bbox:          Tuple[int, int, int, int]   # x1, y1, x2, y2
    color:         Tuple[int, int, int] = field(default_factory=lambda: DEFAULT_COLOR)


@dataclass
class FrameResult:
    frame:       np.ndarray
    detections:  List[Detection]
    fps:         float
    frame_number: int
    timestamp_ms: float


class VehicleDetector:
    """
    Wraps YOLOv8 with ByteTrack-style tracking.

    Falls back to mock detections when ultralytics is unavailable
    (useful for UI / demo testing without a GPU environment).
    """

    def __init__(
        self,
        model_size: str = "yolov8n",
        conf_threshold: float = 0.40,
        iou_threshold: float  = 0.45,
        device: str = "cpu",
    ):
        self.conf_threshold = conf_threshold
        self.iou_threshold  = iou_threshold
        self.device         = device
        self.model          = None
        self._tracker       = None
        self._model_size    = model_size
        self._frame_times: List[float] = []
        self._mock_mode     = False

        self._load_model(model_size)

    # ── Model loading ──────────────────────────────────────────────────────

    def _load_model(self, model_size: str):
        try:
            from ultralytics import YOLO
            model_name = f"{model_size}.pt"
            self.model = YOLO(model_name)
            self.model.to(self.device)
            self._mock_mode = False
        except Exception as exc:
            print(f"[VehicleDetector] Could not load YOLOv8: {exc}. Running in MOCK mode.")
            self._mock_mode = True

    # ── Public API ─────────────────────────────────────────────────────────

    def process_frame(
        self,
        frame: np.ndarray,
        frame_number: int = 0,
        timestamp_ms: float = 0.0,
        draw: bool = True,
    ) -> FrameResult:
        t0 = time.perf_counter()

        if self._mock_mode:
            detections = self._mock_detections(frame, frame_number)
        else:
            detections = self._yolo_detect(frame)

        annotated = self._annotate(frame.copy(), detections) if draw else frame.copy()

        elapsed = time.perf_counter() - t0
        self._frame_times.append(elapsed)
        if len(self._frame_times) > 30:
            self._frame_times.pop(0)
        fps = 1.0 / (sum(self._frame_times) / len(self._frame_times))

        return FrameResult(
            frame=annotated,
            detections=detections,
            fps=fps,
            frame_number=frame_number,
            timestamp_ms=timestamp_ms,
        )

    @property
    def is_mock(self) -> bool:
        return self._mock_mode

    # ── YOLOv8 detection ──────────────────────────────────────────────────

    def _yolo_detect(self, frame: np.ndarray) -> List[Detection]:
        try:
            results = self.model.track(
                frame,
                persist=True,
                conf=self.conf_threshold,
                iou=self.iou_threshold,
                classes=list(VEHICLE_CLASSES.keys()),
                verbose=False,
            )
        except Exception:
            return []

        detections: List[Detection] = []
        if not results or results[0].boxes is None:
            return detections

        boxes = results[0].boxes
        for box in boxes:
            cls_id     = int(box.cls[0])
            if cls_id not in VEHICLE_CLASSES:
                continue
            conf       = float(box.conf[0])
            cls_name   = VEHICLE_CLASSES[cls_id]
            track_id   = int(box.id[0]) if box.id is not None else -1
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            detections.append(Detection(
                track_id=track_id,
                vehicle_class=cls_name,
                confidence=conf,
                bbox=(x1, y1, x2, y2),
                color=CLASS_COLORS.get(cls_name, DEFAULT_COLOR),
            ))
        return detections

    # ── Mock detections for demo mode ─────────────────────────────────────

    def _mock_detections(self, frame: np.ndarray, frame_number: int) -> List[Detection]:
        h, w = frame.shape[:2]
        rng   = np.random.default_rng(frame_number % 50)
        n     = rng.integers(1, 5)
        classes = list(VEHICLE_CLASSES.values())
        detections: List[Detection] = []
        for i in range(n):
            cls  = classes[rng.integers(0, len(classes))]
            x1   = int(rng.integers(10, w - 120))
            y1   = int(rng.integers(10, h - 80))
            x2   = x1 + int(rng.integers(80, 180))
            y2   = y1 + int(rng.integers(50, 100))
            x2, y2 = min(x2, w - 1), min(y2, h - 1)
            conf = round(float(rng.uniform(0.50, 0.99)), 2)
            detections.append(Detection(
                track_id=i + 1 + (frame_number // 5),
                vehicle_class=cls,
                confidence=conf,
                bbox=(x1, y1, x2, y2),
                color=CLASS_COLORS.get(cls, DEFAULT_COLOR),
            ))
        return detections

    # ── Annotation ────────────────────────────────────────────────────────

    def _annotate(self, frame: np.ndarray, detections: List[Detection]) -> np.ndarray:
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            color = det.color

            # bounding box
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

            # label background
            label = f"#{det.track_id} {det.vehicle_class} {det.confidence:.0%}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(frame, (x1, y1 - th - 6), (x1 + tw + 6, y1), color, -1)
            cv2.putText(
                frame, label,
                (x1 + 3, y1 - 4),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                (255, 255, 255), 1, cv2.LINE_AA,
            )
        return frame

    # ── Utilities ─────────────────────────────────────────────────────────

    @staticmethod
    def encode_frame(frame: np.ndarray, quality: int = 85) -> bytes:
        _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
        return buf.tobytes()

    def update_thresholds(self, conf: float, iou: float):
        self.conf_threshold = conf
        self.iou_threshold  = iou

    def reload_model(self, model_size: str):
        self._model_size = model_size
        self._load_model(model_size)
