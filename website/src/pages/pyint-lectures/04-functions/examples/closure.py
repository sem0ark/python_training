def make_adder(amount):
    def add(value):
        return value + amount

    return add


add_ten = make_adder(10)
print(add_ten(32))
