import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from auth.auth import init_session_state, logout_user, require_auth
from config import APP_TITLE
from database.models import get_session, init_db
from ui.components import inject_global_css, kpi_card, page_header, render_sidebar_nav
from utils.analytics import (
    get_attendance_analytics, get_class_distribution, get_dashboard_kpis,
    get_enrollment_trends, get_fee_collection_trends, get_performance_analysis,
)

st.set_page_config(page_title=f"Dashboard | {APP_TITLE}", page_icon="🏠", layout="wide")
init_session_state()
init_db()
require_auth()

theme = st.session_state.get("theme", "light")
inject_global_css(theme)

user = st.session_state.user
with st.sidebar:
    render_sidebar_nav(user["role"])
    st.divider()
    st.markdown(f"**{user['full_name']}**")
    st.caption(f"Role: {user['role']}")
    if st.toggle("🌙 Dark Mode", value=(theme == "dark")):
        st.session_state.theme = "dark"
    else:
        st.session_state.theme = "light"
    if st.button("🚪 Logout", use_container_width=True):
        logout_user()
        st.switch_page("pages/0_Login.py")

page_header("Executive Dashboard", f"Welcome back, {user['full_name']}", show_logo=True)

session = get_session()
try:
    kpis = get_dashboard_kpis(session)
finally:
    session.close()

kpi_data = [
    ("Total Students", kpis["total_students"], "👨‍🎓"),
    ("Active Students", kpis["active_students"], "✅"),
    ("Teachers", kpis["teachers"], "👩‍🏫"),
    ("Attendance %", f"{kpis['attendance_pct']}%", "📅"),
    ("Pending Fees", kpis["pending_fees"], "💰"),
    ("Upcoming Exams", kpis["upcoming_exams"], "📋"),
    ("New Admissions", kpis["new_admissions"], "📝"),
    ("Graduated", kpis["graduated"], "🎓"),
]

cols = st.columns(4)
for i, (label, value, icon) in enumerate(kpi_data):
    with cols[i % 4]:
        kpi_card(label, value, icon, delay=i)

st.markdown("<br>", unsafe_allow_html=True)

session = get_session()
try:
    enrollment = get_enrollment_trends(session)
    attendance = get_attendance_analytics(session)
    class_dist = get_class_distribution(session)
    fee_trends = get_fee_collection_trends(session)
    performance = get_performance_analysis(session)
finally:
    session.close()

chart_theme = "plotly_dark" if theme == "dark" else "plotly_white"
primary = "#1a3a6b" if theme == "light" else "#4a90d9"

row1_col1, row1_col2 = st.columns(2)
with row1_col1:
    st.markdown("#### 📈 Student Enrollment Trends")
    if not enrollment.empty:
        fig = px.area(enrollment, x="month", y="count", markers=True,
                      color_discrete_sequence=[primary], template=chart_theme)
        fig.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=320)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No enrollment data available.")

with row1_col2:
    st.markdown("#### 📊 Attendance Analytics")
    if not attendance.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=attendance["date"], y=attendance.get("Present", 0),
                                 name="Present", fill="tozeroy", line_color="#10b981"))
        fig.add_trace(go.Scatter(x=attendance["date"], y=attendance.get("Absent", 0),
                                 name="Absent", fill="tozeroy", line_color="#ef4444"))
        fig.update_layout(template=chart_theme, margin=dict(l=0, r=0, t=30, b=0), height=320)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No attendance data available.")

row2_col1, row2_col2 = st.columns(2)
with row2_col1:
    st.markdown("#### 🏫 Class-wise Student Distribution")
    if not class_dist.empty:
        fig = px.bar(class_dist, x="class", y="students", color="students",
                     color_continuous_scale="Blues", template=chart_theme)
        fig.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=320, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No class distribution data.")

with row2_col2:
    st.markdown("#### 💵 Fee Collection Trends")
    if not fee_trends.empty:
        fig = px.line(fee_trends, x="month", y="collected", markers=True,
                      color_discrete_sequence=["#10b981"], template=chart_theme)
        fig.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=320)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No fee collection data.")

st.markdown("#### 🎯 Academic Performance Analysis")
if not performance.empty:
    fig = px.bar(performance, x="exam", y="avg_marks", text="avg_marks",
                 color="avg_marks", color_continuous_scale="Viridis", template=chart_theme)
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=350)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No performance data available.")
