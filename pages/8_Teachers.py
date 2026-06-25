import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
from ui.page_layout import setup_page
from ui.components import page_header
from database.models import Teacher, get_session

user, theme = setup_page("Teachers", "teachers", "👩‍🏫")
page_header("Teacher Management", "Registration, departments, and subject allocation")

tab1, tab2 = st.tabs(["📋 All Teachers", "➕ Register Teacher"])

with tab1:
    session = get_session()
    try:
        teachers = session.query(Teacher).all()
        df = pd.DataFrame([{
            "Employee ID": t.employee_id, "Name": t.full_name, "Department": t.department,
            "Qualification": t.qualification, "Experience": f"{t.experience_years} yrs",
            "Subjects": t.subjects_handled, "Email": t.email, "Phone": t.phone, "Status": t.status,
        } for t in teachers])
    finally:
        session.close()
    st.dataframe(df, use_container_width=True, hide_index=True)

    sel = st.selectbox("View Profile", [f"{t.employee_id} — {t.full_name}" for t in teachers] if teachers else [])
    if teachers and sel:
        t = teachers[[f"{t.employee_id} — {t.full_name}" for t in teachers].index(sel)]
        st.markdown(f"""
        <div class="student-profile-card">
            <h3>{t.full_name}</h3>
            <p><strong>Employee ID:</strong> {t.employee_id}</p>
            <p><strong>Department:</strong> {t.department}</p>
            <p><strong>Qualification:</strong> {t.qualification}</p>
            <p><strong>Experience:</strong> {t.experience_years} years</p>
            <p><strong>Subjects:</strong> {t.subjects_handled}</p>
            <p><strong>Contact:</strong> {t.email} | {t.phone}</p>
        </div>
        """, unsafe_allow_html=True)

with tab2:
    with st.form("register_teacher"):
        c1, c2 = st.columns(2)
        with c1:
            emp_id = st.text_input("Employee ID *")
            full_name = st.text_input("Full Name *")
            email = st.text_input("Email")
            phone = st.text_input("Phone")
        with c2:
            department = st.selectbox("Department", ["Science", "Mathematics", "Languages", "Arts", "Commerce", "Computer Science"])
            qualification = st.text_input("Qualification")
            experience = st.number_input("Experience (years)", min_value=0)
            subjects = st.text_input("Subjects Handled (comma-separated)")
        if st.form_submit_button("Register Teacher", type="primary"):
            if not emp_id or not full_name:
                st.error("Employee ID and Full Name are required.")
            else:
                session = get_session()
                try:
                    session.add(Teacher(
                        employee_id=emp_id, full_name=full_name, email=email, phone=phone,
                        department=department, qualification=qualification,
                        experience_years=experience, subjects_handled=subjects,
                    ))
                    session.commit()
                    st.success("Teacher registered!")
                    st.rerun()
                finally:
                    session.close()
