def insertion_sort(values: list[int]) -> list[int]:
    """Возвращает новый список целых чисел по возрастанию.

    Исходный список не изменяется.
    Если передан не список или в нём есть нецелые элементы,
    вызывает TypeError.
    """
    if not isinstance(values, list):
        raise TypeError("Ожидается список")

    if any(type(value) is not int for value in values):
        raise TypeError("Все элементы должны быть целыми числами")

    result = values.copy()

    for i in range(1, len(result)):
        current = result[i]
        j = i - 1

        while j >= 0 and result[j] > current:
            result[j + 1] = result[j]
            j -= 1

        result[j + 1] = current

    return result


def merge_sort(values: list[int]) -> list[int]:
    """Возвращает новый список целых чисел по возрастанию.

    Исходный список не изменяется.
    Если передан не список или в нём есть нецелые элементы,
    вызывает TypeError.
    """
    if not isinstance(values, list):
        raise TypeError("Ожидается список")

    if any(type(value) is not int for value in values):
        raise TypeError("Все элементы должны быть целыми числами")

    if len(values) <= 1:
        return values.copy()

    middle = len(values) // 2

    left = merge_sort(values[:middle])
    right = merge_sort(values[middle:])

    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])

    return result
