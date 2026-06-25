# CAP AI — Student Management System

Enterprise-grade Student Information System (SIS) built with Streamlit for schools, colleges, universities, and training institutes.

## Features

- **Role-based authentication** — Administrator, Teacher, Student, Parent
- **Executive dashboard** — KPI cards, enrollment trends, attendance analytics, fee collection, performance charts
- **Student management** — CRUD, search, profiles, document uploads
- **Admission workflow** — Online applications, approval, auto-registration
- **Attendance** — Daily/bulk entry, reports, defaulter tracking, analytics
- **Academics & examinations** — Subjects, marks, grades, result publication
- **Fee management** — Structure setup, collection, tracking, revenue analytics
- **Teachers, parents, communication, timetable, library**
- **Reports** — Excel, PDF, CSV export with CAP AI branding
- **Import/Export** — Bulk data with validation
- **AI Insights** — Performance, attendance, and fee risk analysis
- **Light & dark themes** with glassmorphism UI

## Quick Start

```bash
cd C:\Users\Admin\Projects\cap-ai-sms
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Demo Accounts

| Role          | Username  | Password    |
|---------------|-----------|-------------|
| Administrator | admin     | admin123    |
| Teacher       | teacher1  | teacher123  |
| Student       | student1  | student123  |
| Parent        | parent1   | parent123   |

## Database

SQLite is used by default. For PostgreSQL or MySQL, copy `.env.example` to `.env` and set:

```
DB_TYPE=postgresql
DATABASE_URL=postgresql://user:password@localhost:5432/cap_ai_sms
```

## Branding

Place your institution logo at `assets/logo.png`. An SVG fallback is included. The logo appears on the login page, sidebar, dashboard header, and PDF exports.

## Project Structure

```
cap-ai-sms/
├── app.py              # Main entry point
├── config.py           # App configuration
├── assets/             # Logo and static assets
├── auth/               # Authentication module
├── database/           # SQLAlchemy models
├── pages/              # Streamlit multi-page modules
├── ui/                 # Theme and UI components
└── utils/              # Analytics, export, seed data
```

## Tech Stack

Streamlit · Python · SQLAlchemy · PostgreSQL/MySQL/SQLite · Pandas · Plotly · AgGrid · OpenPyXL · ReportLab · bcrypt
