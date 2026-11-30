def task(n):
    left = [[(row + column) % 10 for column in range(n)] for row in range(n)]
    right = [[(row * column + 1) % 10 for column in range(n)] for row in range(n)]
    return [left, right]
