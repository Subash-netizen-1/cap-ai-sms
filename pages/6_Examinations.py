import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
from sqlalchemy import func
from ui.page_layout import setup_page
from ui.components import page_header, status_badge
from database.models import Exam, ExamResult, Student, Subject, get_session

user, theme = setup_page("Examinations", "examinations", "📋")
page_header("Examination Management", "Scheduling, marks entry, grades, and results")

def calc_grade(marks, max_marks):
    pct = (marks / max_marks) * 100 if max_marks else 0
    if pct >= 90: return "A+"
    if pct >= 80: return "A"
    if pct >= 70: return "B+"
    if pct >= 60: return "B"
    if pct >= 50: return "C"
    if pct >= 40: return "D"
    return "F"

tab1, tab2, tab3, tab4 = st.tabs(["📅 Schedule", "✏️ Marks Entry", "📊 Results", "📈 Analysis"])

with tab1:
    with st.form("schedule_exam"):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Exam Name")
            exam_type = st.selectbox("Type", ["Unit Test", "Mid-Term", "Final", "Practical"])
            cls = st.selectbox("Class", ["Grade 9", "Grade 10", "Grade 11", "Grade 12"])
        with c2:
            session = get_session()
            try:
                subjects = session.query(Subject).all()
            finally:
                session.close()
            sub_sel = st.selectbox("Subject", [f"{s.name} ({s.code})" for s in subjects])
            exam_date = st.date_input("Exam Date")
            max_marks = st.number_input("Max Marks", value=100.0)
        if st.form_submit_button("Schedule Exam"):
            sid = subjects[[f"{s.name} ({s.code})" for s in subjects].index(sub_sel)].id
            session = get_session()
            try:
                session.add(Exam(name=name, exam_type=exam_type, class_name=cls,
                                 subject_id=sid, exam_date=exam_date, max_marks=max_marks))
                session.commit()
                st.success("Exam scheduled!")
                st.rerun()
            finally:
                session.close()

    session = get_session()
    try:
        exams = session.query(Exam).order_by(Exam.exam_date.desc()).all()
        df = pd.DataFrame([{
            "ID": e.id, "Name": e.name, "Type": e.exam_type, "Class": e.class_name,
            "Date": e.exam_date, "Max Marks": e.max_marks, "Status": e.status,
            "Published": "Yes" if e.published else "No",
        } for e in exams])
    finally:
        session.close()
    st.dataframe(df, use_container_width=True, hide_index=True)

with tab2:
    session = get_session()
    try:
        exams = session.query(Exam).filter(Exam.status.in_(["Scheduled", "Completed"])).all()
    finally:
        session.close()
    if exams:
        exam_sel = st.selectbox("Select Exam", [f"{e.name} ({e.exam_date})" for e in exams])
        exam = exams[[f"{e.name} ({e.exam_date})" for e in exams].index(exam_sel)]

        session = get_session()
        try:
            students = session.query(Student).filter(
                Student.class_name == exam.class_name, Student.status == "Active"
            ).all()
        finally:
            session.close()

        with st.form("marks_entry"):
            marks_data = {}
            for s in students:
                session = get_session()
                try:
                    existing = session.query(ExamResult).filter_by(exam_id=exam.id, student_id=s.id).first()
                    default = float(existing.marks_obtained) if existing and existing.marks_obtained else 0.0
                finally:
                    session.close()
                marks_data[s.id] = st.number_input(f"{s.full_name}", min_value=0.0, max_value=float(exam.max_marks), value=default, key=f"marks_{s.id}")

            if st.form_submit_button("Save Marks", type="primary"):
                session = get_session()
                try:
                    for sid, marks in marks_data.items():
                        grade = calc_grade(marks, exam.max_marks)
                        rec = session.query(ExamResult).filter_by(exam_id=exam.id, student_id=sid).first()
                        if rec:
                            rec.marks_obtained = marks
                            rec.grade = grade
                        else:
                            session.add(ExamResult(exam_id=exam.id, student_id=sid, marks_obtained=marks, grade=grade))
                    exam_obj = session.query(Exam).get(exam.id)
                    exam_obj.status = "Completed"
                    session.commit()
                    st.success("Marks saved!")
                finally:
                    session.close()

with tab3:
    session = get_session()
    try:
        published = session.query(Exam).filter(Exam.published == True).all()
    finally:
        session.close()
    if published:
        pe = st.selectbox("Published Exam", [e.name for e in published])
        exam = published[[e.name for e in published].index(pe)]
        session = get_session()
        try:
            results = session.query(ExamResult).filter_by(exam_id=exam.id).order_by(ExamResult.marks_obtained.desc()).all()
            for i, r in enumerate(results):
                r.rank = i + 1
            session.commit()
            df = pd.DataFrame([{
                "Rank": r.rank, "Student": r.student.full_name, "Marks": r.marks_obtained,
                "Grade": r.grade, "Max": exam.max_marks,
            } for r in results])
        finally:
            session.close()
        st.dataframe(df, use_container_width=True, hide_index=True)

        session = get_session()
        try:
            all_exams = session.query(Exam).filter(Exam.status == "Completed", Exam.published == False).all()
        finally:
            session.close()
        if all_exams:
            pub_sel = st.selectbox("Publish Results", [e.name for e in all_exams])
            if st.button("Publish"):
                session = get_session()
                try:
                    e = all_exams[[ex.name for ex in all_exams].index(pub_sel)]
                    obj = session.query(Exam).get(e.id)
                    obj.published = True
                    session.commit()
                    st.success("Results published!")
                    st.rerun()
                finally:
                    session.close()

with tab4:
    session = get_session()
    try:
        results = session.query(ExamResult.marks_obtained, ExamResult.grade, Exam.name).join(Exam).all()
        if results:
            df = pd.DataFrame([{"Exam": r.name, "Marks": r.marks_obtained, "Grade": r.grade} for r in results])
            fig = px.histogram(df, x="Marks", color="Exam", barmode="overlay", nbins=20,
                               template="plotly_dark" if theme == "dark" else "plotly_white")
            st.plotly_chart(fig, use_container_width=True)

            grade_dist = df.groupby(["Exam", "Grade"]).size().reset_index(name="Count")
            fig2 = px.bar(grade_dist, x="Grade", y="Count", color="Exam", barmode="group",
                          template="plotly_dark" if theme == "dark" else "plotly_white")
            st.plotly_chart(fig2, use_container_width=True)
    finally:
        session.close()
