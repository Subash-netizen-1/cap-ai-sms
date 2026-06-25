import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
from ui.page_layout import setup_page
from ui.components import page_header
from database.models import Parent, ParentStudentLink, Student, get_session

user, theme = setup_page("Parents", "parents", "👪")
page_header("Parent Management", "Profiles, student linking, and communication portal")

tab1, tab2, tab3 = st.tabs(["📋 Parent Profiles", "➕ Add Parent", "🔗 Student Linking"])

with tab1:
    session = get_session()
    try:
        parents = session.query(Parent).all()
        for p in parents:
            links = session.query(ParentStudentLink).filter_by(parent_id=p.id).all()
            children = ", ".join([l.student.full_name for l in links if l.student]) or "None"
            with st.expander(f"{p.full_name} — {p.phone or 'No phone'}"):
                st.write(f"**Email:** {p.email}")
                st.write(f"**Occupation:** {p.occupation}")
                st.write(f"**Address:** {p.address}")
                st.write(f"**Linked Students:** {children}")
    finally:
        session.close()

with tab2:
    with st.form("add_parent"):
        c1, c2 = st.columns(2)
        with c1:
            full_name = st.text_input("Full Name *")
            email = st.text_input("Email")
            phone = st.text_input("Phone")
        with c2:
            occupation = st.text_input("Occupation")
            address = st.text_area("Address")
        if st.form_submit_button("Add Parent"):
            session = get_session()
            try:
                session.add(Parent(full_name=full_name, email=email, phone=phone, occupation=occupation, address=address))
                session.commit()
                st.success("Parent added!")
                st.rerun()
            finally:
                session.close()

with tab3:
    session = get_session()
    try:
        parents = session.query(Parent).all()
        students = session.query(Student).filter(Student.status == "Active").all()
    finally:
        session.close()

    with st.form("link_student"):
        p_sel = st.selectbox("Parent", [p.full_name for p in parents])
        s_sel = st.selectbox("Student", [f"{s.full_name} ({s.student_id})" for s in students])
        rel = st.selectbox("Relationship", ["Father", "Mother", "Guardian", "Other"])
        if st.form_submit_button("Link"):
            pid = parents[[p.full_name for p in parents].index(p_sel)].id
            sid = students[[f"{s.full_name} ({s.student_id})" for s in students].index(s_sel)].id
            session = get_session()
            try:
                existing = session.query(ParentStudentLink).filter_by(parent_id=pid, student_id=sid).first()
                if existing:
                    st.warning("Already linked.")
                else:
                    session.add(ParentStudentLink(parent_id=pid, student_id=sid, relationship_type=rel))
                    session.commit()
                    st.success("Linked!")
                    st.rerun()
            finally:
                session.close()

    st.markdown("---")
    st.markdown("**Communication Portal**")
    st.info("Parents receive notifications about attendance, fees, and exam results via the Communication Center.")
