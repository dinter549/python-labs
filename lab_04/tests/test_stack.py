import pytest

from algolab.stack import Stack


def test_new_stack():
    stack = Stack()

    assert len(stack) == 0
    assert bool(stack) is False


def test_stack_operations():
    stack = Stack()

    stack.push(10)
    stack.push(20)

    assert len(stack) == 2
    assert bool(stack) is True

    assert stack.peek() == 20
    assert len(stack) == 2

    assert stack.pop() == 20
    assert len(stack) == 1

    assert stack.pop() == 10
    assert len(stack) == 0
    assert bool(stack) is False


@pytest.mark.parametrize("operation", ["pop", "peek"])
def test_empty_stack_error(operation):
    stack = Stack()

    with pytest.raises(IndexError, match="Стек пуст"):
        getattr(stack, operation)()


def test_stacks_are_independent():
    first = Stack()
    second = Stack()

    first.push(10)

    assert len(first) == 1
    assert len(second) == 0
