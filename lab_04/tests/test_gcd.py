import pytest

from algolab.gcd import gcd_iterative, gcd_recursive


@pytest.mark.parametrize("function", [gcd_iterative, gcd_recursive])
@pytest.mark.parametrize(
    "a, b, expected",
    [
        (48, 18, 6),
        (18, 48, 6),
        (-48, 18, 6),
        (48, -18, 6),
        (0, 7, 7),
        (7, 0, 7),
        (0, 0, 0),
        (17, 13, 1),
    ],
)
def test_gcd_result(function, a, b, expected):
    assert function(a, b) == expected


@pytest.mark.parametrize("function", [gcd_iterative, gcd_recursive])
@pytest.mark.parametrize("invalid", [3.5, "48", None, True, [48]])
def test_gcd_invalid_type(function, invalid):
    with pytest.raises(TypeError):
        function(invalid, 18)

    with pytest.raises(TypeError):
        function(48, invalid)
