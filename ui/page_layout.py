import streamlit as st

from auth.auth import init_session_state, logout_user, require_auth, has_permission
from config import APP_TITLE
from database.models import init_db
from ui.components import inject_global_css, render_sidebar_nav


def setup_page(title: str, module: str, icon: str = "📄"):
    st.set_page_config(page_title=f"{title} | {APP_TITLE}", page_icon=icon, layout="wide")
    init_session_state()
    init_db()
    require_auth()

    if not has_permission(module):
        st.error("You do not have permission to access this module.")
        st.stop()

    theme = st.session_state.get("theme", "light")
    inject_global_css(theme)

    user = st.session_state.user
    with st.sidebar:
        render_sidebar_nav(user["role"])
        st.divider()
        st.markdown(f"**{user['full_name']}**")
        st.caption(f"Role: {user['role']}")
        if st.toggle("🌙 Dark Mode", value=(theme == "dark"), key=f"theme_{module}"):
            st.session_state.theme = "dark"
        else:
            st.session_state.theme = "light"
        if st.button("🚪 Logout", use_container_width=True, key=f"logout_{module}"):
            logout_user()
            st.switch_page("pages/0_Login.py")

    return user, theme
