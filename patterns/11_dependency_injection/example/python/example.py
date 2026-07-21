from typing import Protocol

class Clock(Protocol):
    def today(self) -> str: ...

class FixedClock:
    def today(self) -> str:
        return "2026-07-07"

class ReportService:
    def __init__(self, clock: Clock) -> None:
        self.clock = clock

    def title(self) -> str:
        return f"Report for {self.clock.today()}"

def run_example() -> str:
    return ReportService(FixedClock()).title()
