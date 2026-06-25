import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
from datetime import date, timedelta
from ui.page_layout import setup_page
from ui.components import page_header
from database.models import Attendance, ExamResult, Fee, Student, get_session
from utils.export import export_dataframe_excel, validate_student_import

user, theme = setup_page("Import / Export", "import_export", "📥")
page_header("Excel Import & Export", "Bulk data import with validation and preview")

tab1, tab2 = st.tabs(["📥 Import Data", "📤 Export Templates"])

import_types = {
    "Student Master Data": ["student_id", "admission_number", "full_name", "gender", "class_name", "section", "email", "phone"],
    "Attendance Data": ["student_id", "date", "status"],
    "Marks Data": ["student_id", "exam_name", "marks_obtained"],
    "Fee Records": ["student_id", "amount_due", "amount_paid", "status"],
}

with tab1:
    import_type = st.selectbox("Import Type", list(import_types.keys()))
    uploaded = st.file_uploader("Drag & Drop Excel/CSV file", type=["xlsx", "xls", "csv"])

    if uploaded:
        try:
            if uploaded.name.endswith(".csv"):
                df = pd.read_csv(uploaded)
            else:
                df = pd.read_excel(uploaded)
        except Exception as e:
            st.error(f"Failed to read file: {e}")
            df = pd.DataFrame()

        if not df.empty:
            st.markdown("**Preview**")
            st.dataframe(df.head(20), use_container_width=True)

            if import_type == "Student Master Data":
                df, errors = validate_student_import(df)
                if errors:
                    st.error("Validation Errors:")
                    for err in errors:
                        st.markdown(f"- {err}")
                else:
                    st.success("Validation passed!")

            if st.button("Import Data", type="primary"):
                session = get_session()
                imported = 0
                try:
                    if import_type == "Student Master Data":
                        for _, row in df.iterrows():
                            existing = session.query(Student).filter_by(student_id=str(row["student_id"])).first()
                            if not existing:
                                session.add(Student(
                                    student_id=str(row["student_id"]),
                                    admission_number=str(row["admission_number"]),
                                    full_name=str(row["full_name"]),
                                    gender=row.get("gender"),
                                    class_name=row.get("class_name"),
                                    section=row.get("section"),
                                    email=row.get("email"),
                                    phone=row.get("phone"),
                                    status="Active",
                                    admission_date=date.today(),
                                ))
                                imported += 1
                    elif import_type == "Attendance Data":
                        from database.models import Attendance
                        for _, row in df.iterrows():
                            student = session.query(Student).filter_by(student_id=str(row["student_id"])).first()
                            if student:
                                att_date = pd.to_datetime(row["date"]).date()
                                session.add(Attendance(
                                    student_id=student.id, date=att_date,
                                    status=str(row["status"]), marked_by=user["full_name"],
                                ))
                                imported += 1
                    session.commit()
                    st.success(f"Successfully imported {imported} records!")
                except Exception as e:
                    session.rollback()
                    st.error(f"Import failed: {e}")
                finally:
                    session.close()

with tab2:
    st.markdown("Download import templates with required columns:")
    for name, cols in import_types.items():
        template_df = pd.DataFrame(columns=cols)
        st.download_button(
            f"📋 {name} Template",
            export_dataframe_excel(template_df, name),
            file_name=f"{name.replace(' ', '_')}_template.xlsx",
            key=f"tpl_{name}",
        )
