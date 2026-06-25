import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from auth.auth import authenticate, init_session_state, login_user
from config import APP_TITLE
from database.models import init_db
from ui.components import inject_global_css, render_logo

st.set_page_config(page_title=f"Login | {APP_TITLE}", page_icon="🎓", layout="centered", initial_sidebar_state="collapsed")

init_session_state()
init_db()

if st.session_state.get("authenticated"):
    st.switch_page("pages/1_Dashboard.py")

theme = st.session_state.get("theme", "light")
inject_global_css(theme)

st.markdown(
    """
    <div style="text-align:center; padding: 2rem 0 1rem;">
    """,
    unsafe_allow_html=True,
)
render_logo(width=140, centered=True)
st.markdown(
    """
    <h2 style="text-align:center;" class="brand-title">CAP AI</h2>
    <p style="text-align:center; color:#64748b; margin-bottom:2rem;">Student Management System</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    with st.form("login_form"):
        st.markdown("### Sign In")
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        submitted = st.form_submit_button("Login", type="primary", use_container_width=True)

        if submitted:
            if not username or not password:
                st.error("Please enter username and password.")
            else:
                user = authenticate(username, password)
                if user:
                    login_user(user)
                    st.success(f"Welcome, {user.full_name}!")
                    st.switch_page("pages/1_Dashboard.py")
                else:
                    st.error("Invalid credentials. Please try again.")

    st.markdown("---")
    st.caption("Demo Accounts")
    demo_accounts = [
        ("Administrator", "admin / admin123"),
        ("Teacher", "teacher1 / teacher123"),
        ("Student", "student1 / student123"),
        ("Parent", "parent1 / parent123"),
    ]
    for role, creds in demo_accounts:
        st.markdown(f"**{role}:** `{creds}`")

    theme_toggle = st.toggle("🌙 Dark Mode", value=(theme == "dark"))
    if theme_toggle != (theme == "dark"):
        st.session_state.theme = "dark" if theme_toggle else "light"
        st.rerun()
