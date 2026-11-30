def task_loop_sum(n):
    total = 0
    for value in range(1, n + 1):
        total += value
    return total


def task_formula_sum(n):
    return n * (n + 1) // 2
