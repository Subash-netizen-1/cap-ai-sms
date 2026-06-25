import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

APP_TITLE = os.getenv("APP_TITLE", "CAP AI Student Management System")
APP_SECRET_KEY = os.getenv("APP_SECRET_KEY", "cap-ai-sms-dev-secret-change-in-production")
DB_TYPE = os.getenv("DB_TYPE", "sqlite")
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'cap_ai_sms.db'}")

LOGO_PATH = BASE_DIR / "assets" / "logo.png"
LOGO_SVG_PATH = BASE_DIR / "assets" / "logo.svg"

ROLES = ["Administrator", "Teacher", "Student", "Parent"]

ROLE_PERMISSIONS = {
    "Administrator": [
        "dashboard", "students", "admissions", "attendance", "academics",
        "examinations", "fees", "teachers", "parents", "communication",
        "timetable", "library", "reports", "import_export", "ai_insights", "settings",
    ],
    "Teacher": [
        "dashboard", "students", "attendance", "academics", "examinations",
        "communication", "timetable", "reports", "ai_insights",
    ],
    "Student": [
        "dashboard", "students", "attendance", "examinations", "fees",
        "communication", "timetable", "library",
    ],
    "Parent": [
        "dashboard", "students", "attendance", "examinations", "fees",
        "communication", "timetable", "ai_insights",
    ],
}
