class Stack:
    """Стек: последний добавленный элемент извлекается первым.

    Методы pop и peek вызывают IndexError, если стек пуст.
    """

    def __init__(self):
        self._items = []

    def push(self, value):
        self._items.append(value)

    def pop(self):
        if not self._items:
            raise IndexError("Стек пуст")

        return self._items.pop()

    def peek(self):
        if not self._items:
            raise IndexError("Стек пуст")

        return self._items[-1]

    def __len__(self):
        return len(self._items)

    def __bool__(self):
        return bool(self._items)
