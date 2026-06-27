"""
Miscellaneous helpers for the Vehicle Detection System.
"""

from __future__ import annotations

import io
import tempfile
from pathlib import Path
from typing import Optional, Tuple

import cv2
import numpy as np


def get_video_info(path: str) -> dict:
    """Return basic metadata about a video file."""
    cap = cv2.VideoCapture(path)
    info = {
        "width":      int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        "height":     int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        "fps":        cap.get(cv2.CAP_PROP_FPS) or 25.0,
        "frame_count": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        "duration_s": 0.0,
    }
    if info["fps"] > 0:
        info["duration_s"] = info["frame_count"] / info["fps"]
    cap.release()
    return info


def save_uploaded_video(uploaded_file) -> str:
    """Save a Streamlit UploadedFile to a temp file and return its path."""
    suffix = Path(uploaded_file.name).suffix or ".mp4"
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp.write(uploaded_file.read())
    tmp.flush()
    return tmp.name


def frame_to_bytes(frame: np.ndarray, quality: int = 85) -> bytes:
    _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return buf.tobytes()


def resize_frame(frame: np.ndarray, max_width: int = 1280) -> np.ndarray:
    h, w = frame.shape[:2]
    if w <= max_width:
        return frame
    scale = max_width / w
    return cv2.resize(frame, (max_width, int(h * scale)), interpolation=cv2.INTER_LINEAR)


def format_duration(seconds: float) -> str:
    seconds = int(seconds)
    h, r  = divmod(seconds, 3600)
    m, s  = divmod(r, 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def class_badge_html(vehicle_class: str) -> str:
    palette = {
        "Car":        ("#dcfce7", "#15803d"),
        "Motorcycle": ("#fef9c3", "#a16207"),
        "Bus":        ("#dbeafe", "#1d4ed8"),
        "Truck":      ("#fee2e2", "#b91c1c"),
        "Bicycle":    ("#e0f2fe", "#0369a1"),
    }
    bg, fg = palette.get(vehicle_class, ("#f1f5f9", "#475569"))
    return (
        f'<span style="background:{bg};color:{fg};padding:2px 10px;'
        f'border-radius:99px;font-size:0.75rem;font-weight:600;">'
        f'{vehicle_class}</span>'
    )


def draw_fps_overlay(frame: np.ndarray, fps: float, mode: str = "") -> np.ndarray:
    label = f"FPS: {fps:.1f}"
    if mode:
        label = f"{mode} | {label}"
    cv2.putText(
        frame, label, (10, 28),
        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 100), 2, cv2.LINE_AA
    )
    return frame
