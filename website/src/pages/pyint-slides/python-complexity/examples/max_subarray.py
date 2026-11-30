def task_brute_force(items):
    best = items[0]
    for start in range(len(items)):
        running = 0
        for end in range(start, len(items)):
            running += items[end]
            best = max(best, running)
    return best


def task_kadane(items):
    best = current = items[0]
    for value in items[1:]:
        current = max(value, current + value)
        best = max(best, current)
    return best
