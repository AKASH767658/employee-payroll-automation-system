from reportlab.pdfgen import canvas
import os


def generate_invoice(emp_id, name, final_salary):

    # create invoices folder
    if not os.path.exists("invoices"):
        os.makedirs("invoices")

    filename = f"invoices/invoice_{emp_id}.pdf"

    # create pdf
    pdf = canvas.Canvas(filename)

    # title
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(
        180,
        800,
        "Employee Payroll Invoice"
    )

    # employee details
    pdf.setFont("Helvetica", 12)

    pdf.drawString(
        100,
        740,
        f"Employee ID : {emp_id}"
    )

    pdf.drawString(
        100,
        710,
        f"Employee Name : {name}"
    )

    pdf.drawString(
        100,
        680,
        f"Final Salary : ₹{final_salary}"
    )

    # company message
    pdf.drawString(
        100,
        620,
        "Payroll Process Completed Successfully"
    )

    pdf.drawString(
        100,
        590,
        "This invoice is generated automatically"
    )

    # footer
    pdf.drawString(
        100,
        500,
        "Employee Payroll Automation System"
    )

    pdf.save()

    print("Invoice Generated Successfully")

    return filename