"""
Home / Dashboard page.
"""

import streamlit as st
from utils.database import get_summary_stats, get_class_distribution, get_recent_sessions
from utils.helpers import format_duration


def render():
    st.markdown('<p class="page-title">🚗 Vehicle Detection Dashboard</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-subtitle">Real-time vehicle detection powered by YOLOv8 + ByteTrack</p>', unsafe_allow_html=True)

    # ── Summary metrics ───────────────────────────────────────────────────
    stats = get_summary_stats()
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("🎯 Total Detections", f"{stats.get('total_detections', 0):,}")
    with col2:
        st.metric("🚙 Unique Vehicles", f"{stats.get('unique_vehicles', 0):,}")
    with col3:
        st.metric("📹 Sessions Run", f"{stats.get('sessions', 0):,}")
    with col4:
        dist = get_class_distribution()
        top_class = dist[0]["vehicle_class"] if dist else "—"
        st.metric("🏆 Top Vehicle", top_class)

    st.markdown("---")

    # ── Quick actions ─────────────────────────────────────────────────────
    st.markdown('<p class="section-header">⚡ Quick Actions</p>', unsafe_allow_html=True)
    qa1, qa2, qa3 = st.columns(3)

    with qa1:
        st.markdown(
            """
            <div class="vd-card" style="text-align:center;cursor:pointer;">
                <div style="font-size:2.5rem;">📹</div>
                <div style="font-weight:600;color:#1e293b;margin-top:8px;">Video Detection</div>
                <div style="color:#64748b;font-size:0.85rem;margin-top:4px;">Upload & analyse a video file</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Video Detection →", key="home_go_video"):
            st.session_state.current_page = "Video"
            st.rerun()

    with qa2:
        st.markdown(
            """
            <div class="vd-card" style="text-align:center;cursor:pointer;">
                <div style="font-size:2.5rem;">📷</div>
                <div style="font-weight:600;color:#1e293b;margin-top:8px;">Live Camera</div>
                <div style="color:#64748b;font-size:0.85rem;margin-top:4px;">Real-time webcam detection</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Live Camera →", key="home_go_camera"):
            st.session_state.current_page = "Camera"
            st.rerun()

    with qa3:
        st.markdown(
            """
            <div class="vd-card" style="text-align:center;cursor:pointer;">
                <div style="font-size:2.5rem;">📊</div>
                <div style="font-weight:600;color:#1e293b;margin-top:8px;">Analytics</div>
                <div style="color:#64748b;font-size:0.85rem;margin-top:4px;">Charts, trends & insights</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Analytics →", key="home_go_analytics"):
            st.session_state.current_page = "Analytics"
            st.rerun()

    st.markdown("---")

    # ── Class distribution + recent sessions ─────────────────────────────
    left, right = st.columns([1, 1])

    with left:
        st.markdown('<p class="section-header">🚦 Vehicle Type Distribution</p>', unsafe_allow_html=True)
        dist = get_class_distribution()
        if dist:
            total = sum(d["count"] for d in dist)
            for item in dist:
                pct = item["count"] / total * 100 if total else 0
                bar_w = max(4, int(pct))
                cls_colors = {
                    "Car": "#22c55e", "Motorcycle": "#f59e0b",
                    "Bus": "#3b82f6", "Truck": "#ef4444", "Bicycle": "#06b6d4",
                }
                color = cls_colors.get(item["vehicle_class"], "#94a3b8")
                st.markdown(
                    f"""
                    <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
                        <div style="width:90px;font-size:0.82rem;color:#334155;font-weight:500;">
                            {item['vehicle_class']}
                        </div>
                        <div style="flex:1;background:#f1f5f9;border-radius:99px;height:8px;overflow:hidden;">
                            <div style="width:{bar_w}%;background:{color};height:100%;border-radius:99px;"></div>
                        </div>
                        <div style="width:60px;text-align:right;font-size:0.82rem;color:#475569;">
                            {item['count']:,} ({pct:.0f}%)
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No detections recorded yet. Start a detection session to populate this chart.")

    with right:
        st.markdown('<p class="section-header">🕐 Recent Sessions</p>', unsafe_allow_html=True)
        sessions = get_recent_sessions(5)
        if sessions:
            for s in sessions:
                source_icon = "📹" if s["source_type"] == "video" else "📷"
                name = s["source_name"] or "Unnamed"
                frames = s["total_frames"] or 0
                fps = s["fps"] or 0
                st.markdown(
                    f"""
                    <div class="vd-card" style="padding:0.8rem 1rem;margin-bottom:0.5rem;">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <div>
                                <span style="font-size:1rem;">{source_icon}</span>
                                <span style="font-weight:600;color:#1e293b;margin-left:6px;">{name[:30]}</span>
                            </div>
                            <span class="badge badge-gray">{s['source_type']}</span>
                        </div>
                        <div style="color:#64748b;font-size:0.78rem;margin-top:4px;">
                            {frames:,} frames · {fps:.1f} FPS · {s['started_at'][:16]}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No sessions yet. Run a detection to see history here.")

    # ── Feature highlights ────────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<p class="section-header">✨ System Features</p>', unsafe_allow_html=True)
    f1, f2, f3, f4 = st.columns(4)
    features = [
        ("⚡", "YOLOv8", "State-of-the-art object detection"),
        ("🔁", "ByteTrack", "Multi-object tracking across frames"),
        ("🗄️", "SQLite", "Persistent detection history"),
        ("📊", "Analytics", "Charts, trends & export"),
    ]
    for col, (icon, title, desc) in zip([f1, f2, f3, f4], features):
        with col:
            st.markdown(
                f"""
                <div class="vd-card" style="text-align:center;">
                    <div style="font-size:1.8rem;">{icon}</div>
                    <div style="font-weight:600;color:#1e293b;margin-top:6px;">{title}</div>
                    <div style="color:#64748b;font-size:0.8rem;margin-top:2px;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
