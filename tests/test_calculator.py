
import pytest
from tools import calculator


@pytest.mark.parametrize(
    "operation, operand1, operand2, expected",
    [
        ("addition", 10, 20, 30),
        ("subtraction", 50, 20, 30),
        ("multiplication", 5, 10, 50),
        ("division", 100, 5, 20),
    ],
)
def test_valid_calculations(operation, operand1, operand2, expected):
    result = calculator(operation, operand1, operand2)
    assert result == {"result": expected}


def test_division_by_zero():
    result = calculator("division", 10, 0)
    assert "error" in result


def test_invalid_operation():
    result = calculator("square_root", 10, 2)
    assert "error" in result
