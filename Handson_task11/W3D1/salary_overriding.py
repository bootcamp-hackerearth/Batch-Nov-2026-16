
class Employee:
    def __init__(self, name, base_salary):
        self.name = name
        self.base_salary = base_salary

    def calculate_salary(self):
        return self.base_salary


class Engineer(Employee):
    def calculate_salary(self):
        return self.base_salary + (self.base_salary * 0.20)


class Intern(Employee):
    def calculate_salary(self):
        return self.base_salary + (self.base_salary * 0.05)


engineer = Engineer("Aravind", 30000)
intern = Intern("Rahul", 15000)

print("Engineer:", engineer.name)
print("Engineer Salary:", engineer.calculate_salary())

print("\nIntern:", intern.name)
print("Intern Salary:", intern.calculate_salary())
