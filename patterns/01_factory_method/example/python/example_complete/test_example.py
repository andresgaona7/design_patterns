from decimal import Decimal

import pytest

from example import (
    Address,
    CheckoutService,
    CourierFulfillment,
    CustomerSupportService,
    EventLog,
    Order,
    OrderItem,
    PostalFulfillment,
    ShippingSpeed,
    WarehouseService,
    build_application,
    run_example,
)


def make_domestic_order(
    *, speed: ShippingSpeed = ShippingSpeed.STANDARD
) -> Order:
    return Order(
        number="B-2000",
        recipient=Address(
            name="Grace Hopper",
            street="1 Compiler Lane",
            city="Arlington",
            postal_code="22201",
            country="US",
        ),
        items=(OrderItem("KEYBOARD", 2, Decimal("1.25")),),
        speed=speed,
    )


def test_postal_creator_uses_postal_product_in_shared_workflow():
    result = PostalFulfillment().fulfill(make_domestic_order())

    assert result.quote.carrier == "PostalService"
    assert result.quote.service == "Ground"
    assert result.quote.cost == Decimal("7.50")
    assert result.label.tracking_number == "POST-B-2000"
    assert result.events[0] == "order B-2000: validated"
    assert result.events[-1].endswith("tracking POST-B-2000")


def test_courier_creator_changes_product_without_changing_workflow():
    result = CourierFulfillment().fulfill(
        make_domestic_order(speed=ShippingSpeed.EXPRESS)
    )

    assert result.quote.carrier == "ExpressCourier"
    assert result.quote.service == "Next Day"
    assert result.quote.cost == Decimal("28.88")
    assert result.quote.estimated_days == 1
    assert result.label.tracking_number == "EXP-US-B-2000"
    assert len(result.events) == 5


def test_longer_example_runs_with_an_international_order():
    result = run_example()

    assert result.checkout_message == "ExpressCourier Next Day: $42.23 (1 day(s))"
    assert result.fulfillment.order_number == "A-1042"
    assert result.fulfillment.quote.cost == Decimal("42.23")
    assert result.fulfillment.label.tracking_number == "EXP-GB-A-1042"
    assert result.support_message == (
        "ExpressCourier: In transit to the destination hub"
    )


def test_one_creator_can_be_shared_by_different_application_areas():
    creator = PostalFulfillment()
    application = build_application(creator)
    order = make_domestic_order()

    option = application.checkout.show_shipping_option(order)
    shipment = application.warehouse.dispatch(order)
    location = application.customer_support.locate_package(
        shipment.label.tracking_number
    )

    assert option == "PostalService Ground: $7.50 (5 day(s))"
    assert shipment.label.tracking_number == "POST-B-2000"
    assert location == (
        "PostalService: In transit through the regional postal network"
    )
    assert application.checkout.fulfillment is creator
    assert application.warehouse.fulfillment is creator
    assert application.customer_support.fulfillment is creator


def test_application_areas_depend_on_creator_abstraction():
    creator = CourierFulfillment()

    assert isinstance(CheckoutService(creator).fulfillment, CourierFulfillment)
    assert isinstance(WarehouseService(creator).fulfillment, CourierFulfillment)
    assert isinstance(CustomerSupportService(creator).fulfillment, CourierFulfillment)


def test_postal_product_rejects_an_unsupported_destination():
    with pytest.raises(ValueError, match="US addresses only"):
        PostalFulfillment().fulfill(run_example_order())


def test_validation_happens_before_the_factory_method_is_needed():
    log = EventLog()
    invalid_order = Order(
        number="EMPTY-1",
        recipient=make_domestic_order().recipient,
        items=(),
    )

    with pytest.raises(ValueError, match="at least one item"):
        CourierFulfillment(log).fulfill(invalid_order)

    assert log.entries == []


def run_example_order() -> Order:
    """An international order used to exercise the postal restriction."""

    order = make_domestic_order()
    return Order(
        number=order.number,
        recipient=Address(
            name=order.recipient.name,
            street=order.recipient.street,
            city="Toronto",
            postal_code="M5V 3L9",
            country="CA",
        ),
        items=order.items,
        speed=order.speed,
    )
