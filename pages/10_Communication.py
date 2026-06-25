import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
from datetime import datetime
from ui.page_layout import setup_page
from ui.components import page_header
from database.models import Notification, get_session

user, theme = setup_page("Communication", "communication", "📢")
page_header("Communication Center", "Announcements, notifications, SMS and email integration")

tab1, tab2 = st.tabs(["📢 Send Notification", "📋 History"])

with tab1:
    with st.form("send_notification"):
        title = st.text_input("Title *")
        message = st.text_area("Message *")
        c1, c2, c3 = st.columns(3)
        with c1:
            ntype = st.selectbox("Type", ["Announcement", "Fee Reminder", "Attendance Alert", "Exam Notification", "Circular"])
        with c2:
            target_role = st.selectbox("Target Role", ["All", "Administrator", "Teacher", "Student", "Parent"])
        with c3:
            channel = st.selectbox("Channel", ["In-App", "Email", "SMS", "Email + SMS"])
        target_class = st.selectbox("Target Class (optional)", ["All", "Grade 9", "Grade 10", "Grade 11", "Grade 12"])

        if st.form_submit_button("Send", type="primary"):
            if not title or not message:
                st.error("Title and message are required.")
            else:
                session = get_session()
                try:
                    session.add(Notification(
                        title=title, message=message, notification_type=ntype,
                        target_role=None if target_role == "All" else target_role,
                        target_class=None if target_class == "All" else target_class,
                        channel=channel,
                    ))
                    session.commit()
                    st.success(f"Notification sent via {channel}!")
                finally:
                    session.close()

    st.markdown("---")
    st.markdown("**Integration Status**")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("📧 **Email:** Configure SMTP in Settings")
    with c2:
        st.markdown("📱 **SMS:** Configure Twilio/SMS gateway in Settings")

with tab2:
    session = get_session()
    try:
        notifications = session.query(Notification).order_by(Notification.sent_at.desc()).all()
        df = pd.DataFrame([{
            "Title": n.title, "Type": n.notification_type, "Channel": n.channel,
            "Target": n.target_role or "All", "Class": n.target_class or "All",
            "Sent": n.sent_at.strftime("%Y-%m-%d %H:%M") if n.sent_at else "",
        } for n in notifications])
    finally:
        session.close()
    st.dataframe(df, use_container_width=True, hide_index=True)
