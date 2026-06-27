"""
Settings page.
"""

import streamlit as st
from utils.database import clear_all_data, get_summary_stats, DB_PATH


def render():
    st.markdown('<p class="page-title">⚙️ Settings</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-subtitle">Configure detection models, thresholds and database settings</p>', unsafe_allow_html=True)

    # ── Model settings ─────────────────────────────────────────────────────
    st.markdown('<p class="section-header">🤖 Model Configuration</p>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="vd-card">
            <p style="color:#334155;font-weight:500;margin:0 0 8px;">YOLOv8 Model Sizes</p>
            <table style="width:100%;border-collapse:collapse;font-size:0.85rem;color:#475569;">
                <thead>
                    <tr style="background:#f8fafc;border-bottom:1px solid #e2e8f0;">
                        <th style="padding:8px 12px;text-align:left;">Model</th>
                        <th style="padding:8px 12px;text-align:left;">Parameters</th>
                        <th style="padding:8px 12px;text-align:left;">Speed</th>
                        <th style="padding:8px 12px;text-align:left;">Accuracy</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td style="padding:8px 12px;">yolov8n (nano)</td><td>3.2M</td><td>⚡⚡⚡</td><td>⭐⭐</td></tr>
                    <tr><td style="padding:8px 12px;">yolov8s (small)</td><td>11.2M</td><td>⚡⚡</td><td>⭐⭐⭐</td></tr>
                    <tr><td style="padding:8px 12px;">yolov8m (medium)</td><td>25.9M</td><td>⚡</td><td>⭐⭐⭐⭐</td></tr>
                    <tr><td style="padding:8px 12px;">yolov8l (large)</td><td>43.7M</td><td>🐢</td><td>⭐⭐⭐⭐⭐</td></tr>
                </tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Tracker info ────────────────────────────────────────────────────────
    st.markdown('<p class="section-header">🔁 Tracker (ByteTrack)</p>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="vd-card">
            <p style="color:#475569;font-size:0.85rem;line-height:1.7;margin:0;">
                <strong>ByteTrack</strong> is a multi-object tracker that associates every detection box,
                not just high-confidence ones. This prevents ID switches caused by temporary
                occlusions. It is used automatically by <code>model.track(persist=True)</code>
                in the YOLOv8 API when <code>ultralytics ≥ 8.0</code> is installed.<br><br>
                ByteTrack configuration can be tuned via a YAML file; the defaults
                (track_high_thresh=0.5, track_low_thresh=0.1, new_track_thresh=0.6,
                track_buffer=30) work well for traffic scenes.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Database ───────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<p class="section-header">🗄️ Database</p>', unsafe_allow_html=True)

    stats = get_summary_stats()
    d1, d2, d3 = st.columns(3)
    d1.metric("Total Detections", f"{stats.get('total_detections', 0):,}")
    d2.metric("Unique Tracks",    f"{stats.get('unique_vehicles', 0):,}")
    d3.metric("Sessions",         f"{stats.get('sessions', 0):,}")

    st.markdown(f"**Database path:** `{DB_PATH}`")
    st.markdown("---")

    st.markdown("### 🗑️ Clear Data")
    st.warning(
        "⚠️ **Danger zone** — Deleting data is irreversible. "
        "All detection records and sessions will be permanently removed."
    )

    confirm = st.checkbox("I understand this action cannot be undone")
    if confirm:
        if st.button("🗑️ Clear All Detection Data", type="primary"):
            clear_all_data()
            st.success("✅ All data cleared successfully.")
            st.rerun()

    # ── Dependencies ───────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<p class="section-header">📦 Dependency Status</p>', unsafe_allow_html=True)

    deps = {
        "streamlit":    "streamlit",
        "opencv-python":"cv2",
        "ultralytics":  "ultralytics",
        "numpy":        "numpy",
        "plotly":       "plotly",
        "pandas":       "pandas",
    }

    for pkg, module in deps.items():
        try:
            mod = __import__(module)
            ver = getattr(mod, "__version__", "?")
            st.markdown(
                f'<span class="badge badge-green">✓</span> &nbsp; <strong>{pkg}</strong> &nbsp; '
                f'<span style="color:#94a3b8;font-size:0.8rem;">{ver}</span>',
                unsafe_allow_html=True,
            )
        except ImportError:
            st.markdown(
                f'<span class="badge badge-red">✗</span> &nbsp; <strong>{pkg}</strong> &nbsp; '
                f'<span style="color:#94a3b8;font-size:0.8rem;">not installed</span>',
                unsafe_allow_html=True,
            )
