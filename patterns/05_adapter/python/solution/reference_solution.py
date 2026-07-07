class LegacyTemperatureSensor:
    def read_fahrenheit(self) -> float:
        return 77.0

class CelsiusSensorAdapter:
    def __init__(self, legacy: LegacyTemperatureSensor) -> None:
        self.legacy = legacy

    def read_celsius(self) -> float:
        return round((self.legacy.read_fahrenheit() - 32) * 5 / 9, 1)

def run_example() -> float:
    return CelsiusSensorAdapter(LegacyTemperatureSensor()).read_celsius()
