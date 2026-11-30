import random


def task(n):
    rng = random.Random(202602 + n)
    items = sorted(rng.randint(-10 * n, 10 * n) for _ in range(n))
    target = items[n // 2] if items else 0
    return [items, target]
