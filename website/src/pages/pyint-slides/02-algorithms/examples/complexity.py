numbers = [4, 1, 9, 2]
print(max(numbers))

positions = {number: index for index, number in enumerate(numbers)}
print(numbers[positions[9]])
