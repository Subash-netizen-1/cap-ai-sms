import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
from ui.page_layout import setup_page
from ui.components import page_header, status_badge
from database.models import Fee, FeeStructure, Student, get_session

user, theme = setup_page("Fees", "fees", "💰")
page_header("Fee Management", "Structure setup, collection, tracking, and analytics")

tab1, tab2, tab3, tab4 = st.tabs(["💵 Fee Structure", "💳 Collection", "📊 Tracking", "📈 Analytics"])

with tab1:
    with st.form("fee_structure"):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Fee Name")
            cls = st.selectbox("Class", ["Grade 9", "Grade 10", "Grade 11", "Grade 12"])
            amount = st.number_input("Amount ($)", min_value=0.0, step=100.0)
        with c2:
            year = st.text_input("Academic Year", "2024-2025")
            due = st.date_input("Due Date")
            desc = st.text_area("Description")
        if st.form_submit_button("Create Fee Structure"):
            session = get_session()
            try:
                session.add(FeeStructure(name=name, class_name=cls, academic_year=year, amount=amount, due_date=due, description=desc))
                session.commit()
                st.success("Fee structure created!")
                st.rerun()
            finally:
                session.close()

    session = get_session()
    try:
        structures = session.query(FeeStructure).all()
        st.dataframe(pd.DataFrame([{
            "Name": f.name, "Class": f.class_name, "Year": f.academic_year,
            "Amount": f.amount, "Due Date": f.due_date,
        } for f in structures]), use_container_width=True, hide_index=True)
    finally:
        session.close()

with tab2:
    st_id = st.text_input("Student ID")
    session = get_session()
    try:
        structures = session.query(FeeStructure).all()
    finally:
        session.close()
    fs_sel = st.selectbox("Fee Structure", [f"{f.name} - {f.class_name} (${f.amount})" for f in structures])

    c1, c2 = st.columns(2)
    with c1:
        amount_paid = st.number_input("Amount Paid", min_value=0.0)
    with c2:
        payment_method = st.selectbox("Payment Method", ["Cash", "Online", "Cheque", "Card"])

    if st.button("Record Payment", type="primary") and st_id:
        session = get_session()
        try:
            student = session.query(Student).filter_by(student_id=st_id).first()
            fs = structures[[f"{f.name} - {f.class_name} (${f.amount})" for f in structures].index(fs_sel)]
            if not student:
                st.error("Student not found.")
            else:
                status = "Paid" if amount_paid >= fs.amount else ("Partial" if amount_paid > 0 else "Pending")
                session.add(Fee(
                    student_id=student.id, fee_structure_id=fs.id,
                    amount_due=fs.amount, amount_paid=amount_paid,
                    due_date=fs.due_date, payment_date=date.today() if amount_paid > 0 else None,
                    status=status, payment_method=payment_method if amount_paid > 0 else None,
                    transaction_id=f"TXN{date.today().strftime('%Y%m%d')}{student.id}" if amount_paid > 0 else None,
                ))
                session.commit()
                st.success(f"Payment recorded. Status: {status}")
        finally:
            session.close()

    st.markdown("---")
    st.markdown("**Online Payment Integration**")
    st.info("Payment gateway integration placeholder — configure Stripe/Razorpay/PayPal in Settings.")

with tab3:
    filter_status = st.multiselect("Filter Status", ["Pending", "Partial", "Paid", "Overdue"], default=["Pending", "Partial"])
    session = get_session()
    try:
        fees = session.query(Fee).filter(Fee.status.in_(filter_status)).all()
        df = pd.DataFrame([{
            "Student": f.student.full_name if f.student else "",
            "Student ID": f.student.student_id if f.student else "",
            "Due": f.amount_due, "Paid": f.amount_paid,
            "Balance": f.amount_due - f.amount_paid,
            "Status": f.status, "Due Date": f.due_date,
        } for f in fees])
    finally:
        session.close()
    st.dataframe(df, use_container_width=True, hide_index=True)

with tab4:
    session = get_session()
    try:
        fees = session.query(Fee).all()
        if fees:
            df = pd.DataFrame([{
                "Status": f.status, "Amount Due": f.amount_due, "Amount Paid": f.amount_paid,
                "Class": f.student.class_name if f.student else "Unknown",
            } for f in fees])

            col1, col2 = st.columns(2)
            with col1:
                status_counts = df.groupby("Status").size().reset_index(name="Count")
                fig = px.pie(status_counts, values="Count", names="Status", hole=0.4,
                             color_discrete_sequence=["#10b981", "#f59e0b", "#ef4444", "#4a90d9"],
                             template="plotly_dark" if theme == "dark" else "plotly_white")
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                revenue = df.groupby("Class")["Amount Paid"].sum().reset_index()
                fig2 = px.bar(revenue, x="Class", y="Amount Paid", color="Amount Paid",
                              color_continuous_scale="Greens",
                              template="plotly_dark" if theme == "dark" else "plotly_white")
                st.plotly_chart(fig2, use_container_width=True)

            st.metric("Total Revenue Collected", f"${df['Amount Paid'].sum():,.2f}")
            st.metric("Outstanding Amount", f"${(df['Amount Due'] - df['Amount Paid']).sum():,.2f}")
    finally:
        session.close()
