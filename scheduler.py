import schedule
import time
import sqlite3
from datetime import datetime
from calendar import monthrange

from salary_calculator import calculate_salary
from invoice_generator import generate_invoice
from email_sender import send_email


def automatic_monthly_payroll():

    # check month end
    today = datetime.now().day
    current_year = datetime.now().year
    current_month_number = datetime.now().month

    last_day = monthrange(
        current_year,
        current_month_number
    )[1]


    # only run on month end
    if today != last_day:

        print(
            "Not Month End Yet..."
        )

        return


    print(
        "Starting Automatic Monthly Payroll..."
    )

    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    current_month_num = datetime.now().strftime("%m")
    current_month_name = datetime.now().strftime("%B")

    cursor.execute(
        "SELECT * FROM employees"
    )

    employees = cursor.fetchall()


    for employee in employees:

        emp_id = employee[0]
        name = employee[1]
        department = employee[2]
        salary = employee[3]
        email = employee[5]


        # duplicate payroll check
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


        # attendance check
        cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE emp_id=?
        AND status=?
        AND strftime('%m',
        attendance_date)=?
        """,

        (
            emp_id,
            "Present",
            current_month_num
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


        # bonus logic
        if department == "IT":

            base_bonus = 5000

        elif department == "HR":

            base_bonus = 3000

        elif department == "SALES":

            base_bonus = 7000

        else:

            base_bonus = 2000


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

    print(
        "Automatic Monthly Payroll Completed"
    )


# check every day at 11:59 PM
schedule.every().day.at(
    "23:59"
).do(
    automatic_monthly_payroll
)


print("Scheduler Started...")


while True:

    schedule.run_pending()

    time.sleep(1)