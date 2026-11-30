import threading

counter = 0
lock = threading.Lock()


def increment_many():
    global counter
    for _ in range(100):
        with lock:
            counter += 1


increment_many()
increment_many()

print(counter)
