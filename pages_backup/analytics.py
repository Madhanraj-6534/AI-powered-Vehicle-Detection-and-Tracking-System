"""
Analytics page – interactive charts and statistics.
"""

from __future__ import annotations

import io
import csv

import streamlit as st

from utils.database import (
    get_summary_stats,
    get_class_distribution,
    get_hourly_trend,
    get_recent_sessions,
    get_confidence_distribution,
    get_connection,
)


def render():
    st.markdown('<p class="page-title">📊 Analytics</p>', unsafe_allow_html=True)
    st.markdown('<p class="page-subtitle">Insights from your vehicle detection sessions</p>', unsafe_allow_html=True)

    # ── Top-level metrics ──────────────────────────────────────────────────
    stats = get_summary_stats()
    m1, m2, m3 = st.columns(3)
    m1.metric("🎯 Total Detections", f"{stats.get('total_detections', 0):,}")
    m2.metric("🚙 Unique Vehicles",  f"{stats.get('unique_vehicles', 0):,}")
    m3.metric("📹 Sessions",         f"{stats.get('sessions', 0):,}")

    st.markdown("---")

    # ── Check if we have data ──────────────────────────────────────────────
    total = stats.get("total_detections", 0)
    if total == 0:
        st.info(
            "📭 No detection data yet. "
            "Run a Video Detection or Live Camera session first, then come back here."
        )
        return

    # Try to import plotly; fall back to st.bar_chart
    try:
        import plotly.express as px
        import plotly.graph_objects as go
        HAS_PLOTLY = True
    except ImportError:
        HAS_PLOTLY = False

    # ── Vehicle class distribution ─────────────────────────────────────────
    dist = get_class_distribution()

    st.markdown('<p class="section-header">🚦 Vehicle Type Distribution</p>', unsafe_allow_html=True)

    if HAS_PLOTLY and dist:
        labels = [d["vehicle_class"] for d in dist]
        values = [d["count"] for d in dist]
        color_map = {
            "Car": "#22c55e", "Motorcycle": "#f59e0b",
            "Bus": "#3b82f6", "Truck": "#ef4444", "Bicycle": "#06b6d4",
        }
        colors = [color_map.get(l, "#94a3b8") for l in labels]

        col_pie, col_bar = st.columns(2)
        with col_pie:
            fig = go.Figure(data=[go.Pie(
                labels=labels, values=values,
                hole=0.45,
                marker_colors=colors,
                textinfo="label+percent",
            )])
            fig.update_layout(
                showlegend=False,
                margin=dict(l=20, r=20, t=30, b=20),
                height=300,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#334155"),
            )
        
        with col_bar:
            fig2 = go.Figure(go.Bar(
                x=labels, y=values,
                marker_color=colors,
                text=values,
                textposition="outside",
            ))
            fig2.update_layout(
                xaxis_title="Vehicle Type", yaxis_title="Count",
                margin=dict(l=20, r=20, t=30, b=20),
                height=300,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#334155"),
                yaxis=dict(gridcolor="#f1f5f9"),
            )
    elif dist:
        data = {d["vehicle_class"]: d["count"] for d in dist}
        st.bar_chart(data)

    # ── Hourly trend ───────────────────────────────────────────────────────
    st.markdown('<p class="section-header">📈 Detection Trend (Last 24 Hours)</p>', unsafe_allow_html=True)
    trend = get_hourly_trend(last_hours=24)

    if trend and HAS_PLOTLY:
        import pandas as pd

        df = pd.DataFrame(trend)
        if not df.empty:
            pivot = df.pivot_table(index="hour_bucket", columns="vehicle_class", values="count", fill_value=0)
            pivot = pivot.reset_index()

            fig3 = go.Figure()
            color_map2 = {
                "Car": "#22c55e", "Motorcycle": "#f59e0b",
                "Bus": "#3b82f6", "Truck": "#ef4444", "Bicycle": "#06b6d4",
            }
            for col in pivot.columns:
                if col == "hour_bucket":
                    continue
                fig3.add_trace(go.Scatter(
                    x=pivot["hour_bucket"], y=pivot[col],
                    mode="lines+markers", name=col,
                    line=dict(color=color_map2.get(col, "#94a3b8"), width=2),
                    fill="tozeroy",
                    fillcolor=color_map2.get(col, "#94a3b8") + "22",
                ))
            fig3.update_layout(
                xaxis_title="Hour", yaxis_title="Detections",
                height=300,
                margin=dict(l=20, r=20, t=30, b=20),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#334155"),
                yaxis=dict(gridcolor="#f1f5f9"),
                legend=dict(orientation="h", yanchor="bottom", y=1.02),
            )
    elif trend:
        st.info("Install plotly for interactive trend charts: `pip install plotly`")

    # ── Confidence distribution ────────────────────────────────────────────
    st.markdown('<p class="section-header">🎯 Confidence Score Distribution</p>', unsafe_allow_html=True)
    conf_data = get_confidence_distribution()
    if conf_data and HAS_PLOTLY:
        buckets = [str(d["bucket"]) for d in conf_data]
        counts  = [d["count"] for d in conf_data]
        fig4 = go.Figure(go.Bar(x=buckets, y=counts, marker_color="#3b82f6"))
        fig4.update_layout(
            xaxis_title="Confidence", yaxis_title="Count",
            height=260,
            margin=dict(l=20, r=20, t=20, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#334155"),
            yaxis=dict(gridcolor="#f1f5f9"),
        )
    elif conf_data:
        data = {d["bucket"]: d["count"] for d in conf_data}
        st.bar_chart(data)

    # ── Recent sessions table ──────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<p class="section-header">🕐 Recent Detection Sessions</p>', unsafe_allow_html=True)
    sessions = get_recent_sessions(20)
    if sessions:
        try:
            import pandas as pd

            df_s = pd.DataFrame(sessions)
            df_s = df_s.rename(columns={
                "id": "ID", "source_type": "Type", "source_name": "Source",
                "started_at": "Started", "ended_at": "Ended",
                "total_frames": "Frames", "fps": "FPS",
            })
            df_s["Started"] = df_s["Started"].str[:16]
            df_s["Ended"]   = df_s["Ended"].fillna("—").str[:16]
            df_s["FPS"]     = df_s["FPS"].map(lambda x: f"{x:.1f}" if x else "—")
        except ImportError:
            for s in sessions:
                st.write(s)

    # ── Export ─────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<p class="section-header">📥 Export Data</p>', unsafe_allow_html=True)

    exp1, exp2 = st.columns(2)

    with exp1:
        if st.button("📊 Export Detections (CSV)"):
            conn = get_connection()
            rows = conn.execute(
                """SELECT d.id, s.source_type, s.source_name,
                          d.frame_number, d.timestamp_ms, d.track_id,
                          d.vehicle_class, d.confidence,
                          d.bbox_x1, d.bbox_y1, d.bbox_x2, d.bbox_y2,
                          d.created_at
                   FROM detections d
                   JOIN detection_sessions s ON s.id = d.session_id
                   ORDER BY d.id DESC LIMIT 10000"""
            ).fetchall()
            conn.close()

            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow([
                "id","source_type","source_name","frame","timestamp_ms",
                "track_id","vehicle_class","confidence",
                "x1","y1","x2","y2","created_at"
            ])
            writer.writerows([list(r) for r in rows])
            st.download_button(
                "⬇️ Download detections.csv",
                buf.getvalue().encode(),
                "detections.csv",
                "text/csv",
            )

    with exp2:
        if st.button("📋 Export Sessions (CSV)"):
            conn = get_connection()
            rows = conn.execute(
                "SELECT * FROM detection_sessions ORDER BY id DESC"
            ).fetchall()
            conn.close()

            buf2 = io.StringIO()
            writer2 = csv.writer(buf2)
            writer2.writerow(["id","source_type","source_name","started_at","ended_at","total_frames","fps"])
            writer2.writerows([list(r) for r in rows])
            st.download_button(
                "⬇️ Download sessions.csv",
                buf2.getvalue().encode(),
                "sessions.csv",
                "text/csv",
            )
