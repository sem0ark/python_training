def task_recursive_fibonacci(n):
    if n < 2:
        return n
    return task_recursive_fibonacci(n - 1) + task_recursive_fibonacci(n - 2)


def task_iterative_fibonacci(n):
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous
