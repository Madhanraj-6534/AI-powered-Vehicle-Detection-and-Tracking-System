"""
Vehicle Detection System - Main Application
YOLOv8 + ByteTrack + OpenCV + Streamlit
"""

import streamlit as st
from utils.database import init_database
from utils.styles import apply_global_styles

# ── Page configuration ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Vehicle Detection System",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_global_styles()
init_database()

# ── Sidebar navigation ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-logo">
            <span class="logo-icon">🚗</span>
            <span class="logo-text">VehicleAI</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")

    pages = {
        "🏠  Dashboard": "Home",
        "📹  Video Detection": "Video",
        "📷  Live Camera": "Camera",
        "📊  Analytics": "Analytics",
        "⚙️  Settings": "Settings",
    }

    if "current_page" not in st.session_state:
        st.session_state.current_page = "Home"

    for label, page_key in pages.items():
        is_active = st.session_state.current_page == page_key
        btn_class = "nav-btn-active" if is_active else "nav-btn"
        if st.button(label, key=f"nav_{page_key}"):
            st.session_state.current_page = page_key
            st.rerun()

    st.markdown("---")
    st.markdown(
        "<p style='color:#94a3b8;font-size:0.75rem;text-align:center;'>v1.0.0 · YOLOv8 + ByteTrack</p>",
        unsafe_allow_html=True,
    )

# ── Page routing ─────────────────────────────────────────────────────────────
page = st.session_state.current_page

if page == "Home":
    from pages_backup import home
    home.render()
elif page == "Video":
    from pages_backup import video_detection
    video_detection.render()
elif page == "Camera":
    from pages_backup import live_camera
    live_camera.render()
elif page == "Analytics":
    from pages_backup import analytics
    analytics.render()
elif page == "Settings":
    from pages_backup import settings
    settings.render()
