
class Employee:
    def __init__(self, name, basic_salary):
        self.name = name
        self.basic_salary = basic_salary

    def display_details(self):
        print("Name:", self.name)
        print("Basic Salary:", self.basic_salary)


class Manager(Employee):
    def __init__(self, name, basic_salary, department):
        super().__init__(name, basic_salary)
        self.department = department

    def display_details(self):
        super().display_details()
        print("Department:", self.department)


employee = Employee("Aravind", 25000)
manager = Manager("Rahul", 50000, "Production")

print("Employee Details")
employee.display_details()

print("\nManager Details")
manager.display_details()
