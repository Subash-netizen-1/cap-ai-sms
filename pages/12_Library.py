import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
from datetime import date, timedelta
from ui.page_layout import setup_page
from ui.components import page_header
from database.models import LibraryBook, LibraryTransaction, Student, get_session

user, theme = setup_page("Library", "library", "📖")
page_header("Library Management", "Book catalog, issue/return tracking, and fines")

tab1, tab2, tab3 = st.tabs(["📚 Catalog", "📤 Issue/Return", "💰 Fines"])

with tab1:
    with st.form("add_book"):
        c1, c2 = st.columns(2)
        with c1:
            title = st.text_input("Title *")
            author = st.text_input("Author")
            isbn = st.text_input("ISBN")
        with c2:
            category = st.selectbox("Category", ["Science", "Computer Science", "Literature", "Reference", "Other"])
            copies = st.number_input("Total Copies", min_value=1, value=1)
            shelf = st.text_input("Shelf Location")
        if st.form_submit_button("Add Book"):
            session = get_session()
            try:
                session.add(LibraryBook(
                    title=title, author=author, isbn=isbn, category=category,
                    total_copies=copies, available_copies=copies, shelf_location=shelf,
                ))
                session.commit()
                st.success("Book added!")
                st.rerun()
            finally:
                session.close()

    session = get_session()
    try:
        books = session.query(LibraryBook).all()
        st.dataframe(pd.DataFrame([{
            "ISBN": b.isbn, "Title": b.title, "Author": b.author,
            "Category": b.category, "Total": b.total_copies,
            "Available": b.available_copies, "Shelf": b.shelf_location,
        } for b in books]), use_container_width=True, hide_index=True)
    finally:
        session.close()

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Issue Book**")
        session = get_session()
        try:
            books = session.query(LibraryBook).filter(LibraryBook.available_copies > 0).all()
            students = session.query(Student).filter(Student.status == "Active").all()
        finally:
            session.close()
        book_sel = st.selectbox("Book", [f"{b.title} ({b.available_copies} available)" for b in books], key="issue_book")
        stu_sel = st.selectbox("Student", [f"{s.full_name} ({s.student_id})" for s in students], key="issue_stu")
        due = st.date_input("Due Date", value=date.today() + timedelta(days=14))
        if st.button("Issue Book", key="btn_issue") and books:
            book = books[[f"{b.title} ({b.available_copies} available)" for b in books].index(book_sel)]
            student = students[[f"{s.full_name} ({s.student_id})" for s in students].index(stu_sel)]
            session = get_session()
            try:
                session.add(LibraryTransaction(
                    book_id=book.id, student_id=student.id,
                    issue_date=date.today(), due_date=due, status="Issued",
                ))
                b = session.query(LibraryBook).get(book.id)
                b.available_copies -= 1
                session.commit()
                st.success("Book issued!")
                st.rerun()
            finally:
                session.close()

    with c2:
        st.markdown("**Return Book**")
        session = get_session()
        try:
            active = session.query(LibraryTransaction).filter(LibraryTransaction.status == "Issued").all()
        finally:
            session.close()
        if active:
            tx_sel = st.selectbox("Active Issues", [
                f"{t.book.title} → {t.student.full_name}" for t in active
            ])
            if st.button("Return Book", key="btn_return"):
                tx = active[[f"{t.book.title} → {t.student.full_name}" for t in active].index(tx_sel)]
                session = get_session()
                try:
                    t = session.query(LibraryTransaction).get(tx.id)
                    t.return_date = date.today()
                    t.status = "Returned"
                    if t.due_date and date.today() > t.due_date:
                        days_late = (date.today() - t.due_date).days
                        t.fine_amount = days_late * 1.0
                    book = session.query(LibraryBook).get(t.book_id)
                    book.available_copies += 1
                    session.commit()
                    st.success(f"Returned! Fine: ${t.fine_amount:.2f}")
                    st.rerun()
                finally:
                    session.close()

with tab3:
    session = get_session()
    try:
        fines = session.query(LibraryTransaction).filter(LibraryTransaction.fine_amount > 0).all()
        st.dataframe(pd.DataFrame([{
            "Student": t.student.full_name, "Book": t.book.title,
            "Fine": f"${t.fine_amount:.2f}", "Status": t.status,
        } for t in fines]), use_container_width=True, hide_index=True)
    finally:
        session.close()
