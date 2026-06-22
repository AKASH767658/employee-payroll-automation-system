# Employee Payroll Invoice Automation System

## Project Overview

Employee Payroll Invoice Automation System is a Python-based automation project built using Flask, SQLite, Pandas, and Scheduling.

The system helps HR manage employees, track daily attendance, calculate payroll automatically, generate salary invoices, and send salary emails.

It reduces manual payroll work by automating attendance tracking and monthly payroll generation.

---

## Features

### 1. Employee Management
- Add new employees manually
- Edit employee details
- Delete employees
- View employee records

### 2. Bulk Employee Import
- Import multiple employees using Excel file
- Automatically stores employee data in database

### 3. Employee Check-In System
- Separate employee attendance portal
- Employee enters Employee ID
- Daily attendance marked automatically
- Working days increase automatically

Example:

Day 1 → Working Days = 1  
Day 2 → Working Days = 2  
Day 3 → Working Days = 3

### 4. Payroll Generation
- Generate payroll manually for one employee
- Calculate salary based on attendance

Bonus Rules:

- IT → ₹5000 Bonus
- HR → ₹3000 Bonus
- SALES → ₹7000 Bonus

Attendance Bonus Logic:

- More than 25 days → Full Bonus
- 20 to 25 days → Half Bonus
- Less than 20 days → No Bonus

### 5. Automatic Monthly Payroll
- Payroll runs automatically at month end
- Scheduler checks calendar automatically
- Runs only on last day of month

### 6. Invoice Generation
- Salary invoice PDF generated automatically

### 7. Email Automation
- Salary slip email sent automatically to employees

### 8. Payroll History
- Stores payroll records every month

### 9. Monthly Reset Logic
- After payroll completion:
  - Working days reset to 0
  - Next month attendance starts fresh

---

## Tech Stack

- Python
- Flask
- SQLite
- Pandas
- HTML
- CSS
- Schedule Library

---

## Project Flow

```text
Admin adds employee
        ↓
Bulk import employees from Excel
        ↓
Employees check in daily
        ↓
Attendance stored in database
        ↓
Working days updated automatically
        ↓
Month end reached
        ↓
Automatic payroll runs
        ↓
Salary calculated
        ↓
Invoice PDF generated
        ↓
Email sent to employee
        ↓
Payroll history stored
        ↓
Working days reset for next month
```

---

## Database Tables

### Employees Table

- Employee ID
- Name
- Department
- Salary
- Working Days
- Email

### Attendance Table

- ID
- Employee ID
- Attendance Date
- Status

### Payroll History Table

- ID
- Employee ID
- Employee Name
- Final Salary
- Month

---

## Folder Structure

```text
project/

│── app.py
│── scheduler.py
│── excel_import.py
│── salary_calculator.py
│── invoice_generator.py
│── email_sender.py
│── employees.db

templates/
│── index.html
│── add_employee.html
│── employees.html
│── employee_login.html
│── monthly_payroll.html

static/
│── style.css
```

---

## How To Run

Install dependencies:

```bash
pip install flask pandas schedule
```

Run Flask application:

```bash
python app.py
```

Run scheduler separately:

```bash
python scheduler.py
```

Open browser:

```text
http://127.0.0.1:5000
```

---

## Future Improvements

- Employee Login with Password
- Attendance History Page
- Dashboard Analytics
- Weekend Check-In Restriction
- Admin Authentication
- Real Email PDF Attachment

