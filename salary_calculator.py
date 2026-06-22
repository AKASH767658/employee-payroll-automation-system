def calculate_salary(salary, bonus, working_days):

    # salary + bonus

    total_salary = salary + bonus


    # tax deduction (10%)

    tax = total_salary * 0.10


    # overtime only above 30 days

    overtime = 0

    if working_days > 30:

        overtime = (working_days - 30) * 500


    # final salary

    final_salary = total_salary - tax + overtime


    return {

        "total_salary": total_salary,

        "tax": tax,

        "overtime": overtime,

        "final_salary": final_salary
    }