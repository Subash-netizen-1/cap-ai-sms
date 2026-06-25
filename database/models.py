from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, Column, Date, DateTime, Float, ForeignKey, Integer,
    String, Text, create_engine, event,
)
from sqlalchemy.orm import DeclarativeBase, relationship, sessionmaker

from config import DATABASE_URL, DATA_DIR


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(30), nullable=False, default="Student")
    full_name = Column(String(150), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_login = Column(DateTime, nullable=True)

    student_profile = relationship("Student", back_populates="user", uselist=False)
    teacher_profile = relationship("Teacher", back_populates="user", uselist=False)
    parent_profile = relationship("Parent", back_populates="user", uselist=False)


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    student_id = Column(String(30), unique=True, nullable=False, index=True)
    admission_number = Column(String(30), unique=True, nullable=False)
    full_name = Column(String(150), nullable=False)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(20), nullable=True)
    blood_group = Column(String(10), nullable=True)
    email = Column(String(120), nullable=True)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    parent_name = Column(String(150), nullable=True)
    parent_phone = Column(String(20), nullable=True)
    parent_email = Column(String(120), nullable=True)
    class_name = Column(String(50), nullable=True)
    section = Column(String(20), nullable=True)
    academic_year = Column(String(20), nullable=True)
    photo_path = Column(String(255), nullable=True)
    status = Column(String(30), default="Active")
    admission_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="student_profile")
    attendance_records = relationship("Attendance", back_populates="student")
    fee_records = relationship("Fee", back_populates="student")
    exam_results = relationship("ExamResult", back_populates="student")
    documents = relationship("StudentDocument", back_populates="student")
    parent_links = relationship("ParentStudentLink", back_populates="student")


class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    employee_id = Column(String(30), unique=True, nullable=False)
    full_name = Column(String(150), nullable=False)
    email = Column(String(120), nullable=True)
    phone = Column(String(20), nullable=True)
    department = Column(String(100), nullable=True)
    qualification = Column(String(200), nullable=True)
    experience_years = Column(Integer, default=0)
    subjects_handled = Column(Text, nullable=True)
    status = Column(String(30), default="Active")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="teacher_profile")
    subject_assignments = relationship("TeacherSubject", back_populates="teacher")


class Parent(Base):
    __tablename__ = "parents"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(120), nullable=True)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    occupation = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="parent_profile")
    student_links = relationship("ParentStudentLink", back_populates="parent")


class ParentStudentLink(Base):
    __tablename__ = "parent_student_links"

    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey("parents.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    relationship_type = Column(String(50), default="Guardian")

    parent = relationship("Parent", back_populates="student_links")
    student = relationship("Student", back_populates="parent_links")


class AdmissionApplication(Base):
    __tablename__ = "admission_applications"

    id = Column(Integer, primary_key=True)
    application_number = Column(String(30), unique=True, nullable=False)
    full_name = Column(String(150), nullable=False)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(20), nullable=True)
    email = Column(String(120), nullable=True)
    phone = Column(String(20), nullable=True)
    class_applied = Column(String(50), nullable=True)
    academic_year = Column(String(20), nullable=True)
    status = Column(String(30), default="Pending")
    documents_verified = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    submitted_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    reviewed_at = Column(DateTime, nullable=True)


class StudentDocument(Base):
    __tablename__ = "student_documents"

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    doc_type = Column(String(50), nullable=False)
    file_path = Column(String(255), nullable=True)
    verified = Column(Boolean, default=False)
    uploaded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="documents")


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    date = Column(Date, nullable=False)
    status = Column(String(20), nullable=False)
    class_name = Column(String(50), nullable=True)
    section = Column(String(20), nullable=True)
    remarks = Column(String(200), nullable=True)
    marked_by = Column(String(100), nullable=True)

    student = relationship("Student", back_populates="attendance_records")


class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    class_name = Column(String(50), nullable=True)
    credits = Column(Integer, default=1)
    description = Column(Text, nullable=True)


class TeacherSubject(Base):
    __tablename__ = "teacher_subjects"

    id = Column(Integer, primary_key=True)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    class_name = Column(String(50), nullable=True)
    section = Column(String(20), nullable=True)

    teacher = relationship("Teacher", back_populates="subject_assignments")
    subject = relationship("Subject")


class AcademicRecord(Base):
    __tablename__ = "academic_records"

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    record_type = Column(String(30), nullable=False)
    title = Column(String(150), nullable=True)
    score = Column(Float, nullable=True)
    max_score = Column(Float, default=100)
    date = Column(Date, nullable=True)
    remarks = Column(Text, nullable=True)

    student = relationship("Student")
    subject = relationship("Subject")


class Exam(Base):
    __tablename__ = "exams"

    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False)
    exam_type = Column(String(50), nullable=True)
    class_name = Column(String(50), nullable=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=True)
    exam_date = Column(Date, nullable=True)
    max_marks = Column(Float, default=100)
    status = Column(String(30), default="Scheduled")
    published = Column(Boolean, default=False)


class ExamResult(Base):
    __tablename__ = "exam_results"

    id = Column(Integer, primary_key=True)
    exam_id = Column(Integer, ForeignKey("exams.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    marks_obtained = Column(Float, nullable=True)
    grade = Column(String(5), nullable=True)
    rank = Column(Integer, nullable=True)
    remarks = Column(Text, nullable=True)

    exam = relationship("Exam")
    student = relationship("Student", back_populates="exam_results")


class FeeStructure(Base):
    __tablename__ = "fee_structures"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    class_name = Column(String(50), nullable=True)
    academic_year = Column(String(20), nullable=True)
    amount = Column(Float, nullable=False)
    due_date = Column(Date, nullable=True)
    description = Column(Text, nullable=True)


class Fee(Base):
    __tablename__ = "fees"

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    fee_structure_id = Column(Integer, ForeignKey("fee_structures.id"), nullable=True)
    amount_due = Column(Float, nullable=False)
    amount_paid = Column(Float, default=0)
    due_date = Column(Date, nullable=True)
    payment_date = Column(Date, nullable=True)
    status = Column(String(30), default="Pending")
    payment_method = Column(String(50), nullable=True)
    transaction_id = Column(String(100), nullable=True)

    student = relationship("Student", back_populates="fee_records")
    fee_structure = relationship("FeeStructure")


class Timetable(Base):
    __tablename__ = "timetables"

    id = Column(Integer, primary_key=True)
    class_name = Column(String(50), nullable=False)
    section = Column(String(20), nullable=True)
    day_of_week = Column(String(15), nullable=False)
    period = Column(Integer, nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=True)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=True)
    room = Column(String(50), nullable=True)
    start_time = Column(String(10), nullable=True)
    end_time = Column(String(10), nullable=True)


class LibraryBook(Base):
    __tablename__ = "library_books"

    id = Column(Integer, primary_key=True)
    isbn = Column(String(30), nullable=True)
    title = Column(String(200), nullable=False)
    author = Column(String(150), nullable=True)
    category = Column(String(100), nullable=True)
    total_copies = Column(Integer, default=1)
    available_copies = Column(Integer, default=1)
    shelf_location = Column(String(50), nullable=True)


class LibraryTransaction(Base):
    __tablename__ = "library_transactions"

    id = Column(Integer, primary_key=True)
    book_id = Column(Integer, ForeignKey("library_books.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    issue_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=True)
    return_date = Column(Date, nullable=True)
    fine_amount = Column(Float, default=0)
    status = Column(String(30), default="Issued")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    notification_type = Column(String(50), nullable=True)
    target_role = Column(String(30), nullable=True)
    target_class = Column(String(50), nullable=True)
    channel = Column(String(30), default="In-App")
    sent_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    is_read = Column(Boolean, default=False)


def get_engine():
    connect_args = {}
    if DATABASE_URL.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)
    if DATABASE_URL.startswith("sqlite"):
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_conn, _):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    return engine


engine = get_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db():
    DATA_DIR.mkdir(exist_ok=True)
    Base.metadata.create_all(bind=engine)


def get_session():
    return SessionLocal()
