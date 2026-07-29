# Builder

Builder is a creational design pattern that constructs a complex object one step at
a time. It separates **how an object is assembled** from **what is ultimately
produced**, so the same construction process can create different representations.

## The Problem

An object with many required and optional parts often leads to one of these designs:

- one large constructor with many positional arguments;
- many overloaded constructors for different combinations of optional values; or
- construction logic scattered throughout the client code.

For example, a report might be created like this:

```python
report = Report("Sprint", ["Done"], "", None, "v1", False)
```

The call does not explain what each value means, optional values need placeholders,
and every client must know how to create a valid `Report`.

## The Basic Builder

Builder moves that construction logic into a separate object. The builder holds the
parts being assembled, exposes a clearly named method for each construction step,
and returns the finished product from `build()`:

```python
report = (
    ReportBuilder()
    .titled("Sprint")
    .add_section("Done")
    .with_footer("v1")
    .build()
)
```

Each method changes the builder's in-progress state and returns the builder so calls
can be chained. `build()` is the single place that creates the product, which also
makes it a natural place to validate required fields and enforce invariants.

This basic form is often enough. It does not require a common builder interface or a
Director.

## Adding a Director

Sometimes different clients repeat the same sequence of builder calls. A
**Director** extracts that sequence into a reusable construction recipe:

```python
def make_full_report(builder, release):
    builder.reset()
    builder.set_title(release.product)
    builder.add_heading("Overview")
    builder.add_paragraph(release.overview)
    return builder.build()
```

The Director decides **which steps run and in what order**. The concrete builder
decides **how those steps are represented**.

A Director is optional. Use one when construction recipes are repeated or when the
client should not know the assembly steps. If the client needs a one-off
configuration, it can call the builder directly.

## Different Representations from the Same Process

The full pattern becomes most useful when multiple builders implement the same
construction steps:

```text
                         construction steps
Client ──> Director ─────────────────────────> Builder interface
                                                    │
                              ┌─────────────────────┴────────────────────┐
                              ▼                                          ▼
                    Markdown builder                              HTML builder
                              │                                          │
                              ▼                                          ▼
                    Markdown document                              HTML document
```

The Director depends on the builder interface rather than a concrete product.
Consequently, the same report recipe can produce Markdown or HTML without putting
format-specific conditionals in the Director.

## Pattern Roles

| Role | Responsibility |
| --- | --- |
| **Product** | The object produced after all required steps are complete. |
| **Builder** | Declares the construction steps available to a recipe. |
| **Concrete Builder** | Stores intermediate state and implements each step for one representation. |
| **Director** | Optionally defines reusable sequences of construction steps. |
| **Client** | Chooses a builder and either calls it directly or gives it to a Director. |

The builders do not need to return products of the same class. They only need to
understand the steps expected by the Director.

## When to Use It

Builder is a good fit when:

- a constructor has become long, unclear, or dominated by optional parameters;
- an object must be assembled through ordered steps or validated before creation;
- the same object has several common configurations;
- the same construction process must create different representations; or
- clients should not depend on the details of constructing a valid product.

Avoid Builder when an object has only a few obvious constructor arguments. The
pattern introduces extra types and mutable construction state, so it should remove
real creation complexity rather than merely replace a simple constructor.

Also, a fluent API is not automatically a Builder. The defining idea is that a
separate construction process accumulates the parts and then produces a completed
object.

## Examples in This Chapter

- [Basic Python builder](example/python/example_basic/example.py): constructs a
  `Report` with readable chained steps.
- [Complete Python example](example/python/example_complete/README.md): uses a
  `ReleaseReportDirector`, a shared `DocumentBuilder` interface, and concrete
  Markdown and HTML builders.
- [C++ builder](example/cpp/example.cpp): shows the same basic step-by-step
  construction with C++ value semantics.

The explanation follows
[Geekific's Builder Pattern video](https://www.youtube.com/watch?v=MaY_MDdWkQw),
especially its distinction between a simple builder and the optional Director used
for reusable construction recipes.
