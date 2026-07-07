from typing import Protocol

class PricingStrategy(Protocol):
    def total(self, subtotal: float) -> float: ...

class RegularPricing:
    def total(self, subtotal: float) -> float:
        return subtotal

class HolidayDiscount:
    def total(self, subtotal: float) -> float:
        return subtotal * 0.8

class Cart:
    def __init__(self, pricing: PricingStrategy) -> None:
        self.pricing = pricing

    def checkout(self, subtotal: float) -> float:
        return self.pricing.total(subtotal)

def run_example() -> tuple[float, float]:
    return Cart(RegularPricing()).checkout(100), Cart(HolidayDiscount()).checkout(100)
