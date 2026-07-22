# Factory Method Exercise: Report Export Pipeline

Implement the same design in Python and C++17. Both versions must follow the shared
requirements and produce the same output.

Do one language first, then implement the other without translating line by line.
Compare how each language expresses interfaces, polymorphism, and object ownership.

## Scenario

An internal reporting service exports reports in different presentation formats.
Markdown and HTML produce different content, but every export follows the same
workflow:

1. Validate the report title.
2. Create the appropriate formatter.
3. Ask the formatter to render the report.
4. Place the formatted content inside a standard export envelope.
5. Return the completed export.

More formats will be added later. The shared export workflow must not contain a
growing `if format == ...` or `switch` statement.

## Expected Design

Implement these Factory Method roles:

| Pattern role | Required type | Responsibility |
| --- | --- | --- |
| Product | `ReportFormatter` | Declares `format(title, body)` |
| Concrete product | `MarkdownFormatter` | Produces Markdown |
| Concrete product | `HtmlFormatter` | Produces HTML |
| Creator | `ReportExporter` | Owns the shared `export_report()` workflow and declares `create_formatter()` |
| Concrete creator | `MarkdownExporter` | Creates a `MarkdownFormatter` |
| Concrete creator | `HtmlExporter` | Creates an `HtmlFormatter` |

`create_formatter()` is the factory method. `export_report()` must call it
polymorphically and must work only with the `ReportFormatter` interface.

The client chooses a concrete exporter but never creates a formatter directly:

```python
result = MarkdownExporter().export_report("Build 42", "Passed")
```

```cpp
const auto result = MarkdownExporter{}.export_report("Build 42", "Passed");
```

## Shared Behavior

The two implementations must follow the same rules.

### Markdown formatting

Given title `Build 42` and body `Passed`, `MarkdownFormatter` produces:

```text
# Build 42

Passed
```

The exact string is:

```text
# Build 42\n\nPassed
```

### HTML formatting

For the same input, `HtmlFormatter` produces:

```html
<h1>Build 42</h1><p>Passed</p>
```

HTML escaping is outside the scope of this exercise.

### Shared export envelope

`ReportExporter.export_report()` surrounds the formatted content with the same
envelope for every format:

```text
BEGIN REPORT
<formatted content>
END REPORT
```

For Markdown, the complete result is:

```text
BEGIN REPORT
# Build 42

Passed
END REPORT
```

The exact string is:

```text
BEGIN REPORT\n# Build 42\n\nPassed\nEND REPORT
```

### Validation

`export_report()` must reject a title that is empty or contains only whitespace:

- Python raises `ValueError`.
- C++ throws `std::invalid_argument`.

The validation belongs in `ReportExporter`, not in each concrete formatter or
exporter. This is part of the stable workflow.

## Suggested Files

```text
exercise/
├── README.md
├── python/
│   ├── your_solution.py
│   └── test_your_solution.py
└── cpp/
    ├── CMakeLists.txt
    ├── your_solution.hpp
    ├── your_solution.cpp
    └── test_your_solution.cpp
```

Only this specification is provided. Create the implementation and test files
yourself.

## Python Requirements

- Use `NotImplementedError` or the `abc` module for abstract operations.
- Add return annotations to the public methods.
- Keep `export_report()` in `ReportExporter`; do not duplicate it in concrete
  exporters.

Use these tests as the minimum behavioral suite:

```python
import pytest

from your_solution import (
    HtmlExporter,
    MarkdownExporter,
    ReportExporter,
    ReportFormatter,
)


def test_builtin_exporters_use_the_shared_workflow():
    assert MarkdownExporter().export_report("Build 42", "Passed") == (
        "BEGIN REPORT\n# Build 42\n\nPassed\nEND REPORT"
    )
    assert HtmlExporter().export_report("Build 42", "Passed") == (
        "BEGIN REPORT\n<h1>Build 42</h1><p>Passed</p>\nEND REPORT"
    )


def test_export_rejects_a_blank_title():
    with pytest.raises(ValueError):
        MarkdownExporter().export_report("   ", "Passed")


def test_a_new_formatter_uses_the_existing_workflow():
    class PlainTextFormatter(ReportFormatter):
        def format(self, title: str, body: str) -> str:
            return f"{title}: {body}"

    class PlainTextExporter(ReportExporter):
        def create_formatter(self) -> ReportFormatter:
            return PlainTextFormatter()

    assert PlainTextExporter().export_report("Build 42", "Passed") == (
        "BEGIN REPORT\nBuild 42: Passed\nEND REPORT"
    )
```

Run from `exercise/python`:

```bash
python -m pytest
```

## C++17 Requirements

- Give `ReportFormatter` and `ReportExporter` virtual destructors.
- Return `std::unique_ptr<ReportFormatter>` from `create_formatter()` so ownership is
  explicit and automatic.
- Make `export_report()` non-virtual and implement it once in `ReportExporter`.
- Mark operations `const` where appropriate.
- Do not use raw owning pointers or manual `delete`.

The public API should support these equivalent checks:

```cpp
#include "your_solution.hpp"

#include <cassert>
#include <memory>
#include <stdexcept>
#include <string>

int main() {
    assert(MarkdownExporter{}.export_report("Build 42", "Passed") ==
           "BEGIN REPORT\n# Build 42\n\nPassed\nEND REPORT");
    assert(HtmlExporter{}.export_report("Build 42", "Passed") ==
           "BEGIN REPORT\n<h1>Build 42</h1><p>Passed</p>\nEND REPORT");

    bool rejected_blank_title = false;
    try {
        MarkdownExporter{}.export_report("   ", "Passed");
    } catch (const std::invalid_argument&) {
        rejected_blank_title = true;
    }
    assert(rejected_blank_title);

    class PlainTextFormatter final : public ReportFormatter {
    public:
        std::string format(const std::string& title,
                           const std::string& body) const override {
            return title + ": " + body;
        }
    };

    class PlainTextExporter final : public ReportExporter {
    private:
        std::unique_ptr<ReportFormatter> create_formatter() const override {
            return std::make_unique<PlainTextFormatter>();
        }
    };

    assert(PlainTextExporter{}.export_report("Build 42", "Passed") ==
           "BEGIN REPORT\nBuild 42: Passed\nEND REPORT");
}
```

Your header must expose enough of the interfaces for the test-only formatter and
exporter to derive from them. The factory method can be private in the base class and
still be overridden in the derived class.

Build and test from `exercise/cpp`:

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

or 

```bash
g++ test_factory_method.cpp factory_method.cpp -o build/test
./test
```
## Why the Extension Test Matters

The plain-text types exist only in the test. They demonstrate the central promise of
Factory Method: a new product and concrete creator can reuse the existing
`export_report()` algorithm without editing `ReportExporter`.

A solution that selects Markdown, HTML, or plain text inside `export_report()` misses
that extension point even if its output strings are correct.

## Definition of Done

- Both languages produce the exact outputs above.
- Both reject blank titles in the shared creator workflow.
- `ReportExporter` depends only on `ReportFormatter`.
- Concrete exporters select their formatters through `create_formatter()`.
- The plain-text extension tests pass without changes to existing classes.
- Python and C++ tests verify public behavior rather than internal class structure.

## Reflection

After completing both implementations, answer:

1. Where does each language express the product interface?
2. How does each language dispatch `create_formatter()` to the concrete creator?
3. What does `std::unique_ptr` communicate that the Python version leaves implicit?
4. Would an injected callable be simpler in Python? When would the class-based creator
   still be useful?
