def task_quick_sort(items):
    if len(items) <= 1:
        return items.copy()
    pivot = items[len(items) // 2]
    lower = [value for value in items if value < pivot]
    equal = [value for value in items if value == pivot]
    higher = [value for value in items if value > pivot]
    return task_quick_sort(lower) + equal + task_quick_sort(higher)


def task_timsort(items):
    return sorted(items)
