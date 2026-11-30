def task_naive_matrix_multiply(left, right):
    size = len(left)
    return [
        [
            sum(left[row][index] * right[index][column] for index in range(size))
            for column in range(size)
        ]
        for row in range(size)
    ]


def task_transposed_matrix_multiply(left, right):
    columns = list(zip(*right))
    return [
        [
            sum(
                left_value * right_value for left_value, right_value in zip(row, column)
            )
            for column in columns
        ]
        for row in left
    ]


def task_strassen_multiply(left, right):
    size = len(left)
    padded_size = 1
    while padded_size < size:
        padded_size *= 2

    def pad(matrix):
        return [row + [0] * (padded_size - len(row)) for row in matrix] + [
            [0] * padded_size for _ in range(padded_size - len(matrix))
        ]

    def add(first, second, sign=1):
        return [
            [
                first[row][column] + sign * second[row][column]
                for column in range(len(first))
            ]
            for row in range(len(first))
        ]

    def multiply(first, second):
        if len(first) == 1:
            return [[first[0][0] * second[0][0]]]

        middle = len(first) // 2

        def split(matrix):
            return (
                [row[:middle] for row in matrix[:middle]],
                [row[middle:] for row in matrix[:middle]],
                [row[:middle] for row in matrix[middle:]],
                [row[middle:] for row in matrix[middle:]],
            )

        first_11, first_12, first_21, first_22 = split(first)
        second_11, second_12, second_21, second_22 = split(second)
        product_1 = multiply(add(first_11, first_22), add(second_11, second_22))
        product_2 = multiply(add(first_21, first_22), second_11)
        product_3 = multiply(first_11, add(second_12, second_22, -1))
        product_4 = multiply(first_22, add(second_21, second_11, -1))
        product_5 = multiply(add(first_11, first_12), second_22)
        product_6 = multiply(add(first_21, first_11, -1), add(second_11, second_12))
        product_7 = multiply(add(first_12, first_22, -1), add(second_21, second_22))

        result_11 = add(add(add(product_1, product_4), product_5, -1), product_7)
        result_12 = add(product_3, product_5)
        result_21 = add(product_2, product_4)
        result_22 = add(add(add(product_1, product_3, -1), product_2, -1), product_6)
        return [result_11[row] + result_12[row] for row in range(middle)] + [
            result_21[row] + result_22[row] for row in range(middle)
        ]

    result = multiply(pad(left), pad(right))
    return [row[:size] for row in result[:size]]
