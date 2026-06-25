from datetime import date, datetime, timedelta

from sqlalchemy.orm import Session

from auth.auth import create_user, hash_password
from database.models import (
    AcademicRecord, AdmissionApplication, Attendance, Exam, ExamResult,
    Fee, FeeStructure, LibraryBook, LibraryTransaction, Notification,
    Parent, ParentStudentLink, Student, StudentDocument, Subject,
    Teacher, TeacherSubject, Timetable, User,
)


def seed_database(session: Session):
    if session.query(User).filter_by(username="admin").first():
        return False

    admin = create_user(session, "admin", "admin@capai.edu", "admin123", "Administrator", "System Administrator")
    teacher_user = create_user(session, "teacher1", "teacher@capai.edu", "teacher123", "Teacher", "Dr. Sarah Johnson")
    student_user = create_user(session, "student1", "student@capai.edu", "student123", "Student", "Alex Thompson")
    parent_user = create_user(session, "parent1", "parent@capai.edu", "parent123", "Parent", "Robert Thompson")

    teacher = Teacher(
        user_id=teacher_user.id, employee_id="TCH001", full_name="Dr. Sarah Johnson",
        email="teacher@capai.edu", phone="+1-555-0101", department="Science",
        qualification="Ph.D. Physics", experience_years=12,
        subjects_handled="Physics, Mathematics",
    )
    session.add(teacher)
    session.flush()

    classes = [
        ("Grade 10", "A"), ("Grade 10", "B"), ("Grade 11", "A"),
        ("Grade 12", "A"), ("Grade 9", "A"),
    ]
    first_names = ["Alex", "Emma", "James", "Sophia", "Michael", "Olivia", "William", "Ava",
                   "Benjamin", "Isabella", "Lucas", "Mia", "Henry", "Charlotte", "Daniel"]
    last_names = ["Thompson", "Martinez", "Anderson", "Taylor", "Wilson", "Brown", "Davis", "Miller"]

    students = []
    for i in range(1, 51):
        cls, sec = classes[(i - 1) % len(classes)]
        fname = first_names[(i - 1) % len(first_names)]
        lname = last_names[(i - 1) % len(last_names)]
        st = Student(
            student_id=f"STU{i:04d}",
            admission_number=f"ADM2024{i:04d}",
            full_name=f"{fname} {lname}",
            date_of_birth=date(2008 + (i % 5), (i % 12) + 1, min((i % 28) + 1, 28)),
            gender="Male" if i % 2 else "Female",
            blood_group=["A+", "B+", "O+", "AB+"][i % 4],
            email=f"student{i}@capai.edu",
            phone=f"+1-555-{1000 + i:04d}",
            address=f"{100 + i} Education Lane, Campus City",
            parent_name=f"Parent of {fname}",
            parent_phone=f"+1-555-{2000 + i:04d}",
            parent_email=f"parent{i}@email.com",
            class_name=cls, section=sec,
            academic_year="2024-2025",
            status="Active" if i <= 45 else ("Graduated" if i <= 48 else "Inactive"),
            admission_date=date(2024, 6, 1) + timedelta(days=i),
        )
        if i == 1:
            st.user_id = student_user.id
        students.append(st)
    session.add_all(students)
    session.flush()

    parent = Parent(
        user_id=parent_user.id, full_name="Robert Thompson",
        email="parent@capai.edu", phone="+1-555-2001",
        address="101 Education Lane", occupation="Engineer",
    )
    session.add(parent)
    session.flush()
    session.add(ParentStudentLink(parent_id=parent.id, student_id=students[0].id, relationship_type="Father"))

    subjects_data = [
        ("PHY101", "Physics", "Grade 10"), ("MAT101", "Mathematics", "Grade 10"),
        ("CHE101", "Chemistry", "Grade 10"), ("ENG101", "English", "Grade 10"),
        ("BIO101", "Biology", "Grade 11"), ("CS101", "Computer Science", "Grade 11"),
        ("HIS101", "History", "Grade 12"), ("ECO101", "Economics", "Grade 12"),
    ]
    subjects = []
    for code, name, cls in subjects_data:
        sub = Subject(code=code, name=name, class_name=cls, credits=4)
        subjects.append(sub)
    session.add_all(subjects)
    session.flush()

    for sub in subjects[:2]:
        session.add(TeacherSubject(teacher_id=teacher.id, subject_id=sub.id, class_name=sub.class_name, section="A"))

    today = date.today()
    for st in students:
        for d in range(30):
            att_date = today - timedelta(days=d)
            if att_date.weekday() >= 5:
                continue
            status = "Present" if (st.id + d) % 10 != 0 else "Absent"
            session.add(Attendance(
                student_id=st.id, date=att_date, status=status,
                class_name=st.class_name, section=st.section, marked_by="Dr. Sarah Johnson",
            ))

    fee_structures = [
        FeeStructure(name="Tuition Fee", class_name="Grade 10", academic_year="2024-2025", amount=5000, due_date=date(2024, 9, 1)),
        FeeStructure(name="Lab Fee", class_name="Grade 10", academic_year="2024-2025", amount=500, due_date=date(2024, 9, 15)),
        FeeStructure(name="Tuition Fee", class_name="Grade 11", academic_year="2024-2025", amount=5500, due_date=date(2024, 9, 1)),
    ]
    session.add_all(fee_structures)
    session.flush()

    for st in students[:40]:
        for fs in fee_structures:
            if fs.class_name == st.class_name:
                paid = 5000 if st.id % 5 != 0 else 2500
                status = "Paid" if paid >= fs.amount else ("Partial" if paid > 0 else "Pending")
                session.add(Fee(
                    student_id=st.id, fee_structure_id=fs.id,
                    amount_due=fs.amount, amount_paid=min(paid, fs.amount),
                    due_date=fs.due_date,
                    payment_date=date(2024, 8, 15) if status == "Paid" else None,
                    status=status, payment_method="Online" if status == "Paid" else None,
                ))

    exams = [
        Exam(name="Mid-Term Physics", exam_type="Mid-Term", class_name="Grade 10", subject_id=subjects[0].id,
             exam_date=today + timedelta(days=14), max_marks=100, status="Scheduled"),
        Exam(name="Final Mathematics", exam_type="Final", class_name="Grade 10", subject_id=subjects[1].id,
             exam_date=today - timedelta(days=30), max_marks=100, status="Completed", published=True),
        Exam(name="Unit Test Chemistry", exam_type="Unit Test", class_name="Grade 10", subject_id=subjects[2].id,
             exam_date=today + timedelta(days=7), max_marks=50, status="Scheduled"),
    ]
    session.add_all(exams)
    session.flush()

    grades = ["A+", "A", "B+", "B", "C", "D"]
    for st in students[:20]:
        if st.class_name == "Grade 10":
            marks = 60 + (st.id * 3) % 40
            session.add(ExamResult(
                exam_id=exams[1].id, student_id=st.id,
                marks_obtained=marks, grade=grades[min(marks // 15, 5)],
            ))

    for st in students[:15]:
        for sub in subjects[:3]:
            session.add(AcademicRecord(
                student_id=st.id, subject_id=sub.id, record_type="Assignment",
                title=f"{sub.name} Assignment 1", score=70 + (st.id + sub.id) % 30,
                max_score=100, date=today - timedelta(days=10),
            ))

    for i in range(3):
        session.add(AdmissionApplication(
            application_number=f"APP2025{i+1:04d}",
            full_name=f"New Applicant {i+1}",
            date_of_birth=date(2010, 3, 15),
            gender="Male" if i % 2 else "Female",
            email=f"applicant{i+1}@email.com",
            phone=f"+1-555-300{i}",
            class_applied="Grade 10",
            academic_year="2025-2026",
            status=["Pending", "Under Review", "Approved"][i],
        ))

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    for day_idx, day in enumerate(days):
        for period in range(1, 7):
            sub = subjects[period % len(subjects)]
            session.add(Timetable(
                class_name="Grade 10", section="A", day_of_week=day, period=period,
                subject_id=sub.id, teacher_id=teacher.id,
                room=f"Room {100 + period}", start_time=f"{8 + period}:00", end_time=f"{8 + period}:45",
            ))

    books = [
        LibraryBook(isbn="978-0134685991", title="Effective Python", author="Brett Slatkin", category="Computer Science", total_copies=5, available_copies=3),
        LibraryBook(isbn="978-0132350884", title="Clean Code", author="Robert Martin", category="Computer Science", total_copies=3, available_copies=2),
        LibraryBook(isbn="978-0140283334", title="Physics for Scientists", author="Serway", category="Science", total_copies=10, available_copies=7),
    ]
    session.add_all(books)
    session.flush()
    session.add(LibraryTransaction(
        book_id=books[0].id, student_id=students[0].id,
        issue_date=today - timedelta(days=5), due_date=today + timedelta(days=9), status="Issued",
    ))

    notifications = [
        Notification(title="Fee Reminder", message="Term 2 fees due by end of month.", notification_type="Fee Reminder", target_role="Parent", channel="Email"),
        Notification(title="Exam Schedule Published", message="Mid-term exam schedule is now available.", notification_type="Exam Notification", target_role="Student", channel="In-App"),
        Notification(title="Attendance Alert", message="Students below 75% attendance flagged.", notification_type="Attendance Alert", target_role="Teacher", channel="SMS"),
    ]
    session.add_all(notifications)

    session.commit()
    return True
