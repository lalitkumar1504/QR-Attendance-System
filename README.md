# QR Attendance Management System

A QR Code Based Student Attendance Management System built using Python, FastAPI, and SQLite.

## Features

- Student Registration
- Student Database Management
- Unique QR Code Generation for Students
- QR Code Scanning for Attendance
- Automatic Attendance Recording
- Admin Login System
- Attendance Dashboard
- Total Students and Present/Absent Statistics
- Attendance Percentage Calculation
- Monthly Attendance Summary
- Attendance Records Table
- Search Students by Name or Roll Number
- Date-Based Attendance Filter
- Attendance Report Export to Excel

## Technologies Used

- Python
- FastAPI
- SQLite
- HTML
- CSS
- JavaScript
- QR Code
- OpenPyXL
- Jinja2 Templates

## Installation

Clone the repository:

```bash
git clone https://github.com/lalitkumar1504/QR-Attendance-System.git
```

Open the project folder:

```bash
cd QR-Attendance-System
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your required environment variables in a local `.env` file before starting the application.

## Run the Application

```bash
python -m uvicorn app.main:app --reload
```

Open in your browser:

- Login: http://127.0.0.1:8000/login-page
- Dashboard: http://127.0.0.1:8000/dashboard
- API Documentation: http://127.0.0.1:8000/docs

## Project Purpose

This project demonstrates practical skills in Python backend development, database management, QR code generation, attendance automation, and web application development.
## Dashboard Preview

![QR Attendance Dashboard](dashboard.png)
## Author

Lalit Kumar

GitHub: https://github.com/lalitkumar1504
