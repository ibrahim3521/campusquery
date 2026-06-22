-- schema.sql
-- ============================================================================
-- CampusQuery normalized relational schema.
--
-- The design follows normalization principles: each fact lives in exactly one
-- place, and relationships are expressed through foreign keys rather than
-- duplicated data. Referential integrity is enforced with FOREIGN KEY
-- constraints (PRAGMA foreign_keys = ON must be set by the connecting client).
--
-- Tables:
--   departments  -- academic departments (1 row per department)
--   students     -- enrolled students, each belonging to one department (major)
--   courses      -- courses offered, each owned by one department
--   enrollments  -- which student took which course, and the grade earned
--                   (this is the junction table resolving the many-to-many
--                    relationship between students and courses)
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS departments;

-- Departments -----------------------------------------------------------------
CREATE TABLE departments (
    department_id   INTEGER PRIMARY KEY,
    name            TEXT NOT NULL UNIQUE,
    building        TEXT NOT NULL
);

-- Students --------------------------------------------------------------------
-- Each student has a major, stored as a foreign key to departments so a
-- department name is never duplicated across student rows.
CREATE TABLE students (
    student_id      INTEGER PRIMARY KEY,
    name            TEXT NOT NULL,
    class_year      INTEGER NOT NULL,          -- e.g. 2027
    department_id   INTEGER NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

-- Courses ---------------------------------------------------------------------
-- Each course is owned by a department and carries a credit value.
CREATE TABLE courses (
    course_id       INTEGER PRIMARY KEY,
    code            TEXT NOT NULL UNIQUE,      -- e.g. 'CSC-120'
    title           TEXT NOT NULL,
    credits         INTEGER NOT NULL,
    department_id   INTEGER NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

-- Enrollments -----------------------------------------------------------------
-- Junction table: one row per (student, course) pair, with the grade earned.
-- The UNIQUE constraint prevents a student from being enrolled in the same
-- course twice. grade_points uses the standard 4.0 scale (NULL = in progress).
CREATE TABLE enrollments (
    enrollment_id   INTEGER PRIMARY KEY,
    student_id      INTEGER NOT NULL,
    course_id       INTEGER NOT NULL,
    term            TEXT NOT NULL,             -- e.g. 'Fall 2025'
    grade_points    REAL,                      -- 0.0 - 4.0, or NULL if ongoing
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_id)  REFERENCES courses(course_id),
    UNIQUE (student_id, course_id, term)
);

-- Helpful indexes for the foreign-key lookups the queries rely on.
CREATE INDEX idx_students_dept     ON students(department_id);
CREATE INDEX idx_courses_dept      ON courses(department_id);
CREATE INDEX idx_enroll_student    ON enrollments(student_id);
CREATE INDEX idx_enroll_course     ON enrollments(course_id);
