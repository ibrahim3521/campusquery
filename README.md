# CampusQuery

A normalized relational database for exploring academic data: students,
departments, courses, and enrollments. It demonstrates schema design with
referential integrity, a reproducible Python seeding pipeline, and a library of
analytical SQL queries (joins, aggregations, filtering, subqueries) exposed
through a small command-line runner.

**Stack:** SQL · SQLite · Python

---

## Schema

Four tables, normalized so each fact is stored once and relationships are
expressed through foreign keys:

- **departments** — one row per academic department.
- **students** — each student belongs to one department (their major).
- **courses** — each course is owned by one department.
- **enrollments** — the junction table resolving the many-to-many relationship
  between students and courses, with the grade earned each term.

Foreign-key constraints enforce referential integrity, and a UNIQUE constraint
on `(student, course, term)` prevents duplicate enrollments.

## Running it

```
python src/seed.py          # build campus.db and fill it with sample data
python src/run.py           # list available queries
python src/run.py --all     # run every query
python src/run.py top_students_by_gpa   # run one by name
```

The seed script generates a reproducible dataset (fixed random seed) of 8
departments, 35 courses, 120 students, and ~560 enrollments — over 700 records
in total.

## Project structure

```
campusquery/
  sql/
    schema.sql     table definitions, keys, indexes
    queries.sql    named analytical queries
  src/
    seed.py        builds and populates the database
    run.py         CLI that parses and runs named queries
  campus.db        generated on first run
```

## Example queries

- **enrollments_per_department** — total enrollments per department (3-table join + group by).
- **top_students_by_gpa** — credit-weighted GPA ranking with a HAVING filter.
- **hardest_courses** — lowest average grade among courses with enough data.
- **course_popularity** — most-enrolled courses with their department.
- **students_outside_major** — enrollments where a student took a course outside their major.
- **department_summary** — per-department overview using correlated subqueries.

## Notes

Normalization keeps the data consistent: a department name lives in exactly one
place, so renaming it never requires touching student or course rows. The
queries live in SQL rather than being hard-coded in Python, which keeps the
analysis readable and easy to extend.
