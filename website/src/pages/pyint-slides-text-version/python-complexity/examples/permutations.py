def task_recursive_permutations(items):
    if len(items) <= 1:
        return [items]
    result = []
    for index, item in enumerate(items):
        remaining = items[:index] + items[index + 1 :]
        result.extend(
            [
                [item] + permutation
                for permutation in task_recursive_permutations(remaining)
            ]
        )
    return result


def task_count_permutations(items):
    count = 1
    for value in range(2, len(items) + 1):
        count *= value
    return count
