def task(*inputs):
    (text,) = inputs
    return sum(character.isupper() for character in text)


return_value = task("Hello, PYTHON!")
assert return_value == 7
