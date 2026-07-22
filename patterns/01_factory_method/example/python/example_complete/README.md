# Factory Method Example 2: Order Fulfillment

This longer example models shipping operations used in different parts of an
application. The concrete creator is selected once and shared by:

- `CheckoutService`, which calls `preview_shipping()`;
- `WarehouseService`, which calls `fulfill()`; and
- `CustomerSupportService`, which calls `track_shipment()`.

Each public operation belongs to `OrderFulfillment` and internally calls
`create_shipping_provider()`. Client services never call the factory method or
instantiate a concrete carrier themselves.

The algorithm calls the `create_shipping_provider()` factory method. Its subclasses
choose the concrete product:

| Concrete creator | Concrete product |
| --- | --- |
| `PostalFulfillment` | `PostalService` |
| `CourierFulfillment` | `ExpressCourier` |

Both products implement `ShippingProvider`, so the creator's workflows do not need a
conditional for carrier selection. Adding another carrier means implementing a new
product and creator; those workflows stay unchanged.

## Selecting the factory once

`build_application()` is the composition root. It receives the chosen creator and
passes that same object to every area that needs shipping behavior:

```python
creator = CourierFulfillment()
application = build_application(creator)

option = application.checkout.show_shipping_option(order)
shipment = application.warehouse.dispatch(order)
location = application.customer_support.locate_package(
    shipment.label.tracking_number
)
```

Changing only the composition selects another product everywhere:

```python
application = build_application(PostalFulfillment())
```

This is preferable to calling `create_shipping_provider()` from checkout, warehouse,
or support. The creator keeps product construction encapsulated and gives each client
a meaningful workflow-level operation.

Run the demonstration:

```bash
cd patterns/01_factory_method/example/python/example2
python example.py
```

Run its tests:

```bash
python -m pytest test_example.py
```
