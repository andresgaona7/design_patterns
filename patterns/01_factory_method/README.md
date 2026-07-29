# Factory Method

Factory Method is a creational design pattern that lets a parent class define **how
an object is used**, while subclasses decide **which concrete object is created**.

The factory method is the overridable creation step. It allows the rest of the
workflow to depend on an interface instead of a concrete class.

> A creator defines the workflow; concrete creators choose the product used by that
> workflow.

This explanation follows the progression in
[Geekific's Factory Method video](https://www.youtube.com/watch?v=EdFq_JIThqM):
first recognize the limitation of a simple factory, then move the creation decision
into subclasses.

## The problem

Imagine a notification workflow that supports email and SMS. A simple factory can
choose the correct notification with a conditional:

```python
def create_notification(channel: str) -> Notification:
    if channel == "email":
        return EmailNotification()
    if channel == "sms":
        return SmsNotification()
    raise ValueError(channel)
```

This centralizes object creation, but the factory must be edited whenever a new
notification type is added. The selection logic remains coupled to every concrete
product.

Factory Method replaces that conditional with polymorphism. Each creator subclass
implements the creation decision for one product.

## The solution

The pattern has four roles:

| Role | Notification example | Responsibility |
| --- | --- | --- |
| Product | `Notification` | Declares the interface used by the workflow |
| Concrete product | `EmailNotification`, `SmsNotification` | Implements the product interface |
| Creator | `NotificationCreator` | Defines the workflow and declares the factory method |
| Concrete creator | `EmailCreator`, `SmsCreator` | Overrides the factory method to create a product |

```text
NotificationCreator
  notify(message)                 Notification
  create() ---------------------> send(message)
      ^                                  ^
      |                                  |
  EmailCreator                    EmailNotification
  SmsCreator                      SmsNotification
```

The creator contains the stable operation:

```python
class NotificationCreator:
    def create(self) -> Notification:
        raise NotImplementedError

    def notify(self, message: str) -> str:
        notification = self.create()
        return notification.send(message)
```

Concrete creators implement only the part that varies:

```python
class EmailCreator(NotificationCreator):
    def create(self) -> Notification:
        return EmailNotification()


class SmsCreator(NotificationCreator):
    def create(self) -> Notification:
        return SmsNotification()
```

When the client calls:

```python
EmailCreator().notify("build complete")
```

the following happens:

1. `EmailCreator` inherits the `notify()` workflow.
2. `notify()` calls the factory method, `create()`.
3. Dynamic dispatch selects `EmailCreator.create()`.
4. The factory method returns an `EmailNotification` through the `Notification`
   interface.
5. `notify()` calls `send()` without knowing which concrete product it received.

Changing the creator changes the product, but not the workflow:

```python
SmsCreator().notify("build complete")
```

To support push notifications, add `PushNotification` and `PushCreator`.
`NotificationCreator.notify()` does not need to change.

## What makes it Factory Method?

A method named `create()` is not enough. Factory Method requires:

- a product interface shared by multiple concrete products;
- a creator operation that works with that interface; and
- an overridable factory method that supplies the product to the creator operation.

A **simple factory** usually selects a product with an `if` or `match` in one
function. A **Factory Method** delegates that choice to creator subclasses.

The client still chooses a concrete creator, usually during application startup or
configuration. The pattern moves product selection out of the reusable workflow; it
does not eliminate selection entirely.

## When to use it

Use Factory Method when a shared workflow must work with different product types and
subclasses are the intended extension mechanism. It is particularly useful when
adding a product should not require changing the code that uses products.

If there is no meaningful creator workflow, direct construction, a factory function,
or dependency injection is usually simpler. The main cost of Factory Method is the
extra creator subclass required for each variation.

Runnable implementations are available in
[Python](example/python/example_basic/example.py) and
[C++](example/cpp/example.cpp).
