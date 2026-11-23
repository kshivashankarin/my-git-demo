CREATE TABLE students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    phone_number TEXT,
    email TEXT UNIQUE,
    dob DATE,
    department_id INTEGER,
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);