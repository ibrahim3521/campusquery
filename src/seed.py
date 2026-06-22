"""
seed.py
=======
Builds the database from schema.sql and fills it with realistic sample data:
8 departments, ~120 students, ~40 courses, and several hundred enrollments
(comfortably over 200 records total). Uses a fixed random seed so the data is
reproducible across runs.

Normalization in action: department names are stored once in `departments` and
referenced everywhere else by id, and the many-to-many student/course
relationship is resolved through the `enrollments` junction table.
"""

from __future__ import annotations

import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "campus.db"
SCHEMA = ROOT / "sql" / "schema.sql"

random.seed(42)  # reproducible data

DEPARTMENTS = [
    ("Computer Science", "Wold Center"),
    ("Mathematics", "Bailey Hall"),
    ("Physics", "Science & Engineering"),
    ("Economics", "Lippman Hall"),
    ("Biology", "Olin Center"),
    ("Chemistry", "Science & Engineering"),
    ("English", "Humanities Building"),
    ("Psychology", "Reamer Center"),
]

# A handful of course titles per department to make the catalog look real.
COURSE_TITLES = {
    "Computer Science": ["Intro to CS", "Data Structures", "Algorithms", "Databases",
                         "Operating Systems", "Machine Learning"],
    "Mathematics": ["Calculus I", "Calculus II", "Linear Algebra", "Differential Equations",
                    "Abstract Algebra", "Probability"],
    "Physics": ["Mechanics", "Electromagnetism", "Quantum Physics", "Thermodynamics"],
    "Economics": ["Microeconomics", "Macroeconomics", "Econometrics", "Game Theory"],
    "Biology": ["Cell Biology", "Genetics", "Ecology", "Microbiology"],
    "Chemistry": ["General Chemistry", "Organic Chemistry", "Physical Chemistry"],
    "English": ["Composition", "American Literature", "Shakespeare", "Creative Writing"],
    "Psychology": ["Intro Psychology", "Cognition", "Social Psychology", "Neuroscience"],
}

FIRST_NAMES = ["Alex", "Sam", "Maria", "Liam", "Noah", "Emma", "Olivia", "Aisha",
               "Wei", "Priya", "Diego", "Sofia", "Hassan", "Yuki", "Omar", "Chloe",
               "Ethan", "Zara", "Lucas", "Nina"]
LAST_NAMES = ["Smith", "Johnson", "Khan", "Garcia", "Chen", "Patel", "Nguyen",
              "Brown", "Kim", "Lopez", "Ali", "Singh", "Cohen", "Rossi", "Diallo"]

TERMS = ["Fall 2024", "Spring 2025", "Fall 2025", "Spring 2026"]


def grade_sample():
    """Return a plausible grade on the 4.0 scale, or None (in progress)."""
    if random.random() < 0.08:
        return None  # ~8% of enrollments are still in progress
    # Skew toward higher grades, as real distributions tend to.
    return round(random.choices(
        [4.0, 3.7, 3.3, 3.0, 2.7, 2.3, 2.0, 1.0],
        weights=[20, 18, 16, 14, 10, 8, 8, 6],
    )[0], 2)


def main():
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    cur = conn.cursor()

    # Create tables from the schema file.
    cur.executescript(SCHEMA.read_text())

    # Departments -------------------------------------------------------------
    dept_ids = {}
    for i, (name, building) in enumerate(DEPARTMENTS, start=1):
        cur.execute("INSERT INTO departments (department_id, name, building) VALUES (?,?,?)",
                    (i, name, building))
        dept_ids[name] = i

    # Courses -----------------------------------------------------------------
    course_ids = []
    code_counter = {}
    for dept_name, titles in COURSE_TITLES.items():
        prefix = dept_name[:3].upper()
        for title in titles:
            code_counter[prefix] = code_counter.get(prefix, 0) + 1
            code = f"{prefix}-{100 + code_counter[prefix] * 10}"
            credits = random.choice([3, 3, 4])
            cur.execute(
                "INSERT INTO courses (code, title, credits, department_id) VALUES (?,?,?,?)",
                (code, title, credits, dept_ids[dept_name]),
            )
            course_ids.append(cur.lastrowid)

    # Students ----------------------------------------------------------------
    student_ids = []
    for _ in range(120):
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        year = random.choice([2026, 2027, 2028, 2029])
        dept = random.choice(list(dept_ids.values()))
        cur.execute(
            "INSERT INTO students (name, class_year, department_id) VALUES (?,?,?)",
            (name, year, dept),
        )
        student_ids.append(cur.lastrowid)

    # Enrollments -------------------------------------------------------------
    # Each student takes 3-6 distinct courses. The UNIQUE constraint on
    # (student, course, term) keeps duplicates out.
    enrollment_count = 0
    for sid in student_ids:
        chosen = random.sample(course_ids, random.randint(3, 6))
        for cid in chosen:
            term = random.choice(TERMS)
            try:
                cur.execute(
                    "INSERT INTO enrollments (student_id, course_id, term, grade_points) "
                    "VALUES (?,?,?,?)",
                    (sid, cid, term, grade_sample()),
                )
                enrollment_count += 1
            except sqlite3.IntegrityError:
                pass  # duplicate (student, course, term) -> skip

    conn.commit()

    total = len(DEPARTMENTS) + len(course_ids) + len(student_ids) + enrollment_count
    print(f"[seed] departments: {len(DEPARTMENTS)}")
    print(f"[seed] courses:     {len(course_ids)}")
    print(f"[seed] students:    {len(student_ids)}")
    print(f"[seed] enrollments: {enrollment_count}")
    print(f"[seed] total records: {total}  ->  {DB_PATH.name}")
    conn.close()


if __name__ == "__main__":
    main()
