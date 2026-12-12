class Employee:
    def __init__(self, name, basic_salary):
        self.name = name
        self.basic_salary = basic_salary

    def calculate_salary(self):
        return self.basic_salary


class Engineer(Employee):
    def calculate_salary(self):
        return self.basic_salary + (self.basic_salary * 0.20)


class Intern(Employee):
    def calculate_salary(self):
        return self.basic_salary + (self.basic_salary * 0.05)


# Payroll function
def process_payroll(employees):
    for employee in employees:
        salary = employee.calculate_salary()

        print(f"Employee: {employee.name}")
        print(f"Final Salary: ₹{salary}")
        print("--------------------")


# Create employee objects
employees = [
    Employee("Arun", 30000),
    Engineer("Bala", 30000),
    Intern("Kumar", 15000)
]

# Process payroll
process_payroll(employees)