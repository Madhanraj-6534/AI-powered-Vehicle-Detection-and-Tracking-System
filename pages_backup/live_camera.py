"""
Live Camera detection page – real-time detection from webcam.
"""

from __future__ import annotations

import time

import cv2
import streamlit as st

from utils.database import create_session, close_session, insert_detection
from utils.detector import VehicleDetector
from utils.helpers import resize_frame


@st.cache_resource
def get_camera_detector(model_size: str, conf: float, iou: float) -> VehicleDetector:
    return VehicleDetector(model_size=model_size, conf_threshold=conf, iou_threshold=iou)


def render():
    st.markdown('<p class="page-title">📷 Live Camera Detection</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-subtitle">Real-time vehicle detection from your webcam using YOLOv8 + ByteTrack</p>', unsafe_allow_html=True)

    # ── Sidebar controls ───────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("### ⚙️ Camera Settings")
        camera_index = st.number_input("Camera index", min_value=0, max_value=10, value=0, step=1)
        model_size   = st.selectbox("Model", ["yolov8n", "yolov8s", "yolov8m"], index=0, key="cam_model")
        conf_thresh  = st.slider("Confidence threshold", 0.1, 0.95, 0.40, 0.05, key="cam_conf")
        iou_thresh   = st.slider("IoU threshold", 0.1, 0.95, 0.45, 0.05, key="cam_iou")
        max_duration = st.slider("Max session (min)", 1, 30, 5)
        draw_boxes   = st.checkbox("Draw bounding boxes", value=True, key="cam_draw")
        st.markdown("---")
        vehicle_filter = st.multiselect(
            "Vehicle filter (empty = all)",
            ["Car", "Motorcycle", "Bus", "Truck", "Bicycle"],
            default=[],
            key="cam_filter",
        )

    # ── Controls ───────────────────────────────────────────────────────────
    col_start, col_stop, col_spacer = st.columns([1, 1, 4])
    start_btn = col_start.button("▶️  Start Camera", type="primary")
    stop_btn  = col_stop.button("⏹  Stop")

    # ── State management ───────────────────────────────────────────────────
    if "cam_running" not in st.session_state:
        st.session_state.cam_running = False
    if "cam_session_id" not in st.session_state:
        st.session_state.cam_session_id = None

    if start_btn:
        st.session_state.cam_running    = True
        st.session_state.cam_session_id = create_session("camera", f"Camera {camera_index}")

    if stop_btn:
        st.session_state.cam_running = False

    if not st.session_state.cam_running:
        # Idle state
        st.markdown(
            """
            <div class="vd-card" style="text-align:center;padding:3rem;">
                <div style="font-size:3rem;">📷</div>
                <div style="font-size:1.1rem;font-weight:600;color:#334155;margin-top:12px;">Camera is off</div>
                <div style="color:#94a3b8;margin-top:6px;">Click <strong>Start Camera</strong> to begin live detection</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Show last session summary if available
        if st.session_state.get("cam_last_summary"):
            s = st.session_state.cam_last_summary
            st.markdown("---")
            st.markdown('<p class="section-header">📋 Last Session Summary</p>', unsafe_allow_html=True)
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Frames",       f"{s['frames']:,}")
            c2.metric("Detections",   f"{s['dets']:,}")
            c3.metric("Unique Tracks",f"{s['tracks']:,}")
            c4.metric("Avg FPS",      f"{s['fps']:.1f}")
        return

    # ── Live detection loop ────────────────────────────────────────────────
    detector   = get_camera_detector(model_size, conf_thresh, iou_thresh)
    detector.update_thresholds(conf_thresh, iou_thresh)

    cap = cv2.VideoCapture(int(camera_index))
    if not cap.isOpened():
        st.error(
            f"❌ Cannot open camera index {camera_index}. "
            "Try a different index or check your camera connection."
        )
        st.session_state.cam_running = False
        return

    # UI placeholders
    cam_display = st.empty()
    status_cols = st.columns(5)
    fps_ph      = status_cols[0].empty()
    det_ph      = status_cols[1].empty()
    track_ph    = status_cols[2].empty()
    frame_ph    = status_cols[3].empty()
    time_ph     = status_cols[4].empty()

    # Live stats sidebar
    st.markdown("---")
    live_dist_ph = st.empty()

    session_id   = st.session_state.cam_session_id
    start_time   = time.time()
    max_secs     = max_duration * 60
    frame_num    = 0
    total_dets   = 0
    all_tracks: set = set()
    live_class_counts: dict = {}

    while st.session_state.cam_running:
        ret, frame = cap.read()
        if not ret:
            st.warning("⚠️ Could not read frame from camera.")
            break

        elapsed = time.time() - start_time
        if elapsed > max_secs:
            st.info(f"⏱️ Max session duration ({max_duration} min) reached. Stopping.")
            break

        frame_num  += 1
        ts_ms       = elapsed * 1000

        frame  = resize_frame(frame, max_width=960)
        result = detector.process_frame(
            frame, frame_number=frame_num, timestamp_ms=ts_ms, draw=draw_boxes
        )

        for det in result.detections:
            if vehicle_filter and det.vehicle_class not in vehicle_filter:
                continue
            all_tracks.add(det.track_id)
            total_dets += 1
            live_class_counts[det.vehicle_class] = live_class_counts.get(det.vehicle_class, 0) + 1
            insert_detection(
                session_id, frame_num, ts_ms,
                det.track_id, det.vehicle_class, det.confidence, det.bbox
            )

        # Update display
        frame_rgb = cv2.cvtColor(result.frame, cv2.COLOR_BGR2RGB)
        cam_display.image(frame_rgb,caption="Live Camera Feed")

        fps_ph.metric("FPS",        f"{result.fps:.1f}")
        det_ph.metric("Detections", f"{total_dets:,}")
        track_ph.metric("Tracks",   f"{len(all_tracks):,}")
        frame_ph.metric("Frame",    f"{frame_num:,}")
        time_ph.metric("Elapsed",   f"{int(elapsed)}s")

        # Live distribution
        if live_class_counts:
            rows = "".join(
                f"<tr><td style='padding:3px 10px;'>{cls}</td>"
                f"<td style='padding:3px 10px;font-weight:600;color:#1e293b;'>{cnt:,}</td></tr>"
                for cls, cnt in sorted(live_class_counts.items(), key=lambda x: -x[1])
            )
            live_dist_ph.markdown(
                f"""
                <div class="vd-card">
                    <div class="section-header">🚦 Live Vehicle Counts</div>
                    <table style="width:100%;font-size:0.85rem;color:#475569;">
                        <thead><tr>
                            <th style="padding:3px 10px;text-align:left;">Class</th>
                            <th style="padding:3px 10px;text-align:left;">Count</th>
                        </tr></thead>
                        <tbody>{rows}</tbody>
                    </table>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Check stop button state (Streamlit limitation: rerun needed)
        # We rely on st.session_state.cam_running being set by stop button
        # Small sleep to prevent 100% CPU
        time.sleep(0.02)

    # ── Cleanup ────────────────────────────────────────────────────────────
    cap.release()
    elapsed  = time.time() - start_time
    eff_fps  = frame_num / elapsed if elapsed > 0 else 0
    close_session(session_id, frame_num, eff_fps)

    st.session_state.cam_running = False
    st.session_state.cam_last_summary = {
        "frames": frame_num, "dets": total_dets,
        "tracks": len(all_tracks), "fps": eff_fps,
    }

    cam_display.empty()
    st.success(f"✅ Camera session ended. {total_dets:,} detections saved (Session ID: {session_id}).")
    st.rerun()
