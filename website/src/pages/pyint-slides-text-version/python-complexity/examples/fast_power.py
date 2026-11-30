MOD = 1_000_007


def task_power_loop(base, exponent):
    result = 1
    for _ in range(exponent):
        result = result * base % MOD
    return result


def task_power_squaring(base, exponent):
    result, factor = 1, base % MOD
    while exponent:
        if exponent & 1:
            result = result * factor % MOD
        factor = factor * factor % MOD
        exponent >>= 1
    return result


def task_builtin_pow(base, exponent):
    return pow(base, exponent, MOD)
