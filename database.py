import sqlite3

conn = sqlite3.connect("employees.db")
cursor = conn.cursor()


# EMPLOYEES TABLE

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees(

    emp_id INTEGER PRIMARY KEY,

    name TEXT NOT NULL,

    department TEXT NOT NULL,

    salary INTEGER NOT NULL,

    working_days INTEGER NOT NULL,

    email TEXT NOT NULL
)
""")


# PAYROLL HISTORY TABLE

cursor.execute("""
CREATE TABLE IF NOT EXISTS payroll_history(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    emp_id INTEGER NOT NULL,

    employee_name TEXT NOT NULL,

    final_salary INTEGER NOT NULL,

    month TEXT NOT NULL
)
""")


# ATTENDANCE TABLE

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    emp_id INTEGER NOT NULL,

    attendance_date TEXT NOT NULL,

    status TEXT NOT NULL
)
""")


conn.commit()
conn.close()

print("Database Created Successfully")