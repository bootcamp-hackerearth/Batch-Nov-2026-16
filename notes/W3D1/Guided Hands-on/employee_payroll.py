class Employee:
    def __init__(self, name, employee_id, base_salary):
        self.name = name
        self.employee_id = employee_id
        self.base_salary = base_salary

    def calculate_salary(self):
        return self.base_salary

class Manager(Employee):
    def __init__(self, name, employee_id, base_salary, team_size):
        super().__init__(name, employee_id, base_salary)
        self.team_size = team_size

    def calculate_salary(self):
        return self.base_salary + (self.team_size * 1000)

class Engineer(Employee):
    def calculate_salary(self):
        return self.base_salary + 5000

class Intern(Employee):
    def calculate_salary(self):
        return self.base_salary * 0.5

class BonusMixin:
    def calculate_bonus(self):
        return 3000

class Consultant(Engineer, BonusMixin):
    def calculate_salary(self):
        return super().calculate_salary() + self.calculate_bonus()

def process_payroll(employees):
    for employee in employees:
        salary = employee.calculate_salary()
        print(
            f"Name: {employee.name}, "
            f"ID: {employee.employee_id}, "
            f"Salary: {salary}"
        )

employees = [
    Employee("Arun", 101, 30000),
    Manager("Rahul", 102, 50000, 5),
    Engineer("Anu", 103, 40000),
    Intern("Maya", 104, 20000),
    Consultant("John", 105, 60000)
]

process_payroll(employees)

print("\nConsultant MRO:")
print(Consultant.__mro__)