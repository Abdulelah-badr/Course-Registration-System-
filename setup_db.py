"""Create the database and add sample data. Run once: python setup_db.py
Running it again resets the database to the sample data."""
import sqlite3

DB = "course_registration.db"

with sqlite3.connect(DB) as con:
    con.executescript("""
    DROP TABLE IF EXISTS enrollment;
    DROP TABLE IF EXISTS course;
    DROP TABLE IF EXISTS student;

    CREATE TABLE course (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT NOT NULL,
        title TEXT NOT NULL,
        instructor TEXT NOT NULL,
        seats INTEGER NOT NULL DEFAULT 1,
        credit_hours INTEGER NOT NULL DEFAULT 3
            CHECK (credit_hours BETWEEN 1 AND 6)   -- new field (Task 2)
    );

    CREATE TABLE student (
        id    INTEGER PRIMARY KEY AUTOINCREMENT,
        name  TEXT NOT NULL,
        email TEXT
    );

    CREATE TABLE enrollment (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER NOT NULL REFERENCES course(id),
        student_id INTEGER NOT NULL REFERENCES student(id),
        created_on TEXT NOT NULL DEFAULT (date('now')),
        status     TEXT NOT NULL DEFAULT 'active'   -- active or dropped
    );
    """)

    con.executemany(
        "INSERT INTO course (code, title, instructor, seats, credit_hours) VALUES (?, ?, ?, ?, ?)",
        [
            ('SWE 311', 'Requirements Engineering', 'Dr. Hassan', 30, 3),
            ('SWE 321', 'Software Design', 'Dr. Laila', 25, 3),
            ('SWE 331', 'Software Testing', 'Dr. Ali', 25, 3),
            ('ICS 381', 'Introduction to AI', 'Dr. Hassan', 35, 3),
            ('ICS 343', 'Computer Networks', 'Dr. Saleh', 30, 4),
            ('ICS 324', 'Database Systems', 'Dr. Mona', 2, 4),
            ('MATH 201', 'Linear Algebra', 'Dr. Fahad', 40, 3),
            ('SWE 499', 'Graduation Project', 'Dr. Hassan', 1, 4),
        ],
    )

    con.executemany(
        "INSERT INTO student (name, email) VALUES (?, ?)",
        [
            ('Sara Ali', 'sara@example.com'),
            ('Omar Khalid', 'omar@example.com'),
            ('Noura Fahad', 'noura@example.com'),
            ('Faisal Saad', 'faisal@example.com'),
        ],
    )

print("Database created: course_registration.db")
