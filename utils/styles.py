"""
Premium LIGHT automotive dashboard theme — Tesla / Mercedes / BMW inspired.
White cards, soft shadows, blue accent, rounded stat cards with colored icon chips.
"""

import streamlit as st


def apply_global_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

        :root {
            --color-bg: #F4F6FB;
            --color-surface: #FFFFFF;
            --color-sidebar: #FFFFFF;
            --color-border: #E7EAF0;
            --color-accent: #2563EB;
            --color-accent-dark: #1D4ED8;
            --color-accent-soft: #EFF6FF;
            --color-success: #22C55E;
            --color-success-soft: #ECFDF3;
            --color-danger: #EF4444;
            --color-danger-soft: #FEF2F2;
            --color-warning: #F59E0B;
            --color-warning-soft: #FFFBEB;
            --color-purple: #8B5CF6;
            --color-purple-soft: #F5F3FF;
            --color-text: #0F172A;
            --color-text-muted: #64748B;
            --color-text-faint: #94A3B8;
            --shadow-card: 0 1px 2px rgba(15,23,42,0.04), 0 8px 24px rgba(15,23,42,0.06);
            --shadow-card-hover: 0 4px 10px rgba(15,23,42,0.06), 0 16px 36px rgba(37,99,235,0.12);
            --radius-lg: 20px;
            --radius-md: 14px;
            --radius-sm: 10px;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        }

        .stApp {
            background: var(--color-bg);
            color: var(--color-text);
        }

        #MainMenu, footer, header[data-testid="stHeader"] {
            visibility: hidden;
            height: 0;
        }

        .block-container {
            padding-top: 1.2rem !important;
            padding-bottom: 2rem !important;
            max-width: 1440px;
        }

        ::-webkit-scrollbar { width: 10px; height: 10px; }
        ::-webkit-scrollbar-track { background: var(--color-bg); }
        ::-webkit-scrollbar-thumb { background: #C7D2E0; border-radius: 10px; }
        ::-webkit-scrollbar-thumb:hover { background: var(--color-accent); }

        /* ── Sidebar ── */
        section[data-testid="stSidebar"] {
            background: var(--color-sidebar);
            border-right: 1px solid var(--color-border);
        }
        section[data-testid="stSidebar"] > div { padding-top: 0.6rem; }

        .sidebar-brand {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 14px 10px 22px 10px;
            border-bottom: 1px solid var(--color-border);
            margin-bottom: 16px;
            animation: fadeSlideDown 0.6s ease;
        }
        .sidebar-brand-text {
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: 0.4px;
            color: var(--color-accent);
        }
        .sidebar-brand-sub {
            font-size: 0.65rem;
            color: var(--color-text-faint);
            letter-spacing: 1.4px;
            text-transform: uppercase;
            font-weight: 600;
        }

        section[data-testid="stSidebar"] .stRadio > label,
        section[data-testid="stSidebar"] label { color: var(--color-text) !important; }

        section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 2px; }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label {
            background: transparent;
            border-radius: var(--radius-sm);
            padding: 11px 14px !important;
            margin-bottom: 3px;
            transition: all 0.2s ease;
            border: 1px solid transparent;
            font-weight: 600;
            color: var(--color-text-muted);
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
            background: var(--color-accent-soft);
            color: var(--color-accent);
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
            background: linear-gradient(135deg, var(--color-accent), var(--color-accent-dark));
            box-shadow: 0 4px 12px rgba(37,99,235,0.35);
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {
            color: white !important;
            font-weight: 700;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] input { display: none; }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child { display: none; }

        /* ── Sidebar nav buttons ── */
        section[data-testid="stSidebar"] .stButton > button {
            background: transparent;
            color: var(--color-text-muted);
            border: 1px solid transparent;
            border-radius: var(--radius-sm);
            padding: 11px 14px;
            font-size: 0.9rem;
            font-weight: 600;
            width: 100%;
            text-align: left;
            transition: all 0.2s ease;
            box-shadow: none;
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background: var(--color-accent-soft);
            color: var(--color-accent);
            border-color: rgba(37,99,235,0.15);
            transform: none;
            box-shadow: none;
            filter: none;
        }
        section[data-testid="stSidebar"] .stButton > button::after { display: none; }

        /* ── Buttons (main content) ── */
        .stButton > button, .stDownloadButton > button {
            background: linear-gradient(135deg, var(--color-accent) 0%, var(--color-accent-dark) 100%);
            color: white !important;
            border: none;
            border-radius: var(--radius-sm);
            padding: 0.6rem 1.4rem;
            font-weight: 600;
            letter-spacing: 0.2px;
            box-shadow: 0 4px 12px rgba(37,99,235,0.25);
            transition: transform 0.18s ease, box-shadow 0.18s ease, filter 0.18s ease;
            position: relative;
            overflow: hidden;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(37,99,235,0.35);
            filter: brightness(1.05);
        }
        .stButton > button:active, .stDownloadButton > button:active {
            transform: translateY(0px) scale(0.98);
        }
        .stButton > button::after {
            content: "";
            position: absolute;
            top: 50%; left: 50%;
            width: 0; height: 0;
            background: rgba(255,255,255,0.35);
            border-radius: 50%;
            transform: translate(-50%, -50%);
            transition: width 0.4s ease, height 0.4s ease, opacity 0.6s ease;
            opacity: 0;
        }
        .stButton > button:active::after {
            width: 280px; height: 280px; opacity: 1; transition: 0s;
        }
        .stButton > button[kind="secondary"] {
            background: var(--color-surface);
            color: var(--color-text) !important;
            border: 1.5px solid var(--color-border);
            box-shadow: var(--shadow-card);
        }
        .stButton > button[kind="secondary"]:hover {
            border-color: var(--color-accent);
            color: var(--color-accent) !important;
        }

        /* ── Glass Cards ── */
        .glass-card {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: 22px 24px;
            box-shadow: var(--shadow-card);
            transition: transform 0.25s cubic-bezier(.2,.8,.2,1), box-shadow 0.25s ease, border-color 0.25s ease;
            animation: fadeSlideUp 0.5s ease both;
        }
        .glass-card:hover {
            transform: translateY(-3px);
            box-shadow: var(--shadow-card-hover);
            border-color: rgba(37,99,235,0.25);
        }

        /* vd-card alias */
        .vd-card {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: 22px 24px;
            box-shadow: var(--shadow-card);
            margin-bottom: 1rem;
            transition: transform 0.25s cubic-bezier(.2,.8,.2,1), box-shadow 0.25s ease, border-color 0.25s ease;
        }
        .vd-card:hover {
            transform: translateY(-3px);
            box-shadow: var(--shadow-card-hover);
            border-color: rgba(37,99,235,0.25);
        }

        /* ── Stat Cards ── */
        .stat-card {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: 22px 20px;
            box-shadow: var(--shadow-card);
            transition: all 0.25s cubic-bezier(.2,.8,.2,1);
            animation: fadeSlideUp 0.55s ease both;
        }
        .stat-card:hover { transform: translateY(-4px); box-shadow: var(--shadow-card-hover); }
        .stat-card-icon-wrap {
            width: 52px; height: 52px;
            border-radius: 16px;
            display: flex; align-items: center; justify-content: center;
            font-size: 1.5rem;
            margin-bottom: 14px;
        }
        .icon-blue   { background: var(--color-accent-soft); }
        .icon-green  { background: var(--color-success-soft); }
        .icon-orange { background: var(--color-warning-soft); }
        .icon-purple { background: var(--color-purple-soft); }
        .icon-red    { background: var(--color-danger-soft); }
        .stat-card-value {
            font-size: 2rem; font-weight: 800;
            color: var(--color-text); line-height: 1.1; margin: 2px 0 4px 0;
        }
        .stat-card-label {
            font-size: 0.82rem; color: var(--color-text-muted);
            font-weight: 600; text-transform: uppercase;
            letter-spacing: 0.4px; margin-bottom: 10px;
        }
        .stat-card-delta {
            font-size: 0.78rem; font-weight: 700;
            display: inline-flex; align-items: center; gap: 4px;
            padding: 3px 10px; border-radius: 20px;
        }
        .delta-up      { background: var(--color-success-soft); color: var(--color-success); }
        .delta-down    { background: var(--color-danger-soft);  color: var(--color-danger); }
        .delta-neutral { background: #F1F5F9; color: var(--color-text-faint); }

        /* ── Hero Section ── */
        .hero-section {
            border-radius: var(--radius-lg);
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            box-shadow: var(--shadow-card);
            position: relative; overflow: hidden;
            margin-bottom: 28px;
            animation: fadeIn 0.7s ease;
            display: flex; align-items: stretch; min-height: 320px;
        }
        .hero-text-col {
            flex: 1.1; padding: 44px 40px;
            display: flex; flex-direction: column; justify-content: center; z-index: 2;
        }
        .hero-image-col { flex: 1.3; position: relative; overflow: hidden; }
        .hero-image-col img { width: 100%; height: 100%; object-fit: cover; display: block; }
        .hero-title {
            font-size: 2.5rem; font-weight: 900;
            color: var(--color-text); letter-spacing: -0.8px;
            margin-bottom: 4px; line-height: 1.12;
        }
        .hero-title .accent-line { color: var(--color-accent); display: block; }
        .hero-subtitle {
            font-size: 1rem; color: var(--color-text-muted);
            max-width: 480px; margin: 14px 0 24px 0; line-height: 1.55;
        }
        .hero-badge {
            position: absolute; top: 22px; right: 28px;
            display: inline-flex; align-items: center; gap: 8px;
            background: var(--color-success-soft);
            border: 1px solid rgba(34,197,94,0.3);
            color: var(--color-success);
            padding: 6px 14px; border-radius: 30px;
            font-size: 0.78rem; font-weight: 700; z-index: 3;
        }
        .status-dot {
            width: 8px; height: 8px; border-radius: 50%;
            background: var(--color-success);
            box-shadow: 0 0 0 0 rgba(34,197,94,0.6);
            animation: statusPulse 1.8s infinite;
        }

        /* ── Page titles ── */
        .page-title {
            font-size: 1.8rem; font-weight: 800;
            color: var(--color-text); margin-bottom: 0.2rem; letter-spacing: -0.4px;
        }
        .page-subtitle { font-size: 0.9rem; color: var(--color-text-muted); margin-bottom: 1.5rem; }

        /* ── Section title ── */
        .section-title {
            font-size: 1.25rem; font-weight: 800;
            color: var(--color-text); margin: 26px 0 14px 0;
            display: flex; align-items: center; gap: 10px;
        }
        .section-title::before {
            content: ""; width: 4px; height: 20px;
            background: linear-gradient(180deg, var(--color-accent), var(--color-success));
            border-radius: 4px;
        }

        /* section-header alias */
        .section-header {
            font-size: 1rem; font-weight: 700;
            color: var(--color-text); margin: 1.2rem 0 0.6rem;
            padding-bottom: 6px; border-bottom: 2px solid var(--color-border);
        }

        /* ── Badges / Pills ── */
        .badge, .pill {
            display: inline-block;
            padding: 4px 12px; border-radius: 20px;
            font-size: 0.75rem; font-weight: 700; letter-spacing: 0.3px;
        }
        .badge-green,  .pill-success { background: var(--color-success-soft); color: var(--color-success); border: 1px solid rgba(34,197,94,0.2); }
        .badge-blue,   .pill-accent  { background: var(--color-accent-soft);  color: var(--color-accent);  border: 1px solid rgba(37,99,235,0.2); }
        .badge-yellow, .pill-warning { background: var(--color-warning-soft); color: var(--color-warning); border: 1px solid rgba(245,158,11,0.2); }
        .badge-red,    .pill-danger  { background: var(--color-danger-soft);  color: var(--color-danger);  border: 1px solid rgba(239,68,68,0.2); }
        .badge-gray {
            background: #F1F5F9; color: var(--color-text-faint);
            border: 1px solid var(--color-border);
        }

        /* ── Upload zone ── */
        [data-testid="stFileUploaderDropzone"] {
            background: var(--color-accent-soft) !important;
            border: 2px dashed rgba(37,99,235,0.35) !important;
            border-radius: var(--radius-lg) !important;
            transition: all 0.3s ease;
        }
        [data-testid="stFileUploaderDropzone"]:hover {
            border-color: var(--color-accent) !important;
            background: #E3EEFF !important;
        }

        /* ── Tables ── */
        [data-testid="stDataFrame"] {
            border-radius: var(--radius-md);
            overflow: hidden;
            border: 1px solid var(--color-border);
        }

        /* ── Tabs ── */
        .stTabs [data-baseweb="tab-list"] {
            gap: 6px; background: var(--color-surface);
            padding: 6px; border-radius: var(--radius-md);
            border: 1px solid var(--color-border);
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: var(--radius-sm);
            color: var(--color-text-muted);
            font-weight: 600; padding: 8px 18px;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, var(--color-accent), var(--color-accent-dark)) !important;
            color: white !important;
        }

        /* ── Progress bar ── */
        .stProgress > div > div {
            background: linear-gradient(90deg, var(--color-accent), var(--color-success)) !important;
            border-radius: 10px;
        }

        /* ── Metrics ── */
        [data-testid="stMetric"] {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-md);
            padding: 14px 18px;
            box-shadow: var(--shadow-card);
            transition: all 0.25s ease;
        }
        [data-testid="stMetric"]:hover {
            box-shadow: var(--shadow-card-hover);
            border-color: rgba(37,99,235,0.25);
        }
        [data-testid="stMetricLabel"] { color: var(--color-text-muted) !important; }
        [data-testid="stMetricValue"] { color: var(--color-text) !important; font-weight: 800 !important; }

        /* ── Inputs ── */
        .stTextInput input, .stNumberInput input,
        .stSelectbox > div, .stTextArea textarea {
            background: var(--color-surface) !important;
            color: var(--color-text) !important;
            border-radius: var(--radius-sm) !important;
            border: 1px solid var(--color-border) !important;
        }

        /* ── Action cards ── */
        .action-card {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: 22px 22px 20px 22px;
            box-shadow: var(--shadow-card);
            transition: all 0.25s cubic-bezier(.2,.8,.2,1);
            height: 100%;
        }
        .action-card:hover { transform: translateY(-4px); box-shadow: var(--shadow-card-hover); }
        .action-card-icon {
            width: 46px; height: 46px; border-radius: 14px;
            display: flex; align-items: center; justify-content: center;
            font-size: 1.3rem; margin-bottom: 12px;
        }
        .action-card-title { font-size: 1.02rem; font-weight: 700; color: var(--color-text); margin-bottom: 4px; }
        .action-card-desc  { font-size: 0.85rem; color: var(--color-text-muted); line-height: 1.45; margin-bottom: 14px; }

        /* ── Empty state ── */
        .empty-state { text-align: center; padding: 50px 20px; }
        .empty-state-icon-wrap {
            width: 64px; height: 64px; margin: 0 auto 16px auto;
            border-radius: 16px; background: var(--color-accent-soft);
            display: flex; align-items: center; justify-content: center; font-size: 1.8rem;
        }

        /* ── Sidebar status box ── */
        .sidebar-status-box {
            padding: 12px 14px;
            background: var(--color-accent-soft);
            border: 1px solid rgba(37,99,235,0.15);
            border-radius: var(--radius-sm);
            font-size: 0.78rem; color: var(--color-text-muted);
        }

        /* ── Footer strip ── */
        .footer-strip {
            text-align: center; color: var(--color-text-faint);
            font-size: 0.8rem; padding: 30px 0 10px 0;
            border-top: 1px solid var(--color-border); margin-top: 40px;
        }

        /* ── Loading spinner ── */
        .loading-spinner {
            width: 36px; height: 36px;
            border: 3px solid var(--color-accent-soft);
            border-top-color: var(--color-accent);
            border-radius: 50%;
            animation: spin 0.9s linear infinite;
            margin: 0 auto;
        }

        /* ── Live indicator ── */
        .live-indicator {
            display: inline-block; width: 8px; height: 8px;
            background: var(--color-success); border-radius: 50%;
            animation: statusPulse 1.8s infinite;
        }

        /* ── Detection label ── */
        .det-label { font-size: 0.7rem; font-weight: 600; letter-spacing: 0.3px; }

        /* ── Divider ── */
        hr { border: none; border-top: 1px solid var(--color-border); margin: 1.2rem 0; }

        /* ── Animations ── */
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        @keyframes fadeSlideUp {
            from { opacity: 0; transform: translateY(16px); }
            to   { opacity: 1; transform: translateY(0); }
        }
        @keyframes fadeSlideDown {
            from { opacity: 0; transform: translateY(-12px); }
            to   { opacity: 1; transform: translateY(0); }
        }
        @keyframes statusPulse {
            0%   { box-shadow: 0 0 0 0   rgba(34,197,94,0.6); }
            70%  { box-shadow: 0 0 0 8px rgba(34,197,94,0); }
            100% { box-shadow: 0 0 0 0   rgba(34,197,94,0); }
        }
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

        /* ── Responsive ── */
        @media (max-width: 1100px) {
            .hero-title { font-size: 2rem; }
            .hero-section { flex-direction: column; min-height: auto; }
            .hero-image-col { min-height: 220px; }
        }
        @media (max-width: 768px) {
            .hero-title { font-size: 1.6rem; }
            .stat-card-value { font-size: 1.5rem; }
            .block-container { padding-left: 0.8rem !important; padding-right: 0.8rem !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

