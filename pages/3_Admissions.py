import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
from datetime import date, datetime
from ui.page_layout import setup_page
from ui.components import page_header, status_badge
from database.models import AdmissionApplication, Student, get_session

user, theme = setup_page("Admissions", "admissions", "📝")
page_header("Admission Management", "Online applications, tracking, and approval workflow")

tab1, tab2, tab3 = st.tabs(["📋 Applications", "➕ New Application", "✅ Approval Workflow"])

with tab1:
    session = get_session()
    try:
        apps = session.query(AdmissionApplication).order_by(AdmissionApplication.submitted_at.desc()).all()
        df = pd.DataFrame([{
            "ID": a.id, "Application No": a.application_number, "Name": a.full_name,
            "Class Applied": a.class_applied, "Status": a.status,
            "Documents Verified": "Yes" if a.documents_verified else "No",
            "Submitted": a.submitted_at.strftime("%Y-%m-%d") if a.submitted_at else "",
        } for a in apps])
    finally:
        session.close()
    st.dataframe(df, use_container_width=True, hide_index=True)

with tab2:
    with st.form("new_application"):
        c1, c2 = st.columns(2)
        with c1:
            full_name = st.text_input("Full Name *")
            dob = st.date_input("Date of Birth")
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            email = st.text_input("Email")
        with c2:
            phone = st.text_input("Phone")
            class_applied = st.selectbox("Class Applied", ["Grade 9", "Grade 10", "Grade 11", "Grade 12"])
            academic_year = st.text_input("Academic Year", "2025-2026")
        st.markdown("**Upload Documents**")
        bc = st.file_uploader("Birth Certificate", type=["pdf", "png", "jpg"])
        id_proof = st.file_uploader("ID Proof", type=["pdf", "png", "jpg"])
        prev_records = st.file_uploader("Previous Academic Records", type=["pdf", "png", "jpg"])
        photo = st.file_uploader("Passport Photo", type=["png", "jpg"])

        if st.form_submit_button("Submit Application", type="primary"):
            if not full_name:
                st.error("Full name is required.")
            else:
                session = get_session()
                try:
                    count = session.query(AdmissionApplication).count()
                    app = AdmissionApplication(
                        application_number=f"APP{date.today().year}{count+1:04d}",
                        full_name=full_name, date_of_birth=dob, gender=gender,
                        email=email, phone=phone, class_applied=class_applied,
                        academic_year=academic_year, status="Pending",
                    )
                    session.add(app)
                    session.commit()
                    st.success(f"Application submitted! Number: {app.application_number}")
                finally:
                    session.close()

with tab3:
    session = get_session()
    try:
        pending = session.query(AdmissionApplication).filter(
            AdmissionApplication.status.in_(["Pending", "Under Review"])
        ).all()
    finally:
        session.close()

    if pending:
        for app in pending:
            with st.expander(f"{app.application_number} — {app.full_name} ({app.status})"):
                st.write(f"**Class:** {app.class_applied} | **Year:** {app.academic_year}")
                st.write(f"**Email:** {app.email} | **Phone:** {app.phone}")
                c1, c2, c3 = st.columns(3)
                with c1:
                    if st.button("✅ Approve", key=f"approve_{app.id}"):
                        session = get_session()
                        try:
                            a = session.query(AdmissionApplication).get(app.id)
                            a.status = "Approved"
                            a.reviewed_at = datetime.now()
                            a.documents_verified = True
                            count = session.query(Student).count()
                            new_student = Student(
                                student_id=f"STU{count+1:04d}",
                                admission_number=f"ADM{date.today().year}{count+1:04d}",
                                full_name=a.full_name, date_of_birth=a.date_of_birth,
                                gender=a.gender, email=a.email, phone=a.phone,
                                class_name=a.class_applied, academic_year=a.academic_year,
                                status="Active", admission_date=date.today(),
                            )
                            session.add(new_student)
                            session.commit()
                            st.success("Approved and registered as student!")
                            st.rerun()
                        finally:
                            session.close()
                with c2:
                    if st.button("🔍 Under Review", key=f"review_{app.id}"):
                        session = get_session()
                        try:
                            a = session.query(AdmissionApplication).get(app.id)
                            a.status = "Under Review"
                            session.commit()
                            st.rerun()
                        finally:
                            session.close()
                with c3:
                    if st.button("❌ Reject", key=f"reject_{app.id}"):
                        session = get_session()
                        try:
                            a = session.query(AdmissionApplication).get(app.id)
                            a.status = "Rejected"
                            a.reviewed_at = datetime.now()
                            session.commit()
                            st.rerun()
                        finally:
                            session.close()
    else:
        st.info("No pending applications.")
