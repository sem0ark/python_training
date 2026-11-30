import sys

values = [1, 2, 3]
print(sys.getrefcount(values))
alias = values
print(sys.getrefcount(values))
del alias
print(sys.getrefcount(values))
