# Cyber Crime Portal
**Flask + SQLite/MySQL + Bootstrap | Minor Project**

## Modules
- **Citizen Module** — Register, file complaints, track status
- **Admin Module** — Manage complaints, update status, view citizens

## Quick Start
```bash
pip install -r requirements.txt
python app.py
```
Visit: http://localhost:5000

## Login Credentials
| Role   | Email                        | Password |
|--------|------------------------------|----------|
| Admin  | admin@cybercrime.gov.in      | admin123 |
| Citizen| Register via /register       | —        |

## For MySQL (Production)
1. Run `schema_mysql.sql` in MySQL
2. Update `config.py` with your DB credentials
3. Install `flask-mysqldb` and update `app.py` DB calls

## Project Structure
```
cybercrime_portal/
├── app.py              ← Main Flask application
├── config.py           ← Configuration (MySQL settings)
├── requirements.txt
├── schema_mysql.sql    ← MySQL schema for production
├── templates/
│   ├── base.html       ← Base layout with sidebar
│   ├── index.html      ← Landing page
│   ├── login.html
│   ├── register.html
│   ├── citizen/
│   │   ├── dashboard.html
│   │   ├── new_complaint.html
│   │   └── view_complaint.html
│   └── admin/
│       ├── dashboard.html
│       ├── view_complaint.html
│       └── citizens.html
└── uploads/            ← Evidence file uploads
```
