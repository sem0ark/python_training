def task_concatenation(chars):
    result = ""
    for char in chars:
        result += char  # O(n²) - new string each time
    return result


def task_join(chars):
    # O(n) - single allocation
    return "".join(chars)
