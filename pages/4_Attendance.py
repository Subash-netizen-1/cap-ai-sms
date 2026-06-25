import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
from sqlalchemy import func
from ui.page_layout import setup_page
from ui.components import page_header
from database.models import Attendance, Student, get_session
from auth.auth import get_current_user

user, theme = setup_page("Attendance", "attendance", "📅")
page_header("Attendance Management", "Daily tracking, bulk entry, and analytics")

tab1, tab2, tab3, tab4 = st.tabs(["📅 Daily", "📦 Bulk Entry", "📊 Reports", "📈 Analytics"])

classes = ["Grade 9", "Grade 10", "Grade 11", "Grade 12"]
sections = ["A", "B", "C"]

with tab1:
    c1, c2, c3 = st.columns(3)
    with c1:
        att_date = st.date_input("Date", value=date.today())
    with c2:
        sel_class = st.selectbox("Class", classes)
    with c3:
        sel_section = st.selectbox("Section", sections)

    session = get_session()
    try:
        students = session.query(Student).filter(
            Student.class_name == sel_class, Student.section == sel_section, Student.status == "Active"
        ).order_by(Student.full_name).all()
    finally:
        session.close()

    if students:
        st.markdown(f"**Marking attendance for {len(students)} students**")
        with st.form("daily_attendance"):
            statuses = {}
            for s in students:
                existing_status = "Present"
                session = get_session()
                try:
                    rec = session.query(Attendance).filter_by(
                        student_id=s.id, date=att_date
                    ).first()
                    if rec:
                        existing_status = rec.status
                finally:
                    session.close()
                statuses[s.id] = st.selectbox(
                    f"{s.full_name} ({s.student_id})",
                    ["Present", "Absent", "Late", "Excused"],
                    index=["Present", "Absent", "Late", "Excused"].index(existing_status),
                    key=f"att_{s.id}",
                )
            if st.form_submit_button("Save Attendance", type="primary"):
                session = get_session()
                try:
                    for sid, status in statuses.items():
                        rec = session.query(Attendance).filter_by(student_id=sid, date=att_date).first()
                        if rec:
                            rec.status = status
                            rec.class_name = sel_class
                            rec.section = sel_section
                            rec.marked_by = user["full_name"]
                        else:
                            session.add(Attendance(
                                student_id=sid, date=att_date, status=status,
                                class_name=sel_class, section=sel_section, marked_by=user["full_name"],
                            ))
                    session.commit()
                    st.success("Attendance saved!")
                finally:
                    session.close()
    else:
        st.info("No active students in this class/section.")

with tab2:
    st.markdown("**Bulk Attendance Entry** — Set all students to one status, then adjust individually.")
    b_class = st.selectbox("Class", classes, key="bulk_class")
    b_section = st.selectbox("Section", sections, key="bulk_section")
    b_date = st.date_input("Date", key="bulk_date")
    bulk_status = st.radio("Default Status", ["Present", "Absent"], horizontal=True)

    session = get_session()
    try:
        b_students = session.query(Student).filter(
            Student.class_name == b_class, Student.section == b_section, Student.status == "Active"
        ).all()
    finally:
        session.close()

    if st.button("Apply Bulk Attendance", type="primary") and b_students:
        session = get_session()
        try:
            for s in b_students:
                rec = session.query(Attendance).filter_by(student_id=s.id, date=b_date).first()
                if rec:
                    rec.status = bulk_status
                else:
                    session.add(Attendance(
                        student_id=s.id, date=b_date, status=bulk_status,
                        class_name=b_class, section=b_section, marked_by=user["full_name"],
                    ))
            session.commit()
            st.success(f"Bulk attendance marked as {bulk_status} for {len(b_students)} students.")
        finally:
            session.close()

with tab3:
    report_type = st.selectbox("Report Type", ["Class-wise", "Student History", "Defaulters"])
    session = get_session()
    try:
        if report_type == "Class-wise":
            thirty_days = date.today() - timedelta(days=30)
            rows = session.query(
                Student.class_name, Attendance.status, func.count(Attendance.id)
            ).join(Attendance).filter(Attendance.date >= thirty_days).group_by(
                Student.class_name, Attendance.status
            ).all()
            df = pd.DataFrame([{"Class": r[0], "Status": r[1], "Count": r[2]} for r in rows])
            st.dataframe(df, use_container_width=True)
        elif report_type == "Student History":
            sid = st.text_input("Student ID")
            if sid:
                st_obj = session.query(Student).filter_by(student_id=sid).first()
                if st_obj:
                    records = session.query(Attendance).filter_by(student_id=st_obj.id).order_by(Attendance.date.desc()).limit(60).all()
                    df = pd.DataFrame([{"Date": r.date, "Status": r.status, "Remarks": r.remarks or ""} for r in records])
                    st.dataframe(df, use_container_width=True)
                else:
                    st.warning("Student not found.")
        else:
            st.markdown("**Attendance Defaulters (< 75% in last 30 days)**")
            thirty_days = date.today() - timedelta(days=30)
            students = session.query(Student).filter(Student.status == "Active").all()
            defaulters = []
            for s in students:
                total = session.query(Attendance).filter(Attendance.student_id == s.id, Attendance.date >= thirty_days).count()
                present = session.query(Attendance).filter(
                    Attendance.student_id == s.id, Attendance.date >= thirty_days, Attendance.status == "Present"
                ).count()
                if total > 0:
                    pct = (present / total) * 100
                    if pct < 75:
                        defaulters.append({"Student": s.full_name, "ID": s.student_id, "Class": s.class_name, "Attendance %": round(pct, 1)})
            st.dataframe(pd.DataFrame(defaulters), use_container_width=True)
    finally:
        session.close()

with tab4:
    session = get_session()
    try:
        thirty_days = date.today() - timedelta(days=30)
        records = session.query(Attendance.date, Attendance.status).filter(Attendance.date >= thirty_days).all()
        df = pd.DataFrame([{"date": r.date, "status": r.status} for r in records])
        if not df.empty:
            daily = df.groupby(["date", "status"]).size().reset_index(name="count")
            fig = px.bar(daily, x="date", y="count", color="status", barmode="group",
                         color_discrete_map={"Present": "#10b981", "Absent": "#ef4444", "Late": "#f59e0b"},
                         template="plotly_dark" if theme == "dark" else "plotly_white")
            fig.update_layout(height=400, margin=dict(l=0, r=0, t=30, b=0))
            st.plotly_chart(fig, use_container_width=True)

            class_att = session.query(
                Student.class_name, Attendance.status, func.count(Attendance.id)
            ).join(Attendance).filter(Attendance.date >= thirty_days).group_by(
                Student.class_name, Attendance.status
            ).all()
            cdf = pd.DataFrame([{"Class": r[0], "Status": r[1], "Count": r[2]} for r in class_att])
            fig2 = px.bar(cdf, x="Class", y="Count", color="Status", barmode="group",
                          template="plotly_dark" if theme == "dark" else "plotly_white")
            st.plotly_chart(fig2, use_container_width=True)
    finally:
        session.close()
