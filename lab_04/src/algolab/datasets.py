import random


def generate_data(
    size: int,
    kind: str = "random",
    seed: int | None = None,
) -> list[int]:
    """Создаёт набор типа kind длиной size, seed задаёт воспроизводимость.

    TypeError: неверный тип size или seed.
    ValueError: отрицательный size или неизвестный kind.
    """
    if type(size) is not int:
        raise TypeError("Размер должен быть целым числом")

    if size < 0:
        raise ValueError("Размер не может быть отрицательным")

    if seed is not None and type(seed) is not int:
        raise TypeError("Seed должен быть целым числом или None")

    rng = random.Random(seed)

    if kind == "random":
        return [rng.randint(-size, size) for _ in range(size)]

    if kind == "sorted":
        return list(range(size))

    if kind == "reverse":
        return list(range(size - 1, -1, -1))

    if kind == "nearly_sorted":
        values = list(range(size))

        if size > 1:
            for _ in range(max(1, size // 20)):
                index = rng.randrange(size - 1)
                values[index], values[index + 1] = (
                    values[index + 1],
                    values[index],
                )

        return values

    if kind == "duplicates":
        return [rng.randint(-3, 3) for _ in range(size)]

    raise ValueError("Неизвестный тип набора")
