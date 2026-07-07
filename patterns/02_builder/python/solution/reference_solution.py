from dataclasses import dataclass, field

@dataclass(frozen=True)
class Report:
    title: str
    sections: list[str] = field(default_factory=list)
    footer: str = ""

class ReportBuilder:
    def __init__(self) -> None:
        self._title = "Untitled"
        self._sections: list[str] = []
        self._footer = ""

    def titled(self, title: str) -> "ReportBuilder":
        self._title = title
        return self

    def add_section(self, text: str) -> "ReportBuilder":
        self._sections.append(text)
        return self

    def with_footer(self, footer: str) -> "ReportBuilder":
        self._footer = footer
        return self

    def build(self) -> Report:
        return Report(self._title, list(self._sections), self._footer)

def run_example() -> Report:
    return ReportBuilder().titled("Sprint").add_section("Done").with_footer("v1").build()
