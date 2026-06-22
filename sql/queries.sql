-- queries.sql
-- ============================================================================
-- A library of analytical queries over the CampusQuery schema. Each one is
-- named with a -- @name: tag so the Python runner can locate and execute it
-- individually. Together they demonstrate joins, aggregations, filtering,
-- grouping, and subqueries.
-- ============================================================================

-- @name: enrollments_per_department
-- Total enrollments per department (JOIN across three tables + GROUP BY).
SELECT d.name              AS department,
       COUNT(e.enrollment_id) AS total_enrollments
FROM departments d
JOIN courses     c ON c.department_id = d.department_id
JOIN enrollments e ON e.course_id     = c.course_id
GROUP BY d.name
ORDER BY total_enrollments DESC;

-- @name: top_students_by_gpa
-- Highest-GPA students (credit-weighted average), ignoring in-progress grades.
-- Demonstrates a weighted aggregation with filtering and a HAVING clause.
SELECT s.name                                                   AS student,
       d.name                                                   AS major,
       ROUND(SUM(e.grade_points * c.credits) / SUM(c.credits), 3) AS gpa,
       SUM(c.credits)                                           AS graded_credits
FROM students    s
JOIN departments d ON d.department_id = s.department_id
JOIN enrollments e ON e.student_id    = s.student_id
JOIN courses     c ON c.course_id     = e.course_id
WHERE e.grade_points IS NOT NULL
GROUP BY s.student_id
HAVING graded_credits >= 6
ORDER BY gpa DESC
LIMIT 10;

-- @name: hardest_courses
-- Courses with the lowest average grade (min 5 graded enrollments).
-- Surfaces "hardest" courses via aggregation + HAVING on a count.
SELECT c.code,
       c.title,
       ROUND(AVG(e.grade_points), 3) AS avg_grade,
       COUNT(e.enrollment_id)        AS graded_enrollments
FROM courses     c
JOIN enrollments e ON e.course_id = c.course_id
WHERE e.grade_points IS NOT NULL
GROUP BY c.course_id
HAVING graded_enrollments >= 5
ORDER BY avg_grade ASC
LIMIT 10;

-- @name: course_popularity
-- Most-enrolled courses with their owning department (JOIN + COUNT).
SELECT c.code,
       c.title,
       d.name                 AS department,
       COUNT(e.enrollment_id) AS enrollments
FROM courses     c
JOIN departments d ON d.department_id = c.department_id
JOIN enrollments e ON e.course_id     = c.course_id
GROUP BY c.course_id
ORDER BY enrollments DESC
LIMIT 10;

-- @name: students_outside_major
-- Count of enrollments where a student took a course OUTSIDE their own major.
-- Demonstrates a join condition comparing two different department keys.
SELECT d_major.name   AS student_major,
       d_course.name  AS course_department,
       COUNT(*)       AS cross_dept_enrollments
FROM enrollments e
JOIN students    s        ON s.student_id        = e.student_id
JOIN departments d_major  ON d_major.department_id  = s.department_id
JOIN courses     c        ON c.course_id         = e.course_id
JOIN departments d_course ON d_course.department_id = c.department_id
WHERE s.department_id <> c.department_id
GROUP BY d_major.name, d_course.name
ORDER BY cross_dept_enrollments DESC
LIMIT 10;

-- @name: department_summary
-- One-row-per-department overview: student count, course count, avg grade.
-- Uses correlated subqueries for the counts alongside a joined aggregate.
SELECT d.name AS department,
       (SELECT COUNT(*) FROM students s WHERE s.department_id = d.department_id) AS students,
       (SELECT COUNT(*) FROM courses  c WHERE c.department_id = d.department_id) AS courses,
       ROUND(AVG(e.grade_points), 3) AS avg_grade
FROM departments d
LEFT JOIN courses     c ON c.department_id = d.department_id
LEFT JOIN enrollments e ON e.course_id     = c.course_id AND e.grade_points IS NOT NULL
GROUP BY d.department_id
ORDER BY students DESC;
