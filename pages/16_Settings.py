import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
from ui.page_layout import setup_page
from ui.components import page_header, render_logo
from auth.auth import create_user, hash_password
from database.models import User, get_session
from config import ROLES

user, theme = setup_page("Settings", "settings", "⚙️")
page_header("System Settings", "User management and system configuration")

tab1, tab2, tab3 = st.tabs(["👥 User Management", "🔧 System Config", "🏫 Branding"])

with tab1:
    st.markdown("**Create New User**")
    with st.form("create_user"):
        c1, c2 = st.columns(2)
        with c1:
            username = st.text_input("Username")
            email = st.text_input("Email")
            full_name = st.text_input("Full Name")
        with c2:
            password = st.text_input("Password", type="password")
            role = st.selectbox("Role", ROLES)
        if st.form_submit_button("Create User"):
            session = get_session()
            try:
                existing = session.query(User).filter(
                    (User.username == username) | (User.email == email)
                ).first()
                if existing:
                    st.error("Username or email already exists.")
                else:
                    create_user(session, username, email, password, role, full_name)
                    st.success(f"User {username} created with role {role}.")
            finally:
                session.close()

    session = get_session()
    try:
        users = session.query(User).all()
        import pandas as pd
        st.dataframe(pd.DataFrame([{
            "Username": u.username, "Name": u.full_name,
            "Email": u.email, "Role": u.role,
            "Active": "Yes" if u.is_active else "No",
        } for u in users]), use_container_width=True, hide_index=True)
    finally:
        session.close()

with tab2:
    st.markdown("**Database Configuration**")
    st.code("""
# .env file settings
DB_TYPE=sqlite          # or postgresql, mysql
DATABASE_URL=sqlite:///data/cap_ai_sms.db

# PostgreSQL
DATABASE_URL=postgresql://user:pass@localhost:5432/cap_ai_sms

# MySQL
DATABASE_URL=mysql+pymysql://user:pass@localhost:3306/cap_ai_sms
    """)
    st.markdown("**Email (SMTP) Configuration**")
    smtp_host = st.text_input("SMTP Host", "smtp.gmail.com")
    smtp_port = st.number_input("SMTP Port", value=587)
    smtp_user = st.text_input("SMTP Username")
    st.markdown("**SMS Gateway**")
    sms_provider = st.selectbox("Provider", ["Twilio", "AWS SNS", "Custom API"])
    st.info("Save integration credentials in your .env file for production use.")

with tab3:
    render_logo(width=160, centered=True)
    st.markdown("**CAP AI Branding**")
    st.markdown("Place your institution logo at `assets/logo.png` for use across login, sidebar, dashboard, and PDF exports.")
    logo_upload = st.file_uploader("Upload Logo (PNG recommended)", type=["png", "jpg", "svg"])
    if logo_upload and st.button("Save Logo"):
        logo_path = ROOT / "assets" / f"logo{Path(logo_upload.name).suffix}"
        with open(logo_path, "wb") as f:
            f.write(logo_upload.getbuffer())
        st.success("Logo updated! Refresh the page to see changes.")
