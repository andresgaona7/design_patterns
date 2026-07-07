from typing import Protocol

class Command(Protocol):
    def execute(self) -> str: ...

class Light:
    def turn_on(self) -> str:
        return "light:on"

class TurnOnLight:
    def __init__(self, light: Light) -> None:
        self.light = light

    def execute(self) -> str:
        return self.light.turn_on()

class Button:
    def __init__(self, command: Command) -> None:
        self.command = command

    def press(self) -> str:
        return self.command.execute()

def run_example() -> str:
    return Button(TurnOnLight(Light())).press()
