from typing import Protocol

class Notifier(Protocol):
    def send(self, message: str) -> str: ...

class EmailNotifier:
    def send(self, message: str) -> str:
        return f"email:{message}"

class SmsDecorator:
    def __init__(self, wrapped: Notifier) -> None:
        self.wrapped = wrapped

    def send(self, message: str) -> str:
        return self.wrapped.send(message) + f"|sms:{message}"

def run_example() -> str:
    return SmsDecorator(EmailNotifier()).send("deploy")
