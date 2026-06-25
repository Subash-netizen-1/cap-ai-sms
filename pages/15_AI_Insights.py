import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
from datetime import date, timedelta
from sqlalchemy import func
from ui.page_layout import setup_page
from ui.components import page_header
from database.models import Attendance, ExamResult, Fee, Student, Subject, AcademicRecord, get_session

user, theme = setup_page("AI Insights", "ai_insights", "🤖")
page_header("AI Insights", "Automated risk analysis and recommended actions")


def insight_card(title, description, risk_level, actions, trend=""):
    risk_class = {"High": "risk-high", "Medium": "risk-medium", "Low": "risk-low"}.get(risk_level, "risk-medium")
    risk_colors = {"High": "#ef4444", "Medium": "#f59e0b", "Low": "#10b981"}
    actions_html = "".join([f"<li>{a}</li>" for a in actions])
    st.markdown(f"""
    <div class="glass-card {risk_class}">
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <h4 style="margin:0;">{title}</h4>
            <span class="badge" style="background:rgba(0,0,0,0.1);color:{risk_colors.get(risk_level, '#64748b')};">{risk_level} Risk</span>
        </div>
        <p style="color:#64748b;margin:0.5rem 0;">{description}</p>
        {f'<p style="font-size:0.85rem;"><strong>Trend:</strong> {trend}</p>' if trend else ''}
        <p style="font-weight:600;margin-bottom:0.25rem;">Recommended Actions:</p>
        <ul style="margin:0;padding-left:1.25rem;">{actions_html}</ul>
    </div>
    """, unsafe_allow_html=True)


session = get_session()
insights = []

try:
    thirty_days = date.today() - timedelta(days=30)
    students = session.query(Student).filter(Student.status == "Active").all()

    for s in students:
        results = session.query(ExamResult).filter(
            ExamResult.student_id == s.id, ExamResult.marks_obtained.isnot(None)
        ).order_by(ExamResult.id.desc()).limit(3).all()
        if len(results) >= 2:
            recent = results[0].marks_obtained
            previous = results[1].marks_obtained
            if recent < previous - 10:
                insights.append({
                    "title": f"Declining Performance: {s.full_name}",
                    "description": f"Marks dropped from {previous:.0f} to {recent:.0f} ({previous - recent:.0f} point decline).",
                    "risk": "High" if recent < 50 else "Medium",
                    "actions": ["Schedule parent-teacher meeting", "Assign remedial sessions", "Review subject-specific weaknesses"],
                    "trend": "Downward ↓",
                })

        total_att = session.query(Attendance).filter(
            Attendance.student_id == s.id, Attendance.date >= thirty_days
        ).count()
        present = session.query(Attendance).filter(
            Attendance.student_id == s.id, Attendance.date >= thirty_days,
            Attendance.status == "Present"
        ).count()
        if total_att > 5:
            pct = (present / total_att) * 100
            if pct < 75:
                insights.append({
                    "title": f"Attendance Risk: {s.full_name}",
                    "description": f"Attendance at {pct:.1f}% over the last 30 days (below 75% threshold).",
                    "risk": "High" if pct < 60 else "Medium",
                    "actions": ["Send attendance alert to parent", "Counsel student", "Investigate absence patterns"],
                    "trend": f"{pct:.1f}% attendance",
                })

    fee_defaulters = session.query(Fee).filter(Fee.status.in_(["Pending", "Partial", "Overdue"])).all()
    for f in fee_defaulters[:10]:
        balance = f.amount_due - f.amount_paid
        if balance > 0 and f.student:
            insights.append({
                "title": f"Fee Follow-up: {f.student.full_name}",
                "description": f"Outstanding balance of ${balance:,.2f} (Status: {f.status}).",
                "risk": "High" if balance > f.amount_due * 0.5 else "Medium",
                "actions": ["Send fee reminder via SMS/Email", "Schedule payment plan discussion", "Flag for admin review"],
                "trend": f"${balance:,.2f} outstanding",
            })

    top_performers = session.query(
        Student.full_name, func.avg(ExamResult.marks_obtained).label("avg")
    ).join(ExamResult).group_by(Student.id).order_by(func.avg(ExamResult.marks_obtained).desc()).limit(5).all()
    for name, avg in top_performers:
        insights.append({
            "title": f"Top Performer: {name}",
            "description": f"Average exam score of {avg:.1f}% across all examinations.",
            "risk": "Low",
            "actions": ["Consider for merit scholarship", "Assign peer mentoring role", "Recommend advanced coursework"],
            "trend": f"{avg:.1f}% average ↑",
        })

    subject_perf = session.query(
        Subject.name, func.avg(AcademicRecord.score).label("avg")
    ).join(AcademicRecord).group_by(Subject.id).all()
    for name, avg in subject_perf:
        if avg and avg < 60:
            insights.append({
                "title": f"Subject Performance Alert: {name}",
                "description": f"Class average of {avg:.1f}% indicates difficulty across students.",
                "risk": "Medium",
                "actions": ["Review teaching methodology", "Provide supplementary materials", "Schedule extra classes"],
                "trend": f"{avg:.1f}% class average ↓",
            })
finally:
    session.close()

if insights:
    high = [i for i in insights if i["risk"] == "High"]
    medium = [i for i in insights if i["risk"] == "Medium"]
    low = [i for i in insights if i["risk"] == "Low"]

    c1, c2, c3 = st.columns(3)
    c1.metric("High Risk", len(high))
    c2.metric("Medium Risk", len(medium))
    c3.metric("Low Risk / Positive", len(low))

    filter_risk = st.multiselect("Filter by Risk", ["High", "Medium", "Low"], default=["High", "Medium", "Low"])
    for ins in insights:
        if ins["risk"] in filter_risk:
            insight_card(ins["title"], ins["description"], ins["risk"], ins["actions"], ins.get("trend", ""))
else:
    st.info("No insights generated yet. Add more student data to enable AI analysis.")
