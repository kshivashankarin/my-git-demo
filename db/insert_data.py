import sqlite3

# Connect to database
conn = sqlite3.connect("my_students.db")
cursor = conn.cursor()

# Insert departments
departments = [
    ("Computer Science",),
    ("Maths",),
    ("English",),
    ("Psychology",)
]

cursor.executemany("""
    INSERT INTO departments (department_name)
    VALUES (?)
""", departments)

# Student data (hardcoded)
student_data = [
    ("Arun Kumar", "9876541001", "arun@gmail.com", "2001-05-15", 1),
    ("Priya Sharma", "9876541002", "priya@gmail.com", "2002-06-20", 2),
    ("Rahul Verma", "9876541003", "rahul@gmail.com", "2000-03-10", 3),
    ("Sneha Reddy", "9876541004", "sneha@gmail.com", "2003-08-12", 1),
    ("Vijay Kumar", "9876541005", "vijay@gmail.com", "2001-11-25", 1),
    ("Ananya Iyer", "9876541006", "ananya@gmail.com", "2002-02-18", 1),
    ("Karthik Raj", "9876541007", "karthik@gmail.com", "2000-09-14", 3),
    ("Divya Nair", "9876541008", "divya@gmail.com", "2003-04-22", 2),
    ("Rohit Singh", "9876541009", "rohit@gmail.com", "2001-07-30", 1),
    ("Meena Krishnan", "9876541010", "meena@gmail.com", "2002-12-05", 2),
    ("Suresh Babu", "9876541011", "suresh@gmail.com", "2000-01-17", 3),
    ("Kavya Menon", "9876541012", "kavya@gmail.com", "2003-10-09", 3),
    ("Aditya Patel", "9876541013", "aditya@gmail.com", "2001-06-11", 1),
    ("Pooja Gupta", "9876541014", "pooja@gmail.com", "2002-08-19", 2),
    ("Sanjay Rao", "9876541015", "sanjay@gmail.com", "2000-04-27", 1),
    ("Lakshmi Devi", "9876541016", "lakshmi@gmail.com", "2003-02-13", 4),
    ("Naveen Kumar", "9876541017", "naveen@gmail.com", "2001-09-21", 1),
    ("Aishwarya Das", "9876541018", "aishwarya@gmail.com", "2002-11-08", 2),
    ("Prakash Mishra", "9876541019", "prakash@gmail.com", "2000-07-16", 3),
    ("Harini Subramanian", "9876541020", "harini@gmail.com", "2003-03-24", 4)
]

# Insert students
cursor.executemany("""
    INSERT INTO students
    (student_name, phone_number, email, dob, department_id)
    VALUES (?, ?, ?, ?, ?)
""", student_data)

# Commit and close
conn.commit()
conn.close()

print("4 departments and 20 students inserted successfully!")