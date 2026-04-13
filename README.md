# Placement Portal Application V1

A full-featured campus placement management web application built with **Flask**, **Jinja2**, **Bootstrap 5**, and **SQLite**.

---

## Quick Start

```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # macOS / Linux
venv\Scripts\activate             # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python app.py
```

Then open your browser at **http://127.0.0.1:5000**

---

## Default Admin Credentials (pre-seeded automatically)

| Field    | Value       |
|----------|-------------|
| Username | `admin`     |
| Password | `admin123`  |

---

## Project Structure

```
placement_portal/
├── app.py                    # Flask app factory, DB init, admin seeding
├── models.py                 # All SQLAlchemy models (5 tables)
├── config.py                 # App configuration (SECRET_KEY, DB URI, uploads)
├── requirements.txt          # All Python dependencies (pinned)
├── README.md
│
├── routes/
│   ├── __init__.py
│   ├── auth.py               # Login, Register (Student/Company), Logout
│   ├── admin.py              # Admin dashboard, company/student/drive management
│   ├── company.py            # Company dashboard, drive CRUD, applicant management
│   ├── student.py            # Student dashboard, browse drives, apply, profile
│   └── api.py                # REST API endpoints (Flask-RESTful, JSON responses)
│
├── templates/
│   ├── base.html             # Base layout (navbar, flash messages, Bootstrap 5)
│   ├── auth/
│   │   ├── login.html
│   │   ├── register_student.html
│   │   └── register_company.html
│   ├── admin/
│   │   ├── dashboard.html    # Stats cards + ChartJS charts
│   │   ├── companies.html
│   │   ├── students.html
│   │   ├── edit_student.html
│   │   ├── drives.html
│   │   ├── applications.html
│   │   └── search.html
│   ├── company/
│   │   ├── dashboard.html
│   │   ├── drives.html
│   │   ├── drive_form.html   # Create / Edit drive (dual-purpose)
│   │   ├── applicants.html
│   │   └── edit_profile.html
│   └── student/
│       ├── dashboard.html
│       ├── drives.html
│       ├── applications.html
│       └── profile.html
│
├── static/
│   ├── css/
│   │   └── style.css         # Custom CSS (Bootstrap overrides, stat cards, badges)
│   └── uploads/
│       └── resumes/          # Student resume uploads (auto-created)
│
└── instance/
    └── placement.db          # SQLite database (auto-created on first run)
```

---

## Database Schema

| Table | Key Fields |
|-------|-----------|
| `user` | id, username, email, password_hash, role, is_blacklisted |
| `student` | id, user_id (FK), name, roll_no, branch, cgpa, phone, resume |
| `company` | id, user_id (FK), company_name, hr_name, website, approval_status |
| `placement_drive` | id, company_id (FK), job_title, eligibility_cgpa, deadline, status |
| `application` | id, student_id (FK), drive_id (FK), status, applied_at — **UNIQUE (student_id, drive_id)** |

---

## REST API Endpoints

All endpoints return JSON. Base URL: `http://127.0.0.1:5000/api`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/students` | List all students |
| GET | `/api/students/<id>` | Student detail + applications |
| GET | `/api/companies` | List all companies |
| GET | `/api/companies/<id>` | Company detail + drives |
| GET | `/api/drives` | List all placement drives |
| GET | `/api/drives/<id>` | Drive detail + applicant count |
| GET | `/api/applications` | List all applications |
| GET | `/api/applications/<id>` | Application detail |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Flask 3.0.3 |
| Auth | Flask-Login 0.6.3 |
| ORM | Flask-SQLAlchemy 3.1.1 / SQLAlchemy 2.0 |
| REST API | Flask-RESTful 0.3.10 |
| Frontend | Jinja2 3.1.6 + Bootstrap 5.3 (CDN) |
| Database | SQLite (auto-created via SQLAlchemy) |
| Charts | ChartJS 4.4 (CDN, admin dashboard only) |

---

## User Roles & Flow

1. **Admin** (pre-seeded) → Approve/Reject companies & drives → Manage all data
2. **Company** → Register → Await admin approval → Login → Post drives → View applicants → Update status
3. **Student** → Register → Login → Browse approved drives → Apply → Track status

---

## Notes

- The SQLite DB (`instance/placement.db`) is **created automatically** on first run — no manual DB setup needed.
- Resume files are stored in `static/uploads/resumes/` (auto-created).
- JS is used **only** for the optional ChartJS charts on the admin dashboard — all core functionality is pure server-side.
- No other CSS framework is used besides Bootstrap 5 (CDN).
