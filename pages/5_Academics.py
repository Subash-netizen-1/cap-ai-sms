import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
from datetime import date
from ui.page_layout import setup_page
from ui.components import page_header
from database.models import AcademicRecord, Student, Subject, Teacher, TeacherSubject, get_session

user, theme = setup_page("Academics", "academics", "📚")
page_header("Academic Management", "Subjects, curriculum, class allocation, and records")

tab1, tab2, tab3, tab4 = st.tabs(["📚 Subjects", "👩‍🏫 Teacher Assignment", "📝 Academic Records", "🎯 Class Allocation"])

with tab1:
    c1, c2 = st.columns([2, 1])
    with c2:
        with st.form("add_subject"):
            st.markdown("**Add Subject**")
            code = st.text_input("Subject Code")
            name = st.text_input("Subject Name")
            cls = st.selectbox("Class", ["Grade 9", "Grade 10", "Grade 11", "Grade 12"])
            credits = st.number_input("Credits", min_value=1, max_value=10, value=4)
            if st.form_submit_button("Add Subject"):
                session = get_session()
                try:
                    session.add(Subject(code=code, name=name, class_name=cls, credits=credits))
                    session.commit()
                    st.success("Subject added!")
                    st.rerun()
                finally:
                    session.close()
    with c1:
        session = get_session()
        try:
            subjects = session.query(Subject).all()
            df = pd.DataFrame([{"Code": s.code, "Name": s.name, "Class": s.class_name, "Credits": s.credits} for s in subjects])
        finally:
            session.close()
        st.dataframe(df, use_container_width=True, hide_index=True)

with tab2:
    session = get_session()
    try:
        teachers = session.query(Teacher).filter(Teacher.status == "Active").all()
        subjects = session.query(Subject).all()
        assignments = session.query(TeacherSubject).all()
        adf = pd.DataFrame([{
            "Teacher": a.teacher.full_name if a.teacher else "",
            "Subject": a.subject.name if a.subject else "",
            "Class": a.class_name, "Section": a.section,
        } for a in assignments])
    finally:
        session.close()

    st.dataframe(adf, use_container_width=True, hide_index=True)
    with st.form("assign_teacher"):
        c1, c2, c3 = st.columns(3)
        with c1:
            t_sel = st.selectbox("Teacher", [f"{t.full_name} ({t.employee_id})" for t in teachers])
        with c2:
            s_sel = st.selectbox("Subject", [f"{s.name} ({s.code})" for s in subjects])
        with c3:
            a_class = st.selectbox("Class", ["Grade 9", "Grade 10", "Grade 11", "Grade 12"], key="ac_class")
            a_sec = st.selectbox("Section", ["A", "B", "C"], key="ac_sec")
        if st.form_submit_button("Assign"):
            tid = teachers[[f"{t.full_name} ({t.employee_id})" for t in teachers].index(t_sel)].id
            sid = subjects[[f"{s.name} ({s.code})" for s in subjects].index(s_sel)].id
            session = get_session()
            try:
                session.add(TeacherSubject(teacher_id=tid, subject_id=sid, class_name=a_class, section=a_sec))
                session.commit()
                st.success("Assigned!")
                st.rerun()
            finally:
                session.close()

with tab3:
    record_type = st.selectbox("Record Type", ["Internal Marks", "Assignment", "Project", "Practical"])
    with st.form("academic_record"):
        c1, c2 = st.columns(2)
        with c1:
            st_id = st.text_input("Student ID")
            sub_code = st.text_input("Subject Code")
        with c2:
            title = st.text_input("Title")
            score = st.number_input("Score", min_value=0.0, max_value=100.0)
            max_score = st.number_input("Max Score", min_value=1.0, value=100.0)
        if st.form_submit_button("Save Record"):
            session = get_session()
            try:
                student = session.query(Student).filter_by(student_id=st_id).first()
                subject = session.query(Subject).filter_by(code=sub_code).first()
                if student and subject:
                    session.add(AcademicRecord(
                        student_id=student.id, subject_id=subject.id,
                        record_type=record_type, title=title,
                        score=score, max_score=max_score, date=date.today(),
                    ))
                    session.commit()
                    st.success("Record saved!")
                else:
                    st.error("Student or subject not found.")
            finally:
                session.close()

    session = get_session()
    try:
        records = session.query(AcademicRecord).order_by(AcademicRecord.date.desc()).limit(50).all()
        rdf = pd.DataFrame([{
            "Student": r.student.full_name if hasattr(r, 'student') and r.student else r.student_id,
            "Type": r.record_type, "Title": r.title,
            "Score": f"{r.score}/{r.max_score}", "Date": r.date,
        } for r in records])
    finally:
        session.close()
    st.dataframe(rdf, use_container_width=True, hide_index=True)

with tab4:
    session = get_session()
    try:
        students = session.query(Student).filter(Student.status == "Active").all()
        allocation = pd.DataFrame([{"Class": s.class_name, "Section": s.section, "Student": s.full_name} for s in students])
        summary = allocation.groupby(["Class", "Section"]).size().reset_index(name="Students")
    finally:
        session.close()
    st.markdown("**Class Allocation Summary**")
    st.dataframe(summary, use_container_width=True, hide_index=True)
