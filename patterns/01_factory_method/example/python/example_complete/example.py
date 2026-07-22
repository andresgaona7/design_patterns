"""A longer Factory Method example used by several parts of an application.

The creator hierarchy owns shipping-related workflows. Its factory method,
``create_shipping_provider``, lets subclasses select the carrier used by checkout,
warehouse, and customer-support operations without carrier-specific conditionals.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from enum import Enum


class ShippingSpeed(Enum):
    STANDARD = "standard"
    EXPRESS = "express"


@dataclass(frozen=True)
class Address:
    name: str
    street: str
    city: str
    postal_code: str
    country: str


@dataclass(frozen=True)
class OrderItem:
    sku: str
    quantity: int
    unit_weight_kg: Decimal

    @property
    def total_weight_kg(self) -> Decimal:
        return self.unit_weight_kg * self.quantity


@dataclass(frozen=True)
class Order:
    number: str
    recipient: Address
    items: tuple[OrderItem, ...]
    speed: ShippingSpeed = ShippingSpeed.STANDARD

    @property
    def total_weight_kg(self) -> Decimal:
        return sum(
            (item.total_weight_kg for item in self.items),
            start=Decimal("0"),
        )


@dataclass(frozen=True)
class ShippingQuote:
    carrier: str
    service: str
    cost: Decimal
    estimated_days: int


@dataclass(frozen=True)
class ShippingLabel:
    tracking_number: str
    carrier: str
    service: str


@dataclass(frozen=True)
class TrackingStatus:
    tracking_number: str
    carrier: str
    message: str


@dataclass(frozen=True)
class FulfillmentResult:
    order_number: str
    quote: ShippingQuote
    label: ShippingLabel
    events: tuple[str, ...]


class ShippingProvider(ABC):
    """Product interface implemented by every concrete carrier adapter."""

    @abstractmethod
    def quote(self, order: Order) -> ShippingQuote:
        """Return a shipping quote for an already validated order."""

    @abstractmethod
    def create_label(self, order: Order, quote: ShippingQuote) -> ShippingLabel:
        """Purchase the quoted service and return its label information."""

    @abstractmethod
    def track(self, tracking_number: str) -> TrackingStatus:
        """Look up a shipment created by this carrier."""


class PostalService(ShippingProvider):
    """Concrete product optimized for inexpensive domestic delivery."""

    def quote(self, order: Order) -> ShippingQuote:
        if order.recipient.country != "US":
            raise ValueError("PostalService supports US addresses only")

        cost = Decimal("4.50") + order.total_weight_kg * Decimal("1.20")
        if order.speed is ShippingSpeed.EXPRESS:
            cost += Decimal("8.00")
            service, estimated_days = "Priority", 2
        else:
            service, estimated_days = "Ground", 5

        return ShippingQuote(
            carrier="PostalService",
            service=service,
            cost=cost.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            estimated_days=estimated_days,
        )

    def create_label(self, order: Order, quote: ShippingQuote) -> ShippingLabel:
        return ShippingLabel(
            tracking_number=f"POST-{order.number}",
            carrier=quote.carrier,
            service=quote.service,
        )

    def track(self, tracking_number: str) -> TrackingStatus:
        if not tracking_number.startswith("POST-"):
            raise ValueError("not a PostalService tracking number")
        return TrackingStatus(
            tracking_number=tracking_number,
            carrier="PostalService",
            message="In transit through the regional postal network",
        )


class ExpressCourier(ShippingProvider):
    """Concrete product that ships internationally and delivers faster."""

    def quote(self, order: Order) -> ShippingQuote:
        international_fee = (
            Decimal("15.00") if order.recipient.country != "US" else Decimal("0")
        )
        cost = (
            Decimal("10.00")
            + order.total_weight_kg * Decimal("2.75")
            + international_fee
        )

        if order.speed is ShippingSpeed.EXPRESS:
            cost += Decimal("12.00")
            service, estimated_days = "Next Day", 1
        else:
            service, estimated_days = "Economy Air", 3

        return ShippingQuote(
            carrier="ExpressCourier",
            service=service,
            cost=cost.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            estimated_days=estimated_days,
        )

    def create_label(self, order: Order, quote: ShippingQuote) -> ShippingLabel:
        country = order.recipient.country.upper()
        return ShippingLabel(
            tracking_number=f"EXP-{country}-{order.number}",
            carrier=quote.carrier,
            service=quote.service,
        )

    def track(self, tracking_number: str) -> TrackingStatus:
        if not tracking_number.startswith("EXP-"):
            raise ValueError("not an ExpressCourier tracking number")
        return TrackingStatus(
            tracking_number=tracking_number,
            carrier="ExpressCourier",
            message="In transit to the destination hub",
        )


@dataclass
class EventLog:
    """A small collaborator shared by the entire fulfillment workflow."""

    entries: list[str] = field(default_factory=list)

    def record(self, message: str) -> None:
        self.entries.append(message)


class OrderFulfillment(ABC):
    """Creator with several operations that share one variable creation step."""

    def __init__(self, event_log: EventLog | None = None) -> None:
        self.event_log = event_log or EventLog()

    @abstractmethod
    def create_shipping_provider(self) -> ShippingProvider:
        """Factory method overridden by concrete creators."""

    def preview_shipping(self, order: Order) -> ShippingQuote:
        """Workflow used by checkout before the customer places an order."""

        self._validate(order)
        provider = self.create_shipping_provider()
        quote = provider.quote(order)
        self.event_log.record(
            f"order {order.number}: previewed {quote.carrier} at {quote.cost}"
        )
        return quote

    def fulfill(self, order: Order) -> FulfillmentResult:
        """Template workflow that uses a product returned by the factory method."""

        self._validate(order)
        self.event_log.record(f"order {order.number}: validated")

        # This is the Factory Method's extension point.  Everything around it is
        # common fulfillment policy and knows only the product interface.
        provider = self.create_shipping_provider()
        self.event_log.record(
            f"order {order.number}: selected {provider.__class__.__name__}"
        )

        quote = provider.quote(order)
        self._approve_cost(quote)
        self.event_log.record(
            f"order {order.number}: approved {quote.cost} {quote.service}"
        )

        label = provider.create_label(order, quote)
        self.event_log.record(
            f"order {order.number}: label {label.tracking_number} created"
        )
        self._notify_customer(order, label)

        return FulfillmentResult(
            order_number=order.number,
            quote=quote,
            label=label,
            events=tuple(self.event_log.entries),
        )

    def track_shipment(self, tracking_number: str) -> TrackingStatus:
        """Workflow used after fulfillment, typically by customer support."""

        if not tracking_number.strip():
            raise ValueError("tracking number is required")

        provider = self.create_shipping_provider()
        status = provider.track(tracking_number)
        self.event_log.record(
            f"shipment {tracking_number}: tracked with {status.carrier}"
        )
        return status

    def _validate(self, order: Order) -> None:
        if not order.number.strip():
            raise ValueError("order number is required")
        if not order.items:
            raise ValueError("an order must contain at least one item")
        if any(item.quantity <= 0 for item in order.items):
            raise ValueError("item quantities must be positive")
        if any(item.unit_weight_kg <= 0 for item in order.items):
            raise ValueError("item weights must be positive")
        if not order.recipient.country.strip():
            raise ValueError("destination country is required")

    def _approve_cost(self, quote: ShippingQuote) -> None:
        if quote.cost > Decimal("100.00"):
            raise ValueError(f"shipping quote {quote.cost} requires manual approval")

    def _notify_customer(self, order: Order, label: ShippingLabel) -> None:
        self.event_log.record(
            f"order {order.number}: notified {order.recipient.name} "
            f"with tracking {label.tracking_number}"
        )


class PostalFulfillment(OrderFulfillment):
    """Concrete creator that supplies the postal product."""

    def create_shipping_provider(self) -> ShippingProvider:
        return PostalService()


class CourierFulfillment(OrderFulfillment):
    """Concrete creator that supplies the express courier product."""

    def create_shipping_provider(self) -> ShippingProvider:
        return ExpressCourier()


class CheckoutService:
    """One application area: displays a quote before purchase."""

    def __init__(self, fulfillment: OrderFulfillment) -> None:
        self.fulfillment = fulfillment

    def show_shipping_option(self, order: Order) -> str:
        quote = self.fulfillment.preview_shipping(order)
        return (
            f"{quote.carrier} {quote.service}: ${quote.cost} "
            f"({quote.estimated_days} day(s))"
        )


class WarehouseService:
    """Another application area: purchases the label and dispatches the order."""

    def __init__(self, fulfillment: OrderFulfillment) -> None:
        self.fulfillment = fulfillment

    def dispatch(self, order: Order) -> FulfillmentResult:
        return self.fulfillment.fulfill(order)


class CustomerSupportService:
    """A third application area: answers tracking questions."""

    def __init__(self, fulfillment: OrderFulfillment) -> None:
        self.fulfillment = fulfillment

    def locate_package(self, tracking_number: str) -> str:
        status = self.fulfillment.track_shipment(tracking_number)
        return f"{status.carrier}: {status.message}"


@dataclass(frozen=True)
class ShippingApplication:
    checkout: CheckoutService
    warehouse: WarehouseService
    customer_support: CustomerSupportService


def build_application(fulfillment: OrderFulfillment) -> ShippingApplication:
    """Composition root: selects one creator for all interested application areas."""

    return ShippingApplication(
        checkout=CheckoutService(fulfillment),
        warehouse=WarehouseService(fulfillment),
        customer_support=CustomerSupportService(fulfillment),
    )


@dataclass(frozen=True)
class ExampleResult:
    checkout_message: str
    fulfillment: FulfillmentResult
    support_message: str


def sample_order() -> Order:
    return Order(
        number="A-1042",
        recipient=Address(
            name="Ada Lovelace",
            street="12 Analytical Engine Way",
            city="London",
            postal_code="SW1A 1AA",
            country="GB",
        ),
        items=(
            OrderItem("BOOK-DESIGN-PATTERNS", 2, Decimal("0.75")),
            OrderItem("MUG-CODE", 1, Decimal("0.40")),
        ),
        speed=ShippingSpeed.EXPRESS,
    )


def run_example() -> ExampleResult:
    """Exercise the same concrete creator from three parts of the application."""

    # Carrier selection happens once. The services receive the creator abstraction;
    # none calls ExpressCourier or create_shipping_provider() directly.
    application = build_application(CourierFulfillment())
    order = sample_order()

    checkout_message = application.checkout.show_shipping_option(order)
    fulfillment = application.warehouse.dispatch(order)
    support_message = application.customer_support.locate_package(
        fulfillment.label.tracking_number
    )
    return ExampleResult(checkout_message, fulfillment, support_message)


if __name__ == "__main__":
    result = run_example()
    shipment = result.fulfillment
    print(f"Checkout: {result.checkout_message}")
    print(f"Order: {shipment.order_number}")
    print(f"Tracking: {shipment.label.tracking_number}")
    print(f"Support: {result.support_message}")
    print("Events:")
    for event in shipment.events:
        print(f"  - {event}")
