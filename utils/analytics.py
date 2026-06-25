from datetime import date, timedelta

import pandas as pd
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import (
    AdmissionApplication, Attendance, Exam, ExamResult, Fee,
    Student, Teacher,
)


def get_dashboard_kpis(session: Session) -> dict:
    total_students = session.query(Student).count()
    active_students = session.query(Student).filter(Student.status == "Active").count()
    teachers = session.query(Teacher).filter(Teacher.status == "Active").count()
    graduated = session.query(Student).filter(Student.status == "Graduated").count()
    new_admissions = session.query(AdmissionApplication).filter(
        AdmissionApplication.status.in_(["Pending", "Under Review", "Approved"])
    ).count()
    upcoming_exams = session.query(Exam).filter(
        Exam.exam_date >= date.today(), Exam.status == "Scheduled"
    ).count()

    thirty_days_ago = date.today() - timedelta(days=30)
    att_stats = session.query(
        Attendance.status, func.count(Attendance.id)
    ).filter(Attendance.date >= thirty_days_ago).group_by(Attendance.status).all()
    att_dict = dict(att_stats)
    total_att = sum(att_dict.values()) or 1
    attendance_pct = round((att_dict.get("Present", 0) / total_att) * 100, 1)

    pending_fees = session.query(Fee).filter(Fee.status.in_(["Pending", "Partial", "Overdue"])).count()

    return {
        "total_students": total_students,
        "active_students": active_students,
        "teachers": teachers,
        "attendance_pct": attendance_pct,
        "pending_fees": pending_fees,
        "upcoming_exams": upcoming_exams,
        "new_admissions": new_admissions,
        "graduated": graduated,
    }


def get_enrollment_trends(session: Session) -> pd.DataFrame:
    students = session.query(Student.admission_date, Student.status).all()
    if not students:
        return pd.DataFrame(columns=["month", "count"])
    df = pd.DataFrame([{"month": s.admission_date.strftime("%Y-%m") if s.admission_date else "Unknown", "status": s.status} for s in students])
    monthly = df.groupby("month").size().reset_index(name="count")
    return monthly.sort_values("month")


def get_attendance_analytics(session: Session) -> pd.DataFrame:
    thirty_days = date.today() - timedelta(days=30)
    records = session.query(Attendance.date, Attendance.status).filter(Attendance.date >= thirty_days).all()
    if not records:
        return pd.DataFrame(columns=["date", "present", "absent"])
    df = pd.DataFrame([{"date": r.date, "status": r.status} for r in records])
    pivot = df.groupby(["date", "status"]).size().unstack(fill_value=0).reset_index()
    if "Present" not in pivot.columns:
        pivot["Present"] = 0
    if "Absent" not in pivot.columns:
        pivot["Absent"] = 0
    return pivot


def get_class_distribution(session: Session) -> pd.DataFrame:
    rows = session.query(Student.class_name, Student.section, func.count(Student.id)).group_by(
        Student.class_name, Student.section
    ).all()
    return pd.DataFrame([{"class": f"{r[0]} - {r[1]}", "students": r[2]} for r in rows])


def get_fee_collection_trends(session: Session) -> pd.DataFrame:
    fees = session.query(Fee.payment_date, Fee.amount_paid, Fee.status).filter(Fee.amount_paid > 0).all()
    if not fees:
        return pd.DataFrame(columns=["month", "collected"])
    df = pd.DataFrame([{
        "month": f.payment_date.strftime("%Y-%m") if f.payment_date else "Pending",
        "collected": f.amount_paid,
    } for f in fees])
    return df.groupby("month")["collected"].sum().reset_index()


def get_performance_analysis(session: Session) -> pd.DataFrame:
    results = session.query(
        ExamResult.marks_obtained, Exam.name
    ).join(Exam).filter(ExamResult.marks_obtained.isnot(None)).all()
    if not results:
        return pd.DataFrame(columns=["exam", "avg_marks"])
    df = pd.DataFrame([{"exam": r.name, "marks": r.marks_obtained} for r in results])
    return df.groupby("exam")["marks"].mean().reset_index(name="avg_marks")
