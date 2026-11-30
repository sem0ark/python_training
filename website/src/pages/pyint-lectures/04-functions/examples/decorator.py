from functools import wraps


def traced(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper


@traced
def add(left, right):
    return left + right


print(add(5, 7))
print(add.__name__)
