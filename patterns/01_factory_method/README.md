# Factory Method

Factory Method moves the decision about **which concrete object to create** behind an
overridable method. The rest of an algorithm can work with a common interface without
knowing the concrete class it received.

> **In one sentence:** a base creator defines a workflow, while subclasses decide
> which product that workflow uses.

## Contents

- [The design problem](#the-design-problem)
- [How the pattern works](#how-the-pattern-works)
- [Worked example](#worked-example)
- [When to use it](#when-to-use-it)
- [Tradeoffs](#tradeoffs)
- [Python and C++](#python-and-c)
- [Common mistakes](#common-mistakes)
- [Exercises](#exercises)
- [Review checklist](#review-checklist)

## The Design Problem

Suppose an application initially sends only email notifications:

```python
class BuildMonitor:
    def report_success(self) -> str:
        notification = EmailNotification()
        return notification.send("build complete")
```

This is a good, simple design while email is the only option. Later, the same workflow
must support SMS, push notifications, and test doubles. A common first revision puts
selection into the workflow:

```python
class BuildMonitor:
    def report_success(self, channel: str) -> str:
        if channel == "email":
            notification = EmailNotification()
        elif channel == "sms":
            notification = SmsNotification()
        else:
            raise ValueError(channel)

        # Shared policy may grow here: audit, retry, metrics, and so on.
        return notification.send("build complete")
```

One small conditional is not automatically a problem. The pressure appears when
product variants and shared policy evolve independently:

- `BuildMonitor` must know every concrete notification class.
- Every new channel requires editing the selection branch.
- Other workflows may duplicate the construction rules.
- Product selection is mixed with the policy for using the product.

Factory Method separates these two reasons to change.

## How the Pattern Works

```text
                  calls create()
NotificationCreator -------------> Notification
        |                                |
        | notify(message)                | send(message)
        |                                |
   +----+-----+                    +-----+------+
   |          |                    |            |
EmailCreator SmsCreator     EmailNotification SmsNotification
```

The four roles are:

| Role | In this chapter | Responsibility |
| --- | --- | --- |
| Product | `Notification` | Defines what every created object can do |
| Concrete product | `EmailNotification`, `SmsNotification` | Implements product-specific behavior |
| Creator | `NotificationCreator` | Defines the stable workflow and declares `create()` |
| Concrete creator | `EmailCreator`, `SmsCreator` | Overrides `create()` to choose a product |

The pattern separates two decisions:

1. **How is the product used?** `NotificationCreator.notify()` defines this stable
   workflow.
2. **Which product is created?** The overridable `create()` factory method decides.

```python
class NotificationCreator:
    def create(self) -> Notification:
        raise NotImplementedError

    def notify(self, message: str) -> str:
        notification = self.create()  # Variable construction step
        return notification.send(message)  # Stable workflow
```

A concrete creator supplies only the variable step:

```python
class EmailCreator(NotificationCreator):
    def create(self) -> Notification:
        return EmailNotification()
```

Calling a method `create()` does not by itself make a design Factory Method. The key
is that overriding the creation step changes the product used by a larger, reusable
creator operation.

The application still chooses `EmailCreator` or `SmsCreator`. Selection logic has
moved to configuration, startup, or another composition boundary; it has not vanished.

## Worked Example

The runnable example implements the notification design in both languages:

```text
example/
├── python/
│   ├── example.py
│   └── test_example.py
└── cpp/
    ├── example.cpp
    ├── example.hpp
    ├── main.cpp
    ├── test_example.cpp
    └── CMakeLists.txt
```

Start from the client call:

```python
EmailCreator().notify("build complete")
```

1. The client selects `EmailCreator`.
2. The inherited `notify()` workflow calls `self.create()`.
3. Dynamic dispatch invokes `EmailCreator.create()`.
4. It returns an `EmailNotification` through the `Notification` interface.
5. `notify()` calls `send()` without knowing the concrete product type.

The same inherited workflow works with `SmsCreator`; only the factory method changes.
To add push delivery, introduce `PushNotification` and `PushCreator`. The base
`notify()` method remains untouched.

Run the Python example:

```bash
cd example/python
python -m pytest
```

Build and test the C++17 example:

```bash
cd example/cpp
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

## When to Use It

Factory Method fits when:

- a shared operation works with several interchangeable product types;
- a base class knows **when and how to use** an object, but subclasses should decide
  **which object** is used;
- adding a product should not require editing the shared workflow; or
- a framework needs an extension point for application-specific objects.

Prefer direct construction when there is one stable product. Prefer a small factory
function or injected callable when there is no meaningful creator workflow.

### Similar Ideas

- A **simple factory function** selects and returns an object, often with an
  `if`/`match`. It does not rely on subclasses overriding a method.
- **Factory Method** delegates one construction step to subclasses while retaining
  the surrounding workflow.
- **Abstract Factory** creates a family of related products, usually through several
  factory methods.

## Tradeoffs

### Benefits

- Product construction is isolated from product use.
- Shared workflow code depends on the product abstraction.
- New products can be introduced without changing that workflow.
- A test creator can supply a test product to exercise the workflow in isolation.

### Costs

- A small variation may require another creator subclass.
- The hierarchy can become noisy if construction is the only behavior involved.
- The application still needs code that selects a concrete creator.

## Python and C++

Python can express the classic class hierarchy directly, but protocols, duck typing,
or a passed factory callable may achieve the same flexibility with less ceremony:

```python
def notify(make_notification, message: str) -> str:
    return make_notification().send(message)

notify(EmailNotification, "build complete")
```

Use the class-based form when the creator has a meaningful workflow or subclass-based
extension is intentional.

C++ makes interface boundaries, ownership, and lifetimes explicit. In the example,
the private virtual `create()` method returns `std::unique_ptr<Notification>`. A base
class operation can call this private virtual method, and dynamic dispatch still
selects the concrete creator's override. The smart pointer destroys the temporary
product automatically after `send()` returns.

## Common Mistakes

### Treating any factory as Factory Method

A standalone function containing `if channel == ...` is a simple factory. The classic
Factory Method pattern uses an overridable construction step inside a creator with a
larger reusable operation.

### Exposing only `create()`

If clients ask the creator for a product and then perform all work themselves, the
creator has little value beyond construction. Look for a stable operation such as
`notify()` that belongs in the base creator.

### Depending on concrete products

The base creator should use only the product interface. A type check or cast to
`EmailNotification` inside `notify()` defeats the separation.

### Creating a class explosion too early

If construction is the only varying behavior, a factory function or injected callable
may be clearer—especially in Python.

### Testing class structure instead of behavior

Prefer assertions about the public operation. Tests that require exact subclass names
or inspect private factory calls make harmless refactoring difficult.

## Exercise

Python and C++ now follow one shared [report-export exercise](exercise/README.md).
Both implementations use the same roles, behavior, output, validation rules, and
extension test. The language-specific sections explain only the differences in syntax,
interfaces, testing, and ownership.

The exercise intentionally has no reference solution. Use the worked examples to
review the pattern, but solve the task from its requirements and behavioral tests.

## Review Checklist

- Can you identify the product, creator, factory method, and concrete implementations?
- Can you explain which workflow is stable and which construction step varies?
- Does the base creator depend only on the product interface?
- Can a new product be added without editing the shared workflow?
- Are tests written against public behavior rather than class structure?
- Would direct construction, a function, or dependency injection be simpler here?

### Final Mental Check

Ask: **If I add `PushNotification`, can the shared notification workflow remain
untouched?** If yes, the construction decision has probably been separated well.
