
import json
import sqlite3
from datetime import date

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app.database import get_connection, init_db
from app.qr import generate_student_qr

from openpyxl import Workbook
from fastapi.responses import FileResponse
from pathlib import Path

import os

from dotenv import load_dotenv
from pwdlib import PasswordHash
from starlette.middleware.sessions import SessionMiddleware
from fastapi import Request

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH")

if not all([SECRET_KEY, ADMIN_USERNAME, ADMIN_PASSWORD_HASH]):
    raise RuntimeError("Admin environment variables missing!")

password_hash = PasswordHash.recommended()

app = FastAPI(
    title="QR Attendance System",
    description="Student QR Code Attendance Management System",
    version="1.0.0"
)
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    https_only=False,
    same_site="lax"
)
templates = Jinja2Templates(directory="templates")


@app.get("/login-page", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    if not request.session.get("admin"):
        return RedirectResponse("/login-page", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )

@app.get("/attendance/export")
def export_attendance():

    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                attendance.id,
                students.name,
                students.roll_number,
                students.department,
                attendance.attendance_date,
                attendance.status
            FROM attendance
            JOIN students
            ON students.id = attendance.student_id
            ORDER BY attendance.attendance_date DESC
        """).fetchall()

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Attendance"

        sheet.append([
            "ID",
            "Student Name",
            "Roll Number",
            "Department",
            "Date",
            "Status"
        ])

        for row in rows:
            sheet.append([
                row["id"],
                row["name"],
                row["roll_number"],
                row["department"],
                row["attendance_date"],
                row["status"]
            ])

        file_path = Path("attendance_report.xlsx")
        workbook.save(file_path)

        return FileResponse(
            path=file_path,
            filename="attendance_report.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    finally:
        conn.close()


templates = Jinja2Templates(directory="templates")


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(
        "register.html",
        {"request": request}
    )


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):

    if not request.session.get("admin"):
        return RedirectResponse("/login-page", status_code=303)

    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )


class StudentCreate(BaseModel):
    name: str
    roll_number: str
    email: str
    department: str
    year: int


class QRScanRequest(BaseModel):
    qr_data: str


@app.get("/")
def home():
    return {
        "message": "QR Attendance System Running Successfully"
    }


@app.post("/students")
def add_student(student: StudentCreate):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO students
            (name, roll_number, email, department, year)
            VALUES (?, ?, ?, ?, ?)
        """, (
            student.name,
            student.roll_number,
            student.email,
            student.department,
            student.year
        ))

        conn.commit()

        return {
            "message": "Student registered successfully",
            "student_id": cursor.lastrowid
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Roll number or email already exists"
        )

    finally:
        conn.close()


@app.get("/students")
def get_students():
    conn = get_connection()

    try:
        rows = conn.execute(
            "SELECT * FROM students"
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


@app.get("/students/{student_id}/qr")
def get_student_qr(student_id: int):
    conn = get_connection()

    try:
        student = conn.execute(
            "SELECT * FROM students WHERE id = ?",
            (student_id,)
        ).fetchone()

        if student is None:
            raise HTTPException(404, "Student not found")

        path = generate_student_qr(
            student["id"],
            student["roll_number"]
        )

        return FileResponse(
            path,
            media_type="image/png",
            filename=f"student_{student_id}_qr.png"
        )

    finally:
        conn.close()


@app.post("/attendance/scan")
def scan_qr(request: QRScanRequest):

    try:
        qr_info = json.loads(request.qr_data)
    except (json.JSONDecodeError, TypeError):
        raise HTTPException(400, "Invalid QR code data")

    if qr_info.get("type") != "student_identification":
        raise HTTPException(400, "Invalid student QR code")

    student_id = qr_info.get("student_id")
    roll_number = qr_info.get("roll_number")

    if student_id is None or not roll_number:
        raise HTTPException(400, "Student information missing")

    conn = get_connection()

    try:
        student = conn.execute("""
            SELECT * FROM students
            WHERE id = ? AND roll_number = ?
        """, (student_id, roll_number)).fetchone()

        if student is None:
            raise HTTPException(404, "Student not found")

        today = date.today().isoformat()

        try:
            conn.execute("""
                INSERT INTO attendance
                (student_id, attendance_date, status)
                VALUES (?, ?, 'Present')
            """, (student_id, today))

            conn.commit()

            return {
                "message": "Attendance marked successfully",
                "student_name": student["name"],
                "roll_number": student["roll_number"],
                "date": today,
                "status": "Present"
            }

        except sqlite3.IntegrityError:
            raise HTTPException(
                409,
                "Attendance already marked today"
            )

    finally:
        conn.close()


@app.get("/attendance")
def get_attendance():
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                attendance.id,
                students.name,
                students.roll_number,
                attendance.attendance_date,
                attendance.status
            FROM attendance
            JOIN students
            ON students.id = attendance.student_id
            ORDER BY attendance.attendance_date DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()
class AdminLogin(BaseModel):
    username: str
    password: str


@app.post("/login")
def admin_login(data: AdminLogin, request: Request):

    if data.username != ADMIN_USERNAME:
        raise HTTPException(401, "Invalid username or password")

    if not password_hash.verify(
        data.password,
        ADMIN_PASSWORD_HASH
    ):
        raise HTTPException(401, "Invalid username or password")

    request.session["admin"] = True

    return {"message": "Login successful"}


@app.post("/logout")
def admin_logout(request: Request):
    request.session.clear()
    return {"message": "Logged out successfully"}