def is_prime(n):
    if n<2:
        return False
    for i in range (2,n):
        if n % i==0:
            return False
        return True
print("number is prime?",is_prime(11))
print("number is prime?",is_prime(4))