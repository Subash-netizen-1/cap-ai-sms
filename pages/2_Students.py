import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
from datetime import date
from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode
from ui.page_layout import setup_page
from ui.components import page_header, status_badge
from database.models import Student, get_session

user, theme = setup_page("Students", "students", "👨‍🎓")
page_header("Student Management", "Manage student records, profiles, and search")

tab1, tab2, tab3, tab4 = st.tabs(["📋 All Students", "➕ Add Student", "🔍 Search & Profile", "📁 Documents"])

with tab1:
    session = get_session()
    try:
        students = session.query(Student).order_by(Student.full_name).all()
        df = pd.DataFrame([{
            "ID": s.id, "Student ID": s.student_id, "Admission No": s.admission_number,
            "Full Name": s.full_name, "Class": s.class_name, "Section": s.section,
            "Gender": s.gender, "Status": s.status, "Phone": s.phone,
        } for s in students])
    finally:
        session.close()

    if not df.empty:
        gb = GridOptionsBuilder.from_dataframe(df)
        gb.configure_pagination(enabled=True, paginationPageSize=15)
        gb.configure_selection("single", use_checkbox=True)
        gb.configure_default_column(filterable=True, sortable=True, resizable=True)
        grid = AgGrid(df, gridOptions=gb.build(), update_mode=GridUpdateMode.SELECTION_CHANGED,
                      height=450, theme="streamlit" if theme == "light" else "alpine-dark")
        selected = grid.get("selected_rows", pd.DataFrame())
        if isinstance(selected, list) and selected:
            selected = pd.DataFrame(selected)
        if not (isinstance(selected, pd.DataFrame) and selected.empty):
            sel_id = selected.iloc[0]["ID"] if isinstance(selected, pd.DataFrame) else selected[0]["ID"]
            if st.button("🗑️ Delete Selected Student", type="secondary"):
                session = get_session()
                try:
                    s = session.query(Student).get(sel_id)
                    if s:
                        session.delete(s)
                        session.commit()
                        st.success("Student deleted.")
                        st.rerun()
                finally:
                    session.close()
    else:
        st.info("No students found.")

with tab2:
    with st.form("add_student"):
        c1, c2 = st.columns(2)
        with c1:
            student_id = st.text_input("Student ID *")
            admission_number = st.text_input("Admission Number *")
            full_name = st.text_input("Full Name *")
            dob = st.date_input("Date of Birth", value=date(2010, 1, 1))
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            blood_group = st.selectbox("Blood Group", ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"])
        with c2:
            email = st.text_input("Email")
            phone = st.text_input("Phone")
            class_name = st.selectbox("Class", ["Grade 9", "Grade 10", "Grade 11", "Grade 12"])
            section = st.selectbox("Section", ["A", "B", "C"])
            academic_year = st.text_input("Academic Year", "2024-2025")
            address = st.text_area("Address")
        c3, c4 = st.columns(2)
        with c3:
            parent_name = st.text_input("Parent Name")
            parent_phone = st.text_input("Parent Phone")
        with c4:
            parent_email = st.text_input("Parent Email")
            photo = st.file_uploader("Photo Upload", type=["png", "jpg", "jpeg"])

        if st.form_submit_button("Save Student", type="primary"):
            if not student_id or not admission_number or not full_name:
                st.error("Student ID, Admission Number, and Full Name are required.")
            else:
                session = get_session()
                try:
                    existing = session.query(Student).filter(
                        (Student.student_id == student_id) | (Student.admission_number == admission_number)
                    ).first()
                    if existing:
                        st.error("Student ID or Admission Number already exists.")
                    else:
                        photo_path = None
                        if photo:
                            photo_dir = ROOT / "data" / "photos"
                            photo_dir.mkdir(parents=True, exist_ok=True)
                            photo_path = str(photo_dir / f"{student_id}_{photo.name}")
                            with open(photo_path, "wb") as f:
                                f.write(photo.getbuffer())
                        st_obj = Student(
                            student_id=student_id, admission_number=admission_number, full_name=full_name,
                            date_of_birth=dob, gender=gender, blood_group=blood_group,
                            email=email, phone=phone, address=address,
                            parent_name=parent_name, parent_phone=parent_phone, parent_email=parent_email,
                            class_name=class_name, section=section, academic_year=academic_year,
                            photo_path=photo_path, status="Active", admission_date=date.today(),
                        )
                        session.add(st_obj)
                        session.commit()
                        st.success(f"Student {full_name} added successfully!")
                finally:
                    session.close()

with tab3:
    search = st.text_input("🔍 Search by name, ID, or admission number")
    session = get_session()
    try:
        query = session.query(Student)
        if search:
            query = query.filter(
                (Student.full_name.ilike(f"%{search}%")) |
                (Student.student_id.ilike(f"%{search}%")) |
                (Student.admission_number.ilike(f"%{search}%"))
            )
        results = query.limit(20).all()
    finally:
        session.close()

    if results:
        sel = st.selectbox("Select Student", [f"{s.full_name} ({s.student_id})" for s in results])
        student = results[[f"{s.full_name} ({s.student_id})" for s in results].index(sel)]

        c1, c2, c3 = st.columns([1, 2, 1])
        with c2:
            st.markdown(f"""
            <div class="student-profile-card">
                <h3>{student.full_name}</h3>
                <p><strong>Student ID:</strong> {student.student_id} | <strong>Admission:</strong> {student.admission_number}</p>
                <p><strong>Class:</strong> {student.class_name} - {student.section} | <strong>Status:</strong> {status_badge(student.status)}</p>
                <p><strong>DOB:</strong> {student.date_of_birth} | <strong>Gender:</strong> {student.gender} | <strong>Blood:</strong> {student.blood_group}</p>
                <p><strong>Email:</strong> {student.email} | <strong>Phone:</strong> {student.phone}</p>
                <p><strong>Parent:</strong> {student.parent_name} ({student.parent_phone})</p>
                <p><strong>Address:</strong> {student.address}</p>
            </div>
            """, unsafe_allow_html=True)

        with st.expander("✏️ Edit Student"):
            with st.form("edit_student"):
                new_name = st.text_input("Full Name", value=student.full_name)
                new_class = st.text_input("Class", value=student.class_name or "")
                new_section = st.text_input("Section", value=student.section or "")
                new_status = st.selectbox("Status", ["Active", "Inactive", "Graduated"], index=["Active", "Inactive", "Graduated"].index(student.status or "Active"))
                if st.form_submit_button("Update"):
                    session = get_session()
                    try:
                        s = session.query(Student).get(student.id)
                        s.full_name = new_name
                        s.class_name = new_class
                        s.section = new_section
                        s.status = new_status
                        session.commit()
                        st.success("Updated!")
                        st.rerun()
                    finally:
                        session.close()
    elif search:
        st.warning("No students found matching your search.")

with tab4:
    st.info("Upload and verify student documents: Birth Certificate, ID Proof, Previous Records, Passport Photo.")
    doc_student = st.text_input("Student ID for document upload")
    doc_type = st.selectbox("Document Type", ["Birth Certificate", "ID Proof", "Previous Academic Records", "Passport Photo"])
    doc_file = st.file_uploader("Upload Document", type=["pdf", "png", "jpg", "jpeg"])
    if st.button("Upload Document") and doc_student and doc_file:
        from database.models import StudentDocument
        session = get_session()
        try:
            st_obj = session.query(Student).filter_by(student_id=doc_student).first()
            if not st_obj:
                st.error("Student not found.")
            else:
                doc_dir = ROOT / "data" / "documents"
                doc_dir.mkdir(parents=True, exist_ok=True)
                path = str(doc_dir / f"{doc_student}_{doc_type.replace(' ', '_')}_{doc_file.name}")
                with open(path, "wb") as f:
                    f.write(doc_file.getbuffer())
                session.add(StudentDocument(student_id=st_obj.id, doc_type=doc_type, file_path=path))
                session.commit()
                st.success("Document uploaded!")
        finally:
            session.close()
