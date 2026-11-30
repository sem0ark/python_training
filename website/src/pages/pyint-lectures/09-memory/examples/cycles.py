import gc


class Node:
    def __init__(self):
        self.link = None


first = Node()
second = Node()
first.link = second
second.link = first
del first, second
print(gc.collect())
