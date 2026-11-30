def task_recursive_fibonacci(n):
    if n < 2:
        return n
    return task_recursive_fibonacci(n - 1) + task_recursive_fibonacci(n - 2)


def task_iterative_fibonacci(n):
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous


def task_memoized_fibonacci(n):
    cache = {}

    def fib(k):
        if k < 2:
            return k
        if k not in cache:
            cache[k] = fib(k - 1) + fib(k - 2)
        return cache[k]

    return fib(n)
