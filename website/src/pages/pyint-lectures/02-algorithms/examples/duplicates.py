def task_nested_duplicates(items):
    for index, value in enumerate(items):
        for other in items[index + 1 :]:
            if value == other:
                return True
    return False


def task_set_duplicates(items):
    seen = set()
    for value in items:
        if value in seen:
            return True
        seen.add(value)
    return False
