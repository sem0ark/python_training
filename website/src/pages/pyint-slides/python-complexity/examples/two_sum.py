def task_two_sum_nested(items, target):
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] + items[j] == target:
                return [i, j]
    return []


def task_two_sum_hash(items, target):
    seen = {}
    for index, value in enumerate(items):
        if target - value in seen:
            return [seen[target - value], index]
        seen[value] = index
    return []
