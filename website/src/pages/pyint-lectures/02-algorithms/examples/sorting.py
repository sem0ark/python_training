def task_bubble_sort(items):
    values = items.copy()
    for end in range(len(values) - 1, 0, -1):
        swapped = False
        for index in range(end):
            if values[index] > values[index + 1]:
                values[index], values[index + 1] = values[index + 1], values[index]
                swapped = True
        if not swapped:
            break
    return values


def task_builtin_sort(items):
    return sorted(items)


def task_quick_sort(items):
    if len(items) <= 1:
        return items.copy()
    pivot = items[len(items) // 2]
    lower = [value for value in items if value < pivot]
    equal = [value for value in items if value == pivot]
    higher = [value for value in items if value > pivot]
    return task_quick_sort(lower) + equal + task_quick_sort(higher)
