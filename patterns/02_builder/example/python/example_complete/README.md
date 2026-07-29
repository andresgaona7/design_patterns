# Builder Complete Example: Release Reports

This example constructs the same release report as Markdown or HTML. It includes the
four roles normally associated with Builder:

| Role | Implementation |
| --- | --- |
| Product | `RenderedDocument` |
| Builder interface | `DocumentBuilder` |
| Concrete builders | `MarkdownDocumentBuilder`, `HtmlDocumentBuilder` |
| Director | `ReleaseReportDirector` |

The director owns two stable construction recipes: a full report and a brief. It
knows which steps to perform, but it does not contain Markdown or HTML formatting
logic. Each concrete builder handles its own representation, escaping, and final
assembly.

```python
director = ReleaseReportDirector()

markdown = director.make_full_report(MarkdownDocumentBuilder(), release)
html = director.make_full_report(HtmlDocumentBuilder(), release)
```

The builders can also be used directly when a fixed recipe is unnecessary:

```python
document = (
    MarkdownDocumentBuilder()
    .set_title("Deployment notes")
    .add_heading("Changes")
    .add_bullet_list(("Updated API", "Faster startup"))
    .build()
)
```

`build()` validates required state and returns an immutable snapshot. The director
resets a supplied builder before each recipe, so the same instance can safely create
multiple documents.

Run the demonstration:

```bash
cd patterns/02_builder/example/python/example_complete
python example.py
```

Run the tests:

```bash
python -m pytest test_example.py
```
