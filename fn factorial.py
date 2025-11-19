def factorial(n):
    result=1
    for i in range(1,n+1):
        result*=i
        return result
print("Factorial of 5 is",factorial(5))
print("Factorial of 7 is",factorial(7))