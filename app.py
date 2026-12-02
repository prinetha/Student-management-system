from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("students.db")

def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll_number TEXT NOT NULL UNIQUE,
                email TEXT,
                course TEXT NOT NULL,
                year TEXT NOT NULL,
                phone TEXT
            )
        """)

@app.route("/")
def index():
    search = request.args.get("search", "").strip()
    with get_db() as db:
        if search:
            students = db.execute("""
                SELECT * FROM students
                WHERE name LIKE ? OR roll_number LIKE ? OR course LIKE ?
                ORDER BY id DESC
            """, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()
        else:
            students = db.execute("SELECT * FROM students ORDER BY id DESC").fetchall()

        total = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        courses = db.execute("SELECT COUNT(DISTINCT course) FROM students").fetchone()[0]
    return render_template("index.html", students=students, total=total,
                           courses=courses, search=search)

@app.route("/add", methods=["POST"])
def add_student():
    data = get_form_data()
    if not data["name"] or not data["roll_number"] or not data["course"] or not data["year"]:
        flash("Please complete all required fields.", "error")
        return redirect(url_for("index"))
    try:
        with get_db() as db:
            db.execute("""
                INSERT INTO students (name, roll_number, email, course, year, phone)
                VALUES (?, ?, ?, ?, ?, ?)
            """, tuple(data.values()))
        flash("Student added successfully.", "success")
    except sqlite3.IntegrityError:
        flash("That roll number already exists. Please use a unique roll number.", "error")
    return redirect(url_for("index"))

@app.route("/update/<int:student_id>", methods=["POST"])
def update_student(student_id):
    data = get_form_data()
    try:
        with get_db() as db:
            db.execute("""
                UPDATE students
                SET name=?, roll_number=?, email=?, course=?, year=?, phone=?
                WHERE id=?
            """, (*tuple(data.values()), student_id))
        flash("Student details updated.", "success")
    except sqlite3.IntegrityError:
        flash("That roll number is already assigned to another student.", "error")
    return redirect(url_for("index"))

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    with get_db() as db:
        db.execute("DELETE FROM students WHERE id=?", (student_id,))
    flash("Student record deleted.", "success")
    return redirect(url_for("index"))

def get_form_data():
    return {
        "name": request.form.get("name", "").strip(),
        "roll_number": request.form.get("roll_number", "").strip(),
        "email": request.form.get("email", "").strip(),
        "course": request.form.get("course", "").strip(),
        "year": request.form.get("year", "").strip(),
        "phone": request.form.get("phone", "").strip()
    }

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
