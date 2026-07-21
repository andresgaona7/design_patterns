from typing import Protocol

class Subscriber(Protocol):
    def update(self, event: str) -> None: ...

class AuditLog:
    def __init__(self) -> None:
        self.events: list[str] = []

    def update(self, event: str) -> None:
        self.events.append(event)

class EventStream:
    def __init__(self) -> None:
        self._subscribers: list[Subscriber] = []

    def subscribe(self, subscriber: Subscriber) -> None:
        self._subscribers.append(subscriber)

    def publish(self, event: str) -> None:
        for subscriber in self._subscribers:
            subscriber.update(event)

def run_example() -> list[str]:
    log = AuditLog()
    stream = EventStream()
    stream.subscribe(log)
    stream.publish("order-paid")
    return log.events
