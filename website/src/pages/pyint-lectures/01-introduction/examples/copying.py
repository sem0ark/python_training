from copy import copy, deepcopy

original = [[1, 2], [3, 4]]
shallow = copy(original)
shallow[0][0] = 99
deep = deepcopy(original)
deep[1][0] = 42

print(original)
print(deep)
