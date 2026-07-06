import pandas as pd
import sqlite3


def import_excel(file_path):

    print("Starting Excel Import Process...")

    # read excel file
    df = pd.read_excel(file_path)

    # database connection
    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    imported_count = 0

    # loop through excel rows
    for index, row in df.iterrows():

        department = str(
            row["Department"]
        ).upper()


        cursor.execute("""
        INSERT OR REPLACE INTO employees
        VALUES (?,?,?,?,?,?)
        """,

        (
            row["Emp_ID"],
            row["Name"],
            department,
            row["Basic Salary"],

            # all employees start from 0
            0,

            "example@company.com"
        ))

        imported_count += 1


    conn.commit()
    conn.close()

    print("Excel Import Completed Successfully")

    print(
        "Total Employees Imported :",
        imported_count
    )

    return True
if __name__ == "__main__":
    import_excel("uploads/employees_50_rows.xlsx")