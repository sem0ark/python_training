import random


def task(n):
    values = list(range(n))
    random.Random(202602 + n).shuffle(values)
    return [values]
