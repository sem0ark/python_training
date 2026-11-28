import math
from math import sqrt as square_root
import math as numeric
import sys

print(math.__name__)
print(numeric.__name__)
print(square_root(9))
print(sys.modules["math"] is numeric)
