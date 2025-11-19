#Reverse Alphabet Triangle
rows=5
for i in range(rows):
    for j in range(i,rows):
        print(chr(65+j),end=" ")
    print()