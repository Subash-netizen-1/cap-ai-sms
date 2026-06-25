import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
from ui.page_layout import setup_page
from ui.components import page_header, get_logo_src
from database.models import (
    Attendance, Exam, ExamResult, Fee, Student, Teacher, get_session,
)
from utils.export import export_dataframe_csv, export_dataframe_excel, export_dataframe_pdf

user, theme = setup_page("Reports", "reports", "📊")
page_header("Reports & Analytics", "Generate and export institutional reports")

report_types = {
    "Student Master List": "students",
    "Attendance Summary": "attendance",
    "Fee Collection Report": "fees",
    "Examination Results": "exams",
    "Teacher Directory": "teachers",
    "Enrollment Report": "enrollment",
}

report_sel = st.selectbox("Select Report", list(report_types.keys()))

session = get_session()
try:
    key = report_types[report_sel]
    if key == "students":
        rows = session.query(Student).all()
        df = pd.DataFrame([{
            "Student ID": s.student_id, "Admission No": s.admission_number,
            "Name": s.full_name, "Class": s.class_name, "Section": s.section,
            "Gender": s.gender, "Status": s.status, "Email": s.email,
        } for s in rows])
    elif key == "attendance":
        rows = session.query(Attendance).limit(500).all()
        df = pd.DataFrame([{
            "Student": r.student.full_name if r.student else "",
            "Date": r.date, "Status": r.status, "Class": r.class_name,
        } for r in rows])
    elif key == "fees":
        rows = session.query(Fee).all()
        df = pd.DataFrame([{
            "Student": f.student.full_name if f.student else "",
            "Due": f.amount_due, "Paid": f.amount_paid,
            "Balance": f.amount_due - f.amount_paid, "Status": f.status,
        } for f in rows])
    elif key == "exams":
        rows = session.query(ExamResult).all()
        df = pd.DataFrame([{
            "Student": r.student.full_name if r.student else "",
            "Exam": r.exam.name if r.exam else "",
            "Marks": r.marks_obtained, "Grade": r.grade, "Rank": r.rank,
        } for r in rows])
    elif key == "teachers":
        rows = session.query(Teacher).all()
        df = pd.DataFrame([{
            "Employee ID": t.employee_id, "Name": t.full_name,
            "Department": t.department, "Status": t.status,
        } for t in rows])
    else:
        rows = session.query(Student).all()
        df = pd.DataFrame([{
            "Class": s.class_name, "Section": s.section, "Status": s.status,
        } for s in rows])
        df = df.groupby(["Class", "Section", "Status"]).size().reset_index(name="Count")
finally:
    session.close()

st.dataframe(df, use_container_width=True, hide_index=True)

st.markdown("### Export Report")
c1, c2, c3 = st.columns(3)
subtitle = f"CAP AI — {report_sel} | Generated for {user['full_name']}"

with c1:
    st.download_button("📊 Export Excel", export_dataframe_excel(df, report_sel),
                       file_name=f"{report_sel.replace(' ', '_')}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
with c2:
    st.download_button("📄 Export PDF", export_dataframe_pdf(df, title=report_sel, subtitle=subtitle),
                       file_name=f"{report_sel.replace(' ', '_')}.pdf", mime="application/pdf")
with c3:
    st.download_button("📋 Export CSV", export_dataframe_csv(df),
                       file_name=f"{report_sel.replace(' ', '_')}.csv", mime="text/csv")
