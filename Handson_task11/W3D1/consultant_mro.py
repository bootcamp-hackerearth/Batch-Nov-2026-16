
class Employee:
    def __init__(self, name, base_salary):
        self.name = name
        self.base_salary = base_salary


class Engineer(Employee):
    def __init__(self, name, base_salary, language):
        super().__init__(name, base_salary)
        self.language = language

    def calculate_salary(self):
        return self.base_salary * 1.20


class ConsultantMixin:
    def __init__(self, consulting_area):
        self.consulting_area = consulting_area

    def provide_consulting(self):
        print("Consulting Area:", self.consulting_area)


class Consultant(Engineer, ConsultantMixin):
    def __init__(self, name, base_salary, language, consulting_area):
        Engineer.__init__(self, name, base_salary, language)
        ConsultantMixin.__init__(self, consulting_area)


consultant = Consultant(
    "Aravind", 40000, "Python", "Software Development"
)

print("Name:", consultant.name)
print("Salary:", consultant.calculate_salary())
print("Language:", consultant.language)
consultant.provide_consulting()

print("\nMethod Resolution Order:")
for cls in Consultant.__mro__:
    print(cls.__name__)
