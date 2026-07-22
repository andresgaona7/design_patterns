import pytest

from factory_method import (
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