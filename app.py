import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from auth.auth import init_session_state, logout_user
from config import APP_TITLE
from database.models import get_session, init_db
from ui.components import inject_global_css, render_sidebar_nav
from utils.seed_data import seed_database

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
init_db()

if "db_seeded" not in st.session_state:
    session = get_session()
    try:
        seed_database(session)
    finally:
        session.close()
    st.session_state.db_seeded = True

theme = st.session_state.get("theme", "light")
inject_global_css(theme)

if st.session_state.get("authenticated"):
    user = st.session_state.user
    with st.sidebar:
        render_sidebar_nav(user["role"])
        st.divider()
        st.markdown(f"**{user['full_name']}**")
        st.caption(f"Role: {user['role']}")
        theme_choice = st.toggle("🌙 Dark Mode", value=(theme == "dark"), key="theme_toggle_main")
        if theme_choice != (theme == "dark"):
            st.session_state.theme = "dark" if theme_choice else "light"
            st.rerun()
        if st.button("🚪 Logout", use_container_width=True):
            logout_user()
            st.switch_page("pages/0_Login.py")
    st.switch_page("pages/1_Dashboard.py")
else:
    st.switch_page("pages/0_Login.py")
