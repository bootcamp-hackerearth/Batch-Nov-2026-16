
class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

    def display_details(self):
        print("Employee:", self.name)
        print("Salary:", self.salary)


class Developer(Employee):
    def __init__(self, name, salary, programming_language):
        super().__init__(name, salary)
        self.programming_language = programming_language

    def display_details(self):
        print("Developer:", self.name)
        print("Salary:", self.salary)
        print("Language:", self.programming_language)


class Manager(Employee):
    def __init__(self, name, salary, team_size):
        super().__init__(name, salary)
        self.team_size = team_size

    def display_details(self):
        print("Manager:", self.name)
        print("Salary:", self.salary)
        print("Team Size:", self.team_size)


developer = Developer("Aravind", 35000, "Python")
manager = Manager("Rahul", 50000, 5)

developer.display_details()
print()
manager.display_details()
