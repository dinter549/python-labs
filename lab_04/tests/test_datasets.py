import pytest

from algolab.datasets import generate_data


KINDS = ["random", "sorted", "reverse", "nearly_sorted", "duplicates"]


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("size", [0, 1, 100])
def test_data_size_and_type(kind, size):
    values = generate_data(size, kind, seed=42)

    assert isinstance(values, list)
    assert len(values) == size
    assert all(type(value) is int for value in values)


@pytest.mark.parametrize("kind", KINDS)
def test_same_seed(kind):
    first = generate_data(100, kind, seed=42)
    second = generate_data(100, kind, seed=42)

    assert first == second
    assert first is not second


@pytest.mark.parametrize("kind", ["random", "nearly_sorted", "duplicates"])
def test_different_seeds(kind):
    first = generate_data(100, kind, seed=1)
    second = generate_data(100, kind, seed=42)

    assert first != second


@pytest.mark.parametrize(
    "kind, expected",
    [
        ("sorted", [0, 1, 2, 3, 4]),
        ("reverse", [4, 3, 2, 1, 0]),
    ],
)
def test_ordered_data(kind, expected):
    assert generate_data(5, kind) == expected


def test_nearly_sorted_data():
    values = generate_data(100, "nearly_sorted", seed=42)

    assert sorted(values) == list(range(100))

    changed = sum(value != index for index, value in enumerate(values))
    assert 0 < changed <= 10


def test_duplicate_data():
    values = generate_data(100, "duplicates", seed=42)

    assert len(set(values)) <= 7
    assert all(-3 <= value <= 3 for value in values)


def test_random_data():
    values = generate_data(100, seed=42)

    assert all(-100 <= value <= 100 for value in values)


@pytest.mark.parametrize("size", [2.5, "10", True])
def test_invalid_size_type(size):
    with pytest.raises(TypeError):
        generate_data(size)


def test_negative_size():
    with pytest.raises(ValueError):
        generate_data(-1)


@pytest.mark.parametrize("seed", [2.5, "42", True])
def test_invalid_seed_type(seed):
    with pytest.raises(TypeError):
        generate_data(10, seed=seed)


def test_unknown_kind():
    with pytest.raises(ValueError):
        generate_data(10, "unknown")
