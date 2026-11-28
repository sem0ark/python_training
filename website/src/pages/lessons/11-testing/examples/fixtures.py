def answer_fixture():
    print("setup")
    try:
        yield 42
    finally:
        print("teardown")


fixture = answer_fixture()
answer = next(fixture)
print(answer)
try:
    next(fixture)
except StopIteration:
    pass
