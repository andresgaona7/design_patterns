from typing import Protocol

class OrderState(Protocol):
    def next(self) -> "OrderState": ...
    def label(self) -> str: ...

class Draft:
    def next(self) -> OrderState:
        return Paid()
    def label(self) -> str:
        return "draft"

class Paid:
    def next(self) -> OrderState:
        return Shipped()
    def label(self) -> str:
        return "paid"

class Shipped:
    def next(self) -> OrderState:
        return self
    def label(self) -> str:
        return "shipped"

class Order:
    def __init__(self) -> None:
        self.state: OrderState = Draft()

    def advance(self) -> str:
        self.state = self.state.next()
        return self.state.label()

def run_example() -> list[str]:
    order = Order()
    return [order.advance(), order.advance()]
