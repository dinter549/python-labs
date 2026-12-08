def gcd_iterative(a: int, b: int) -> int:
    """Возвращает НОД двух целых чисел. Для пары (0, 0) возвращает 0."""
    if type(a) is not int or type(b) is not int:
        raise TypeError("Аргументы должны быть целыми числами")

    a = abs(a)
    b = abs(b)

    while b != 0:
        a, b = b, a % b

    return a


def gcd_recursive(a: int, b: int) -> int:
    """Возвращает НОД двух целых чисел. Для пары (0, 0) возвращает 0."""
    if type(a) is not int or type(b) is not int:
        raise TypeError("Аргументы должны быть целыми числами")

    a = abs(a)
    b = abs(b)

    if b == 0:
        return a

    return gcd_recursive(b, a % b)
