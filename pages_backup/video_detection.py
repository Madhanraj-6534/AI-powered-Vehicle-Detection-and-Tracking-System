"""
Video Detection page – upload a video file and run detection.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import cv2
import streamlit as st

from utils.database import create_session, close_session, bulk_insert_detections
from utils.detector import VehicleDetector
from utils.helpers import save_uploaded_video, get_video_info, format_duration, resize_frame


# ── Detector singleton ─────────────────────────────────────────────────────

@st.cache_resource
def get_detector(model_size: str, conf: float, iou: float) -> VehicleDetector:
    return VehicleDetector(model_size=model_size, conf_threshold=conf, iou_threshold=iou)


def render():
    st.markdown('<p class="page-title">📹 Video Detection</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-subtitle">Upload a video file to detect and track vehicles frame-by-frame</p>', unsafe_allow_html=True)

    # ── Sidebar controls ───────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("### ⚙️ Detection Settings")
        model_size = st.selectbox(
            "Model",
            ["yolov8n", "yolov8s", "yolov8m", "yolov8l"],
            index=0,
            help="Larger models are more accurate but slower",
        )
        conf_thresh = st.slider("Confidence threshold", 0.1, 0.95, 0.40, 0.05)
        iou_thresh  = st.slider("IoU threshold (NMS)", 0.1, 0.95, 0.45, 0.05)
        skip_frames = st.slider("Process every N frames", 1, 10, 2,
                                help="Skip frames to speed up processing")
        draw_boxes  = st.checkbox("Draw bounding boxes", value=True)
        st.markdown("---")
        vehicle_filter = st.multiselect(
            "Vehicle filter (empty = all)",
            ["Car", "Motorcycle", "Bus", "Truck", "Bicycle"],
            default=[],
        )

    # ── File uploader ──────────────────────────────────────────────────────
    uploaded = st.file_uploader(
        "Drop a video file here or click to browse",
        type=["mp4", "avi", "mov", "mkv", "webm"],
        help="Supported: MP4, AVI, MOV, MKV, WebM",
    )

    if not uploaded:
        st.markdown(
            """
            <div class="vd-card" style="text-align:center;padding:3rem;">
                <div style="font-size:3rem;">🎬</div>
                <div style="font-size:1.1rem;font-weight:600;color:#334155;margin-top:12px;">No video selected</div>
                <div style="color:#94a3b8;margin-top:6px;">Upload a video file to begin vehicle detection</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # ── Video info ─────────────────────────────────────────────────────────
    tmp_path = save_uploaded_video(uploaded)
    info     = get_video_info(tmp_path)

    i1, i2, i3, i4 = st.columns(4)
    i1.metric("📐 Resolution", f"{info['width']}×{info['height']}")
    i2.metric("🎞️ FPS",        f"{info['fps']:.1f}")
    i3.metric("📦 Frames",     f"{info['frame_count']:,}")
    i4.metric("⏱️ Duration",   format_duration(info["duration_s"]))

    st.markdown("---")

    # ── Start detection ────────────────────────────────────────────────────
    col_btn, col_prog = st.columns([1, 3])
    with col_btn:
        run = st.button("▶️  Start Detection", type="primary")

    if not run:
        # Show first frame preview
        cap = cv2.VideoCapture(tmp_path)
        ret, frame = cap.read()
        cap.release()
        if ret:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            st.image(frame_rgb, caption="First frame preview")
        return

    # ── Detection loop ─────────────────────────────────────────────────────
    detector   = get_detector(model_size, conf_thresh, iou_thresh)
    detector.update_thresholds(conf_thresh, iou_thresh)

    session_id = create_session("video", uploaded.name)

    cap         = cv2.VideoCapture(tmp_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    video_fps   = cap.get(cv2.CAP_PROP_FPS) or 25.0

    # UI placeholders
    progress_bar   = st.progress(0.0, text="Processing video…")
    video_display  = st.empty()
    stats_row      = st.columns(4)
    count_ph       = stats_row[0].empty()
    fps_ph         = stats_row[1].empty()
    det_ph         = stats_row[2].empty()
    track_ph       = stats_row[3].empty()

    stop_btn = st.button("⏹ Stop", key="stop_video")

    frame_num    = 0
    processed    = 0
    detection_buf: list = []
    all_track_ids: set  = set()
    total_det_count     = 0
    t_start             = time.time()
    last_fps            = 0.0

    while cap.isOpened() and not stop_btn:
        ret, frame = cap.read()
        if not ret:
            break

        frame_num += 1
        ts_ms = (frame_num / video_fps) * 1000

        if frame_num % skip_frames != 0:
            continue
        processed += 1

        frame = resize_frame(frame, max_width=960)
        result = detector.process_frame(
            frame, frame_number=frame_num, timestamp_ms=ts_ms, draw=draw_boxes
        )

        last_fps = result.fps

        for det in result.detections:
            if vehicle_filter and det.vehicle_class not in vehicle_filter:
                continue
            all_track_ids.add(det.track_id)
            total_det_count += 1
            detection_buf.append((
                session_id, frame_num, ts_ms,
                det.track_id, det.vehicle_class, det.confidence,
                *det.bbox,
            ))

        # Flush DB every 200 detections
        if len(detection_buf) >= 200:
            bulk_insert_detections(detection_buf)
            detection_buf.clear()

        # Update UI every ~5 processed frames
        if processed % 5 == 0:
            pct = frame_num / total_frames
            progress_bar.progress(min(pct, 1.0), text=f"Processing… {pct:.0%}")
            frame_rgb = cv2.cvtColor(result.frame, cv2.COLOR_BGR2RGB)
            video_display.image(frame_rgb,caption=f"Frame {frame_num}/{total_frames}")
            count_ph.metric("Frame", f"{frame_num:,}")
            fps_ph.metric("Det FPS", f"{last_fps:.1f}")
            det_ph.metric("Detections", f"{total_det_count:,}")
            track_ph.metric("Tracks", f"{len(all_track_ids):,}")

    cap.release()

    # Flush remaining buffer
    if detection_buf:
        bulk_insert_detections(detection_buf)

    elapsed = time.time() - t_start
    effective_fps = processed / elapsed if elapsed > 0 else 0
    close_session(session_id, frame_num, effective_fps)
    progress_bar.progress(1.0, text="✅ Detection complete!")

    # ── Results summary ────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<p class="section-header">📋 Session Summary</p>', unsafe_allow_html=True)
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Frames Processed", f"{processed:,}")
    r2.metric("Total Detections", f"{total_det_count:,}")
    r3.metric("Unique Vehicles",  f"{len(all_track_ids):,}")
    r4.metric("Avg FPS",          f"{effective_fps:.1f}")

    st.success(f"✅ Session saved to database (ID: {session_id}). Head to **Analytics** to explore results!")

    # Cleanup
    try:
        os.unlink(tmp_path)
    except Exception:
        pass
