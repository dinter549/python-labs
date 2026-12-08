import random

import pytest

from algolab.sorting import insertion_sort, merge_sort


@pytest.mark.parametrize("function", [insertion_sort, merge_sort])
@pytest.mark.parametrize(
    "values, expected",
    [
        ([], []),
        ([7], [7]),
        ([1, 2, 3], [1, 2, 3]),
        ([3, 2, 1], [1, 2, 3]),
        ([2, 1, 2, 1], [1, 1, 2, 2]),
        ([-3, -1, -7], [-7, -3, -1]),
        ([5, -2, 4, 5, 0, 1], [-2, 0, 1, 4, 5, 5]),
    ],
)
def test_sort_result(function, values, expected):
    original = values.copy()

    result = function(values)

    assert result == expected
    assert values == original
    assert result is not values


@pytest.mark.parametrize("function", [insertion_sort, merge_sort])
@pytest.mark.parametrize(
    "invalid",
    [
        (3, 1, 2),
        "312",
        None,
        [1, 2.5],
        [1, "2"],
        [True],
        [None],
    ],
)
def test_sort_invalid_type(function, invalid):
    with pytest.raises(TypeError):
        function(invalid)


@pytest.mark.parametrize("function", [insertion_sort, merge_sort])
@pytest.mark.parametrize("seed", [0, 1, 42])
def test_sort_random(function, seed):
    rng = random.Random(seed)
    values = [rng.randint(-100, 100) for _ in range(100)]
    expected = sorted(values)

    assert function(values) == expected
