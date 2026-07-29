import pytest

from example import (
    HtmlDocumentBuilder,
    MarkdownDocumentBuilder,
    ReleaseReportDirector,
    ReleaseRisk,
    ReleaseSummary,
    run_example,
)


@pytest.fixture
def release() -> ReleaseSummary:
    return ReleaseSummary(
        product="Compass",
        version="3.1",
        overview="Safer <deployments> for every team.",
        highlights=("Canary rollouts", "Audit *history*"),
        metrics={"Success | rate": "99.9%", "Rollback time": "2 min"},
        risks=(ReleaseRisk("Old | agents", "Upgrade before rollout"),),
    )


def test_director_builds_the_same_report_structure_in_markdown_and_html(release):
    director = ReleaseReportDirector()

    markdown = director.make_full_report(MarkdownDocumentBuilder(), release)
    html = director.make_full_report(HtmlDocumentBuilder(), release)

    assert markdown.title == html.title == "Compass release report"
    assert markdown.media_type == "text/markdown"
    assert html.media_type == "text/html"
    assert "## Highlights" in markdown.content
    assert "<h2>Highlights</h2>" in html.content
    assert "Canary rollouts" in markdown.content
    assert "<li>Canary rollouts</li>" in html.content
    assert "Generated for Compass 3.1" in markdown.content
    assert "<footer>Generated for Compass 3.1</footer>" in html.content


def test_each_concrete_builder_escapes_its_own_output_format(release):
    director = ReleaseReportDirector()

    markdown = director.make_full_report(MarkdownDocumentBuilder(), release)
    html = director.make_full_report(HtmlDocumentBuilder(), release)

    assert "Success \\| rate" in markdown.content
    assert "Audit \\*history\\*" in markdown.content
    assert "Safer &lt;deployments&gt;" in html.content
    assert "Safer <deployments>" not in html.content


def test_director_can_apply_a_different_recipe(release):
    document = ReleaseReportDirector().make_brief(
        MarkdownDocumentBuilder(), release
    )

    assert document.title == "Compass 3.1"
    assert "Safer <deployments> for every team." in document.content
    assert "## Metrics" not in document.content
    assert "## Risks" not in document.content


def test_reusing_a_builder_does_not_leak_content_between_director_calls(release):
    builder = MarkdownDocumentBuilder()
    director = ReleaseReportDirector()

    full = director.make_full_report(builder, release)
    brief = director.make_brief(builder, release)

    assert "## Metrics" in full.content
    assert "## Metrics" not in brief.content


def test_built_product_is_a_snapshot_of_builder_state():
    builder = MarkdownDocumentBuilder().set_title("First").add_paragraph("Original")
    first = builder.build()

    builder.reset().set_title("Second").add_paragraph("Replacement")

    assert first.title == "First"
    assert "Original" in first.content
    assert "Replacement" not in first.content


def test_builder_rejects_an_incomplete_product():
    with pytest.raises(ValueError, match="title is required"):
        MarkdownDocumentBuilder().add_paragraph("No title").build()


def test_builder_rejects_malformed_table_rows():
    with pytest.raises(ValueError, match="header count"):
        HtmlDocumentBuilder().set_title("Bad table").add_table(
            ("A", "B"),
            (("only one value",),),
        )


def test_runnable_example_produces_both_formats():
    result = run_example()

    assert result.markdown.title == result.html.title == "Atlas release report"
    assert result.markdown.content.startswith("# Atlas release report")
    assert result.html.content.startswith("<!doctype html>")
