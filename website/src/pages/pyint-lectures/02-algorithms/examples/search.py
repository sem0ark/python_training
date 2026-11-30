def task_linear(items, target):
    for index, value in enumerate(items):
        if value == target:
            return index
    return -1


def task_binary(items, target):
    left, right = 0, len(items) - 1
    while left <= right:
        middle = (left + right) // 2
        if items[middle] == target:
            return middle
        if items[middle] < target:
            left = middle + 1
        else:
            right = middle - 1
    return -1
