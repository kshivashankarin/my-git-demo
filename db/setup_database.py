import sqlite3

# Database connection
conn = sqlite3.connect("my_students.db")

# Enable foreign keys
conn.execute("PRAGMA foreign_keys = ON")

# Read schema from SQL file
with open("db/schemas/departments.sql", "r") as file:
    departments = file.read()
    
with open("db/schemas/students.sql", "r") as file:
    students = file.read()

# Execute schema
conn.executescript(departments)
conn.executescript(students)

conn.commit()
conn.close()

print("Database and tables created successfully!")