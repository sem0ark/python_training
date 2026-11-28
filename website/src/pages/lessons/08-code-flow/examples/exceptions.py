from contextlib import contextmanager


@contextmanager
def cleanup_marker():
    try:
        yield
    finally:
        print("cleanup")


with cleanup_marker():
    try:
        int("not a number")
    except ValueError:
        print("fallback")
    else:
        print("success")
    finally:
        print("success")
