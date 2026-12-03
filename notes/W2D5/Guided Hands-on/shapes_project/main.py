from shapes.circle import Circle
from shapes.rectangle import Rectangle
from shapes.triangle import Triangle

circle = Circle(5)
rectangle = Rectangle(10, 5)
triangle = Triangle(8, 6)

shapes = [circle, rectangle, triangle]

for shape in shapes:
    print(type(shape).__name__, "Area:", shape.area())