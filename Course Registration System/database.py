"""Data layer for the Course Registration System.
Every read/write to the database goes through these functions.
Both the web pages and the AI agent use them."""
import sqlite3

DB = "course_registration.db"

# All courses with how many are still available (seats minus active enrollments).
_ITEMS_WITH_AVAILABILITY = """
    SELECT i.*, i.seats - COUNT(b.id) AS available
    FROM course i
    LEFT JOIN enrollment b ON b.course_id = i.id AND b.status = 'active'
    GROUP BY i.id
"""


def _connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


# ---------------- Courses ----------------
def list_courses() -> list:
    with _connect() as con:
        rows = con.execute(_ITEMS_WITH_AVAILABILITY + " ORDER BY i.id").fetchall()
    return [dict(r) for r in rows]


def add_course(code: str, title: str, instructor: str, seats: int, credit_hours: int) -> int:
    with _connect() as con:
        cur = con.execute(
            "INSERT INTO course (code, title, instructor, seats, credit_hours) VALUES (?, ?, ?, ?, ?)",
            (code, title, instructor, seats, credit_hours),
        )
    return cur.lastrowid


def search_courses(keyword: str) -> list:
    """Search by any text field (case-insensitive)."""
    like = f"%{keyword}%"
    sql = "SELECT * FROM (" + _ITEMS_WITH_AVAILABILITY + ") WHERE code LIKE ? OR title LIKE ? OR instructor LIKE ?"
    with _connect() as con:
        rows = con.execute(sql, (like, like, like)).fetchall()
    return [dict(r) for r in rows]


def most_popular_courses(limit: int) -> list:
    """Courses with the most active enrollments, highest first (ties keep course order).
    Courses with no active enrollments are left out. Each result has 'enrolled'."""
    sql = ("SELECT *, seats - available AS enrolled FROM (" + _ITEMS_WITH_AVAILABILITY + ")"
           " WHERE seats - available > 0 ORDER BY enrolled DESC, id LIMIT ?")
    with _connect() as con:
        rows = con.execute(sql, (limit,)).fetchall()
    return [dict(r) for r in rows]


# ---------------- Students ----------------
def list_students() -> list:
    with _connect() as con:
        rows = con.execute("SELECT * FROM student ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def add_student(name: str, email: str) -> int:
    with _connect() as con:
        cur = con.execute("INSERT INTO student (name, email) VALUES (?, ?)", (name, email))
    return cur.lastrowid


def find_student(name: str) -> list:
    with _connect() as con:
        rows = con.execute("SELECT * FROM student WHERE name LIKE ?", (f"%{name}%",)).fetchall()
    return [dict(r) for r in rows]


# ---------------- Enrollments ----------------
def enroll_student(course_id: int, student_id: int) -> str:
    """Enroll a student in a course. Returns a message that starts with Done or Error."""
    with _connect() as con:
        item = con.execute(
            "SELECT * FROM (" + _ITEMS_WITH_AVAILABILITY + ") WHERE id = ?", (course_id,)
        ).fetchone()
        person = con.execute("SELECT * FROM student WHERE id = ?", (student_id,)).fetchone()
        if item is None:
            return f"Error: no course with id {course_id}."
        if person is None:
            return f"Error: no student with id {student_id}."
        label = f"{item['code']} {item['title']}"
        if item["available"] <= 0:
            return f"Error: '{label}' has no seats left."
        duplicate = con.execute(
            "SELECT id FROM enrollment WHERE course_id = ? AND student_id = ? AND status = 'active'",
            (course_id, student_id),
        ).fetchone()
        if duplicate:
            return f"Error: {person['name']} already has an active enrollment for '{label}'."
        cur = con.execute(
            "INSERT INTO enrollment (course_id, student_id) VALUES (?, ?)", (course_id, student_id)
        )
    return f"Done: enrollment #{cur.lastrowid} created: '{label}' for {person['name']}."


def drop_course(enrollment_id: int) -> str:
    """Drop an enrollment. Returns a message that starts with Done or Error."""
    with _connect() as con:
        row = con.execute(
            "SELECT * FROM enrollment WHERE id = ? AND status = 'active'", (enrollment_id,)
        ).fetchone()
        if row is None:
            return f"Error: there is no active enrollment with id {enrollment_id}."
        con.execute("UPDATE enrollment SET status = 'dropped' WHERE id = ?", (enrollment_id,))
    return f"Done: enrollment #{enrollment_id} is now dropped."


def active_enrollments(student_id: int | None = None) -> list:
    sql = """SELECT b.id AS enrollment_id, i.id AS course_id, i.code, i.title,
                    p.id AS student_id, p.name AS student, b.created_on
             FROM enrollment b
             JOIN course i ON i.id = b.course_id
             JOIN student p ON p.id = b.student_id
             WHERE b.status = 'active'"""
    params = ()
    if student_id is not None:
        sql += " AND p.id = ?"
        params = (student_id,)
    with _connect() as con:
        rows = con.execute(sql + " ORDER BY b.id", params).fetchall()
    return [dict(r) for r in rows]
