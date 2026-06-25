import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
import plotly.express as px
from ui.page_layout import setup_page
from ui.components import page_header
from database.models import Subject, Teacher, Timetable, get_session

user, theme = setup_page("Timetable", "timetable", "🗓️")
page_header("Timetable Management", "Class schedules, teacher timetables, and room allocation")

tab1, tab2, tab3 = st.tabs(["📅 Weekly View", "➕ Add Entry", "👩‍🏫 Teacher Schedule"])

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
classes = ["Grade 9", "Grade 10", "Grade 11", "Grade 12"]

with tab1:
    sel_class = st.selectbox("Class", classes)
    sel_section = st.selectbox("Section", ["A", "B", "C"], key="tt_sec")

    session = get_session()
    try:
        entries = session.query(Timetable).filter(
            Timetable.class_name == sel_class, Timetable.section == sel_section
        ).order_by(Timetable.day_of_week, Timetable.period).all()
    finally:
        session.close()

    if entries:
        schedule = {}
        for e in entries:
            schedule.setdefault(e.day_of_week, {})[e.period] = {
                "subject": e.subject.name if e.subject else "—",
                "teacher": e.teacher.full_name if e.teacher else "—",
                "room": e.room or "—",
                "time": f"{e.start_time}-{e.end_time}" if e.start_time else "",
            }

        for day in days:
            if day in schedule:
                with st.expander(f"📅 {day}", expanded=(day == "Monday")):
                    periods = schedule[day]
                    df = pd.DataFrame([{
                        "Period": p, "Time": periods[p]["time"],
                        "Subject": periods[p]["subject"],
                        "Teacher": periods[p]["teacher"], "Room": periods[p]["room"],
                    } for p in sorted(periods.keys())])
                    st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No timetable entries for this class.")

with tab2:
    session = get_session()
    try:
        subjects = session.query(Subject).all()
        teachers = session.query(Teacher).filter(Teacher.status == "Active").all()
    finally:
        session.close()

    with st.form("add_timetable"):
        c1, c2 = st.columns(2)
        with c1:
            cls = st.selectbox("Class", classes, key="add_cls")
            sec = st.selectbox("Section", ["A", "B", "C"], key="add_sec")
            day = st.selectbox("Day", days)
            period = st.number_input("Period", min_value=1, max_value=10, value=1)
        with c2:
            sub = st.selectbox("Subject", [f"{s.name}" for s in subjects])
            tch = st.selectbox("Teacher", [t.full_name for t in teachers])
            room = st.text_input("Room")
            start = st.text_input("Start Time", "8:00")
            end = st.text_input("End Time", "8:45")
        if st.form_submit_button("Add Entry"):
            sid = subjects[[s.name for s in subjects].index(sub)].id
            tid = teachers[[t.full_name for t in teachers].index(tch)].id
            session = get_session()
            try:
                session.add(Timetable(
                    class_name=cls, section=sec, day_of_week=day, period=period,
                    subject_id=sid, teacher_id=tid, room=room, start_time=start, end_time=end,
                ))
                session.commit()
                st.success("Timetable entry added!")
                st.rerun()
            finally:
                session.close()

with tab3:
    session = get_session()
    try:
        teachers = session.query(Teacher).filter(Teacher.status == "Active").all()
    finally:
        session.close()
    t_sel = st.selectbox("Teacher", [t.full_name for t in teachers])
    if teachers:
        tid = teachers[[t.full_name for t in teachers].index(t_sel)].id
        session = get_session()
        try:
            entries = session.query(Timetable).filter(Timetable.teacher_id == tid).all()
            df = pd.DataFrame([{
                "Day": e.day_of_week, "Period": e.period,
                "Class": f"{e.class_name}-{e.section}",
                "Subject": e.subject.name if e.subject else "",
                "Room": e.room,
            } for e in entries])
        finally:
            session.close()
        if not df.empty:
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No schedule for this teacher.")
