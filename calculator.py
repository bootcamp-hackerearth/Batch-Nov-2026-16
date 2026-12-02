a=int(input("Enter value of a :"))
b=int(input("Enter value of b :"))

print("Choose a operration from + - * /")
operator=input()

match operator:
    case "+":
        print(a+b)
    case "-":
        print(a-b)
    case "*":
        print(a*b)
    case "/":
        try:
            print(a/b)
        except Exception as e:
            print(e)
