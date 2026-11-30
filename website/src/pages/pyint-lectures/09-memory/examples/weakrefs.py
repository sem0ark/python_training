import weakref


class Resource:
    pass


resource = Resource()
reference = weakref.ref(resource)
print(reference() is resource)
print(reference() is None)
