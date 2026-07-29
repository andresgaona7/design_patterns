"""A complete Builder example that renders one report in multiple formats.

``ReleaseReportDirector`` owns the stable construction recipe. Concrete builders
decide how each step is represented, while clients only choose the desired builder.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from html import escape
from typing import Iterable, Mapping, Sequence


@dataclass(frozen=True)
class RenderedDocument:
    """Immutable product returned by every concrete builder."""

    title: str
    media_type: str
    content: str


@dataclass(frozen=True)
class ReleaseRisk:
    description: str
    mitigation: str


@dataclass(frozen=True)
class ReleaseSummary:
    """Input data used by the director's construction recipe."""

    product: str
    version: str
    overview: str
    highlights: tuple[str, ...]
    metrics: Mapping[str, str]
    risks: tuple[ReleaseRisk, ...] = ()


class DocumentBuilder(ABC):
    """Builder interface for the steps understood by the director."""

    @abstractmethod
    def reset(self) -> DocumentBuilder:
        """Discard all steps accumulated for the current product."""

    @abstractmethod
    def set_title(self, title: str, subtitle: str = "") -> DocumentBuilder:
        """Set the required document title and an optional subtitle."""

    @abstractmethod
    def add_heading(self, text: str, level: int = 2) -> DocumentBuilder:
        """Add a heading."""

    @abstractmethod
    def add_paragraph(self, text: str) -> DocumentBuilder:
        """Add a paragraph."""

    @abstractmethod
    def add_bullet_list(self, items: Iterable[str]) -> DocumentBuilder:
        """Add an unordered list."""

    @abstractmethod
    def add_table(
        self, headers: Sequence[str], rows: Iterable[Sequence[str]]
    ) -> DocumentBuilder:
        """Add a table whose rows must match the number of headers."""

    @abstractmethod
    def set_footer(self, text: str) -> DocumentBuilder:
        """Set an optional footer."""

    @abstractmethod
    def build(self) -> RenderedDocument:
        """Validate the accumulated state and return an immutable product."""


class _ValidatingBuilder(DocumentBuilder):
    """Shared state validation, separate from format-specific rendering."""

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> DocumentBuilder:
        self._title = ""
        self._body: list[str] = []
        self._footer = ""
        return self

    def _require_title(self) -> None:
        if not self._title.strip():
            raise ValueError("a document title is required before build()")

    @staticmethod
    def _validate_heading_level(level: int) -> None:
        if not 1 <= level <= 6:
            raise ValueError("heading level must be between 1 and 6")

    @staticmethod
    def _validated_table(
        headers: Sequence[str], rows: Iterable[Sequence[str]]
    ) -> tuple[tuple[str, ...], tuple[tuple[str, ...], ...]]:
        normalized_headers = tuple(str(header) for header in headers)
        if not normalized_headers:
            raise ValueError("a table requires at least one header")

        normalized_rows = tuple(tuple(str(cell) for cell in row) for row in rows)
        if any(len(row) != len(normalized_headers) for row in normalized_rows):
            raise ValueError("every table row must match the header count")
        return normalized_headers, normalized_rows


class MarkdownDocumentBuilder(_ValidatingBuilder):
    """Concrete builder that creates a Markdown document."""

    media_type = "text/markdown"

    def set_title(self, title: str, subtitle: str = "") -> DocumentBuilder:
        self._title = title.strip()
        self._body.append(f"# {self._escape(title)}")
        if subtitle:
            self._body.append(f"*{self._escape(subtitle)}*")
        return self

    def add_heading(self, text: str, level: int = 2) -> DocumentBuilder:
        self._validate_heading_level(level)
        self._body.append(f"{'#' * level} {self._escape(text)}")
        return self

    def add_paragraph(self, text: str) -> DocumentBuilder:
        self._body.append(self._escape(text))
        return self

    def add_bullet_list(self, items: Iterable[str]) -> DocumentBuilder:
        values = tuple(items)
        if not values:
            raise ValueError("a bullet list requires at least one item")
        self._body.append("\n".join(f"- {self._escape(item)}" for item in values))
        return self

    def add_table(
        self, headers: Sequence[str], rows: Iterable[Sequence[str]]
    ) -> DocumentBuilder:
        headers, rows = self._validated_table(headers, rows)
        header = "| " + " | ".join(self._escape_table_cell(x) for x in headers) + " |"
        divider = "| " + " | ".join("---" for _ in headers) + " |"
        body = [
            "| " + " | ".join(self._escape_table_cell(x) for x in row) + " |"
            for row in rows
        ]
        self._body.append("\n".join((header, divider, *body)))
        return self

    def set_footer(self, text: str) -> DocumentBuilder:
        self._footer = self._escape(text)
        return self

    def build(self) -> RenderedDocument:
        self._require_title()
        parts = list(self._body)
        if self._footer:
            parts.extend(("---", self._footer))
        return RenderedDocument(self._title, self.media_type, "\n\n".join(parts) + "\n")

    @staticmethod
    def _escape(text: str) -> str:
        return str(text).replace("\\", "\\\\").replace("*", "\\*")

    @classmethod
    def _escape_table_cell(cls, text: str) -> str:
        return cls._escape(text).replace("|", "\\|").replace("\n", "<br>")


class HtmlDocumentBuilder(_ValidatingBuilder):
    """Concrete builder that creates a self-contained HTML document."""

    media_type = "text/html"

    def set_title(self, title: str, subtitle: str = "") -> DocumentBuilder:
        self._title = title.strip()
        self._body.append(f"<h1>{escape(title)}</h1>")
        if subtitle:
            self._body.append(f'<p class="subtitle">{escape(subtitle)}</p>')
        return self

    def add_heading(self, text: str, level: int = 2) -> DocumentBuilder:
        self._validate_heading_level(level)
        self._body.append(f"<h{level}>{escape(text)}</h{level}>")
        return self

    def add_paragraph(self, text: str) -> DocumentBuilder:
        self._body.append(f"<p>{escape(text)}</p>")
        return self

    def add_bullet_list(self, items: Iterable[str]) -> DocumentBuilder:
        values = tuple(items)
        if not values:
            raise ValueError("a bullet list requires at least one item")
        entries = "".join(f"<li>{escape(item)}</li>" for item in values)
        self._body.append(f"<ul>{entries}</ul>")
        return self

    def add_table(
        self, headers: Sequence[str], rows: Iterable[Sequence[str]]
    ) -> DocumentBuilder:
        headers, rows = self._validated_table(headers, rows)
        head = "".join(f"<th>{escape(cell)}</th>" for cell in headers)
        body = "".join(
            "<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in row) + "</tr>"
            for row in rows
        )
        self._body.append(
            f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"
        )
        return self

    def set_footer(self, text: str) -> DocumentBuilder:
        self._footer = escape(text)
        return self

    def build(self) -> RenderedDocument:
        self._require_title()
        footer = f"<footer>{self._footer}</footer>" if self._footer else ""
        body = "\n".join((*self._body, footer))
        content = (
            "<!doctype html>\n"
            '<html lang="en">\n'
            "<head>\n"
            '  <meta charset="utf-8">\n'
            f"  <title>{escape(self._title)}</title>\n"
            "</head>\n"
            f"<body>\n{body}\n</body>\n"
            "</html>\n"
        )
        return RenderedDocument(self._title, self.media_type, content)


class ReleaseReportDirector:
    """Encapsulates recipes that can be run with any DocumentBuilder."""

    def make_full_report(
        self, builder: DocumentBuilder, release: ReleaseSummary
    ) -> RenderedDocument:
        builder.reset()
        builder.set_title(
            f"{release.product} release report",
            f"Version {release.version}",
        )
        builder.add_heading("Overview").add_paragraph(release.overview)
        builder.add_heading("Highlights").add_bullet_list(release.highlights)
        builder.add_heading("Metrics").add_table(
            ("Metric", "Value"),
            release.metrics.items(),
        )

        if release.risks:
            builder.add_heading("Risks").add_table(
                ("Risk", "Mitigation"),
                ((risk.description, risk.mitigation) for risk in release.risks),
            )

        builder.set_footer(f"Generated for {release.product} {release.version}")
        return builder.build()

    def make_brief(
        self, builder: DocumentBuilder, release: ReleaseSummary
    ) -> RenderedDocument:
        builder.reset()
        builder.set_title(f"{release.product} {release.version}")
        builder.add_paragraph(release.overview)
        builder.add_bullet_list(release.highlights)
        return builder.build()


@dataclass(frozen=True)
class ExampleResult:
    markdown: RenderedDocument
    html: RenderedDocument


def run_example() -> ExampleResult:
    """Build the same release report in two representations."""

    release = ReleaseSummary(
        product="Atlas",
        version="2.4.0",
        overview="This release improves reliability and team workflows.",
        highlights=(
            "Faster project search",
            "Automatic recovery after a network interruption",
        ),
        metrics={
            "Search latency": "120 ms",
            "Availability": "99.95%",
        },
        risks=(
            ReleaseRisk(
                "Existing search indexes rebuild after deployment",
                "Deploy during the maintenance window",
            ),
        ),
    )
    director = ReleaseReportDirector()
    return ExampleResult(
        markdown=director.make_full_report(MarkdownDocumentBuilder(), release),
        html=director.make_full_report(HtmlDocumentBuilder(), release),
    )


if __name__ == "__main__":
    result = run_example()
    print(result.markdown.content)
