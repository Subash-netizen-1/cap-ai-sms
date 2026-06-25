import base64
from pathlib import Path

import streamlit as st

from config import LOGO_PATH, LOGO_SVG_PATH
from ui.theme import get_theme


def _logo_base64(path: Path) -> str | None:
    if not path.exists():
        return None
    mime = "image/png" if path.suffix.lower() == ".png" else "image/svg+xml"
    data = base64.b64encode(path.read_bytes()).decode()
    return f"data:{mime};base64,{data}"


def get_logo_src() -> str:
    for path in (LOGO_PATH, LOGO_SVG_PATH):
        src = _logo_base64(path)
        if src:
            return src
    return ""


def inject_global_css(theme_name: str = "light"):
    t = get_theme(theme_name)
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:ital,wght@1,700&display=swap');

        .stApp {{
            background: {t['bg_gradient']};
            font-family: 'Inter', sans-serif;
        }}

        [data-testid="stSidebar"] {{
            background: {t['sidebar_bg']} !important;
            backdrop-filter: blur(16px);
            border-right: 1px solid {t['card_border']};
        }}

        [data-testid="stSidebar"] .stMarkdown h1, 
        [data-testid="stSidebar"] .stMarkdown h2,
        [data-testid="stSidebar"] .stMarkdown h3 {{
            color: {t['text']} !important;
        }}

        .glass-card {{
            background: {t['card_bg']};
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid {t['card_border']};
            border-radius: 16px;
            padding: 1.25rem 1.5rem;
            box-shadow: {t['shadow']};
            margin-bottom: 1rem;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }}

        .glass-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 12px 40px rgba(26, 58, 107, 0.18);
        }}

        .kpi-card {{
            background: {t['card_bg']};
            backdrop-filter: blur(12px);
            border: 1px solid {t['card_border']};
            border-radius: 16px;
            padding: 1.25rem;
            text-align: center;
            box-shadow: {t['shadow']};
            animation: fadeInUp 0.5s ease forwards;
            opacity: 0;
        }}

        @keyframes fadeInUp {{
            from {{ opacity: 0; transform: translateY(12px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        .kpi-value {{
            font-size: 2rem;
            font-weight: 700;
            color: {t['primary']};
            line-height: 1.2;
        }}

        .kpi-label {{
            font-size: 0.85rem;
            color: {t['text_muted']};
            font-weight: 500;
            margin-top: 0.25rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}

        .kpi-icon {{
            font-size: 1.5rem;
            margin-bottom: 0.5rem;
        }}

        .page-header {{
            display: flex;
            align-items: center;
            gap: 1rem;
            margin-bottom: 1.5rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid {t['card_border']};
        }}

        .page-header h1 {{
            font-size: 1.75rem;
            font-weight: 700;
            color: {t['text']};
            margin: 0;
        }}

        .page-header .subtitle {{
            color: {t['text_muted']};
            font-size: 0.95rem;
            margin: 0;
        }}

        .brand-title {{
            font-family: 'Playfair Display', Georgia, serif;
            font-style: italic;
            font-weight: 700;
            color: {t['primary']};
        }}

        .login-container {{
            max-width: 420px;
            margin: 2rem auto;
            padding: 2.5rem;
            background: {t['card_bg']};
            backdrop-filter: blur(20px);
            border-radius: 24px;
            border: 1px solid {t['card_border']};
            box-shadow: {t['shadow']};
        }}

        .student-profile-card {{
            background: {t['card_bg']};
            border-radius: 20px;
            padding: 1.5rem;
            border: 1px solid {t['card_border']};
            box-shadow: {t['shadow']};
        }}

        .badge {{
            display: inline-block;
            padding: 0.25rem 0.75rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
        }}

        .badge-success {{ background: rgba(16, 185, 129, 0.15); color: {t['success']}; }}
        .badge-warning {{ background: rgba(245, 158, 11, 0.15); color: {t['warning']}; }}
        .badge-danger {{ background: rgba(239, 68, 68, 0.15); color: {t['danger']}; }}
        .badge-info {{ background: rgba(74, 144, 217, 0.15); color: {t['secondary']}; }}

        .risk-high {{ border-left: 4px solid {t['danger']}; }}
        .risk-medium {{ border-left: 4px solid {t['warning']}; }}
        .risk-low {{ border-left: 4px solid {t['success']}; }}

        div[data-testid="stMetric"] {{
            background: {t['card_bg']};
            backdrop-filter: blur(12px);
            border: 1px solid {t['card_border']};
            border-radius: 12px;
            padding: 1rem;
            box-shadow: {t['shadow']};
        }}

        .stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, {t['primary']} 0%, {t['primary_light']} 100%);
            border: none;
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.2s ease;
        }}

        .stButton > button[kind="primary"]:hover {{
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(26, 58, 107, 0.3);
        }}

        @media (max-width: 768px) {{
            .kpi-value {{ font-size: 1.5rem; }}
            .page-header h1 {{ font-size: 1.35rem; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_logo(width: int = 120, centered: bool = False):
    src = get_logo_src()
    align = "center" if centered else "left"
    if src:
        st.markdown(
            f'<div style="text-align:{align};"><img src="{src}" width="{width}" alt="CAP AI Logo"/></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(f'<div style="text-align:{align};" class="brand-title">CAP AI</div>', unsafe_allow_html=True)


def page_header(title: str, subtitle: str = "", show_logo: bool = True):
    logo_html = ""
    if show_logo:
        src = get_logo_src()
        if src:
            logo_html = f'<img src="{src}" width="48" alt="CAP AI" style="border-radius:8px;"/>'
    st.markdown(
        f"""
        <div class="page-header">
            {logo_html}
            <div>
                <h1>{title}</h1>
                {'<p class="subtitle">' + subtitle + '</p>' if subtitle else ''}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str | int | float, icon: str = "📊", delay: int = 0):
    st.markdown(
        f"""
        <div class="kpi-card" style="animation-delay: {delay * 0.08}s;">
            <div class="kpi-icon">{icon}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def glass_container(content_html: str):
    st.markdown(f'<div class="glass-card">{content_html}</div>', unsafe_allow_html=True)


def status_badge(status: str) -> str:
    status_lower = (status or "").lower()
    if status_lower in ("active", "paid", "present", "approved", "published"):
        cls = "badge-success"
    elif status_lower in ("pending", "scheduled", "partial"):
        cls = "badge-warning"
    elif status_lower in ("inactive", "absent", "overdue", "rejected", "failed"):
        cls = "badge-danger"
    else:
        cls = "badge-info"
    return f'<span class="badge {cls}">{status}</span>'


def render_sidebar_nav(role: str):
    from config import ROLE_PERMISSIONS

    nav_items = {
        "dashboard": ("🏠", "Dashboard"),
        "students": ("👨‍🎓", "Students"),
        "admissions": ("📝", "Admissions"),
        "attendance": ("📅", "Attendance"),
        "academics": ("📚", "Academics"),
        "examinations": ("📋", "Examinations"),
        "fees": ("💰", "Fees"),
        "teachers": ("👩‍🏫", "Teachers"),
        "parents": ("👪", "Parents"),
        "communication": ("📢", "Communication"),
        "timetable": ("🗓️", "Timetable"),
        "library": ("📖", "Library"),
        "reports": ("📊", "Reports"),
        "import_export": ("📥", "Import / Export"),
        "ai_insights": ("🤖", "AI Insights"),
        "settings": ("⚙️", "Settings"),
    }

    page_map = {
        "dashboard": "pages/1_Dashboard.py",
        "students": "pages/2_Students.py",
        "admissions": "pages/3_Admissions.py",
        "attendance": "pages/4_Attendance.py",
        "academics": "pages/5_Academics.py",
        "examinations": "pages/6_Examinations.py",
        "fees": "pages/7_Fees.py",
        "teachers": "pages/8_Teachers.py",
        "parents": "pages/9_Parents.py",
        "communication": "pages/10_Communication.py",
        "timetable": "pages/11_Timetable.py",
        "library": "pages/12_Library.py",
        "reports": "pages/13_Reports.py",
        "import_export": "pages/14_Import_Export.py",
        "ai_insights": "pages/15_AI_Insights.py",
        "settings": "pages/16_Settings.py",
    }

    allowed = ROLE_PERMISSIONS.get(role, [])
    render_logo(width=100, centered=True)
    st.markdown('<p style="text-align:center;" class="brand-title">CAP AI</p>', unsafe_allow_html=True)
    st.markdown('<p style="text-align:center;font-size:0.8rem;color:#64748b;">Student Management</p>', unsafe_allow_html=True)
    st.divider()

    for key, (icon, label) in nav_items.items():
        if key in allowed:
            if st.sidebar.button(f"{icon}  {label}", key=f"nav_{key}", use_container_width=True):
                st.switch_page(page_map[key])
