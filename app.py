from flask import Flask, render_template, request, redirect
import sqlite3
import os
from datetime import datetime
from calendar import monthrange

from salary_calculator import calculate_salary
from invoice_generator import generate_invoice
from email_sender import send_email
from excel_import import import_excel

app = Flask(__name__)


@app.route("/")
def home():

    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    # total employees
    cursor.execute("SELECT COUNT(*) FROM employees")
    total_employees = cursor.fetchone()[0]

    # payroll generated
    cursor.execute("""
    SELECT COUNT(DISTINCT emp_id)
    FROM payroll_history
    """)
    payroll_generated = cursor.fetchone()[0]

    # pending payroll
    pending_payroll = max(
        total_employees - payroll_generated,
        0
    )

    # total salary from employees table
    cursor.execute("""
    SELECT SUM(salary)
    FROM employees
    """)
    total_salary = cursor.fetchone()[0]

    if total_salary is None:
        total_salary = 0

    # format salary with commas
    total_salary = "{:,}".format(
        total_salary
    )

    # highest salary employee
    cursor.execute("""
    SELECT name, salary
    FROM employees
    ORDER BY salary DESC
    LIMIT 1
    """)

    highest = cursor.fetchone()

    if highest:

        highest_employee = (
            highest[0] + " (₹" + str(highest[1]) + ")"
        )

    else:

        highest_employee = "No Data"

    # department count
    cursor.execute("""
    SELECT department, COUNT(*)
    FROM employees
    GROUP BY department
    """)

    department_data = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        total_employees=total_employees,
        payroll_generated=payroll_generated,
        pending_payroll=pending_payroll,
        total_salary=total_salary,
        highest_employee=highest_employee,
        department_data=department_data
    )
# ---------------- ADD EMPLOYEE ----------------

@app.route("/add_employee")
def add_employee():
    return render_template("add_employee.html")


@app.route("/save_employee", methods=["POST"])
def save_employee():

    emp_id = request.form["emp_id"]
    name = request.form["name"]
    department = request.form["department"]
    salary = int(request.form["salary"])
    email = request.form["email"]

    # manual employee → no old attendance
    working_days = 0


    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO employees
    VALUES (?,?,?,?,?,?)
    """, (

        emp_id,

        name,

        department,

        salary,

        working_days,

        email
    ))

    conn.commit()
    conn.close()

    return redirect("/employees")

@app.route(
    "/employee_checkin",
    methods=["POST"]
)
def employee_checkin():

    emp_id = request.form["emp_id"]

    conn = sqlite3.connect(
        "employees.db"
    )

    cursor = conn.cursor()


    # check employee exists
    cursor.execute("""
    SELECT *
    FROM employees
    WHERE emp_id=?
    """,

    (
        emp_id,
    ))

    employee = cursor.fetchone()

    if not employee:

        conn.close()

        return "Employee Not Found"


    today = datetime.now().strftime(
        "%Y-%m-%d"
    )


    # duplicate attendance check
    cursor.execute("""
    SELECT *
    FROM attendance
    WHERE emp_id=?
    AND attendance_date=?
    """,

    (
        emp_id,
        today
    ))

    existing = cursor.fetchone()

    if existing:

        conn.close()

        return "Attendance Already Marked Today"


    # save attendance
    cursor.execute("""
    INSERT INTO attendance(
        emp_id,
        attendance_date,
        status
    )
    VALUES (?,?,?)
    """,

    (
        emp_id,
        today,
        "Present"
    ))


    # update employee working days
    cursor.execute("""
    UPDATE employees
    SET working_days = working_days + 1
    WHERE emp_id=?
    """,

    (
        emp_id,
    ))


    conn.commit()

    conn.close()

    return "Check In Successful"



@app.route("/employee_login")
def employee_login():

    return render_template(
        "employee_login.html"
    )
# ---------------- BULK IMPORT EXCEL ----------------

@app.route("/upload_excel")
def upload_excel():
    return render_template("upload_excel.html")


@app.route("/import_excel", methods=["POST"])
def upload():

    file = request.files["file"]

    if not os.path.exists("uploads"):
        os.makedirs("uploads")

    file_path = os.path.join("uploads", file.filename)

    file.save(file_path)

    import_excel(file_path)

    return redirect("/employees")


# ---------------- GENERATE PAYROLL ----------------

@app.route("/generate")
def generate():

    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT emp_id, name
    FROM employees
    """)

    employees = cursor.fetchall()

    conn.close()

    return render_template(
        "generate.html",
        employees=employees
    )



@app.route("/process", methods=["POST"])
def process():

    employee_id = request.form["employee_id"]

    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM employees WHERE emp_id=?",
        (employee_id,)
    )

    employee = cursor.fetchone()

    if employee:

        emp_id = employee[0]
        name = employee[1]
        department = employee[2]
        salary = employee[3]
        excel_working_days = employee[4]
        email = employee[5]

        current_month = datetime.now().strftime("%m")

        # check attendance
        cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE emp_id=?
        AND status=?
        AND strftime('%m', attendance_date)=?
        """,

        (
            emp_id,
            "Present",
            current_month
        ))

        attendance_count = cursor.fetchone()[0]


        # hybrid logic
        if attendance_count > 0:

            working_days = attendance_count

            print(
                "Using Attendance For:",
                name
            )

        else:

            working_days = excel_working_days

            print(
                "Using Excel Working Days For:",
                name
            )


        # department bonus
        if department == "IT":

            base_bonus = 5000

        elif department == "HR":

            base_bonus = 3000

        else:

            base_bonus = 7000


        # bonus logic
        if working_days > 25:

            bonus = base_bonus

        elif working_days >= 20:

            bonus = base_bonus / 2

        else:

            bonus = 0


        result = calculate_salary(
            salary,
            bonus,
            working_days
        )

        generate_invoice(
            emp_id,
            name,
            result["final_salary"]
        )

        send_email(email)


        # save history
        cursor.execute("""
        INSERT INTO payroll_history(
            emp_id,
            employee_name,
            final_salary,
            month
        )
        VALUES (?,?,?,?)
        """,

        (
            emp_id,
            name,
            result["final_salary"],
            datetime.now().strftime("%B")
        ))

        conn.commit()
        conn.close()

        return render_template(
            "result.html",
            name=name,
            final_salary=result["final_salary"]
        )

    conn.close()

    return "Employee Not Found"



# ---------------- VIEW EMPLOYEES ----------------

@app.route("/employees")
def employees():

    search = request.args.get("search")

    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    if search:

        cursor.execute("""
        SELECT * FROM employees
        WHERE name LIKE ?
        OR emp_id LIKE ?
        """,
        (
            "%" + search + "%",
            "%" + search + "%"
        ))

    else:
        cursor.execute("SELECT * FROM employees")

    data = cursor.fetchall()

    conn.close()

    return render_template(
        "employees.html",
        employees=data
    )


# ---------------- DELETE EMPLOYEE ----------------

@app.route("/delete/<int:emp_id>")
def delete_employee(emp_id):

    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM employees WHERE emp_id=?",
        (emp_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/employees")


# ---------------- EDIT EMPLOYEE ----------------

@app.route("/edit/<int:emp_id>")
def edit_employee(emp_id):

    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM employees WHERE emp_id=?",
        (emp_id,)
    )

    employee = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_employee.html",
        employee=employee
    )


# ---------------- UPDATE EMPLOYEE ----------------

@app.route("/update_employee", methods=["POST"])
def update_employee():

    emp_id = request.form["emp_id"]

    name = request.form["name"]

    department = request.form["department"]

    salary = int(
        request.form["salary"]
    )

    email = request.form["email"]


    conn = sqlite3.connect(
        "employees.db"
    )

    cursor = conn.cursor()

    cursor.execute("""
    UPDATE employees
    SET name=?,
        department=?,
        salary=?,
        email=?
    WHERE emp_id=?
    """,

    (
        name,
        department,
        salary,
        email,
        emp_id
    ))

    conn.commit()

    conn.close()

    return redirect(
        "/employees"
    )


# ---------------- PAYROLL HISTORY ----------------

@app.route("/history")
def history():

    department = request.args.get("department")

    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    if department:

        cursor.execute("""
        SELECT payroll_history.*
        FROM payroll_history
        JOIN employees
        ON payroll_history.emp_id = employees.emp_id
        WHERE employees.department=?
        """, (department,))

    else:

        cursor.execute("SELECT * FROM payroll_history")

    data = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        history=data
    )


# ---------------- MONTHLY PAYROLL (ALL EMPLOYEES) ----------------

@app.route("/monthly_payroll")
def monthly_payroll():

    # check month end
    today = datetime.now().day

    current_year = datetime.now().year
    current_month_num = datetime.now().month

    last_day = monthrange(
        current_year,
        current_month_num
    )[1]


    # block manual run before month end
    if today < last_day:

        return "Automatic payroll will run at month end. Manual run is disabled."


    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM employees"
    )

    employees = cursor.fetchall()

    current_month = datetime.now().strftime("%m")
    current_month_name = datetime.now().strftime("%B")


    for employee in employees:

        emp_id = employee[0]
        name = employee[1]
        department = employee[2]
        salary = employee[3]
        email = employee[5]


        # prevent duplicate payroll
        cursor.execute("""
        SELECT *
        FROM payroll_history
        WHERE emp_id=?
        AND month=?
        """,

        (
            emp_id,
            current_month_name
        ))

        existing = cursor.fetchone()

        if existing:

            print(
                "Payroll Already Generated For:",
                name
            )

            continue


        # check attendance
        cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE emp_id=?
        AND status=?
        AND strftime('%m', attendance_date)=?
        """,

        (
            emp_id,
            "Present",
            current_month
        ))

        attendance_count = cursor.fetchone()[0]

        working_days = attendance_count


        # skip if no attendance
        if working_days == 0:

            print(
                "No Attendance Found For:",
                name
            )

            continue


        print(
            "Attendance Count For:",
            name
        )


        # department bonus
        if department == "IT":

            base_bonus = 5000

        elif department == "HR":

            base_bonus = 3000

        else:

            base_bonus = 7000


        # bonus logic
        if working_days > 25:

            bonus = base_bonus

        elif working_days >= 20:

            bonus = base_bonus / 2

        else:

            bonus = 0


        # calculate salary
        result = calculate_salary(
            salary,
            bonus,
            working_days
        )


        # generate invoice
        generate_invoice(
            emp_id,
            name,
            result["final_salary"]
        )


        # send email
        send_email(email)


        # save payroll history
        cursor.execute("""
        INSERT INTO payroll_history(
            emp_id,
            employee_name,
            final_salary,
            month
        )
        VALUES (?,?,?,?)
        """,

        (
            emp_id,
            name,
            result["final_salary"],
            current_month_name
        ))

        print(
            "Payroll Completed For:",
            name
        )


    # reset working days for next month
    cursor.execute("""
    UPDATE employees
    SET working_days = 0
    """)

    conn.commit()
    conn.close()

    return render_template(
        "monthly_payroll.html"
    )


@app.route("/test_db")
def test_db():

    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM attendance")
    data = cursor.fetchall()

    conn.close()

    return str(data)

if __name__ == "__main__":
    app.run(debug=True, port=5001)