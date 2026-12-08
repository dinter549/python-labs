import csv
from pathlib import Path
from statistics import median
from time import perf_counter

from algolab.datasets import generate_data
from algolab.sorting import insertion_sort, merge_sort


def measure(function, values, repeats):
    times = []
    expected = sorted(values)

    for _ in range(repeats):
        current = values.copy()

        start = perf_counter()
        result = function(current)
        elapsed = perf_counter() - start

        if result != expected:
            raise ValueError("Сортировка вернула неверный результат")

        times.append(elapsed)

    return times


def main():
    sizes = [100, 1000, 10000]
    kinds = ["random", "sorted", "reverse", "nearly_sorted", "duplicates"]
    functions = [insertion_sort, merge_sort]
    repeats = 5
    seed = 42
    rows = []

    for size in sizes:
        for kind in kinds:
            values = generate_data(size, kind, seed=seed)

            for function in functions:
                times = measure(function, values, repeats)
                seconds = median(times)

                rows.append([
                    function.__name__,
                    size,
                    kind,
                    seed,
                    repeats,
                    seconds,
                ])

                print(
                    f"{function.__name__}: "
                    f"size={size}, kind={kind}, "
                    f"median={seconds:.6f} с",
                    flush=True,
                )

    output = Path(__file__).with_name("benchmark.csv")

    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "algorithm",
            "size",
            "kind",
            "seed",
            "repeats",
            "median_seconds",
        ])
        writer.writerows(rows)

    print(f"Результаты сохранены: {output}")


if __name__ == "__main__":
    main()
