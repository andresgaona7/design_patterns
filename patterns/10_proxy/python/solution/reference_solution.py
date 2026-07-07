from typing import Protocol

class WeatherClient(Protocol):
    def forecast(self, city: str) -> str: ...

class RemoteWeatherClient:
    def forecast(self, city: str) -> str:
        return f"sunny:{city}"

class CachedWeatherProxy:
    def __init__(self, remote: WeatherClient) -> None:
        self.remote = remote
        self.cache: dict[str, str] = {}

    def forecast(self, city: str) -> str:
        if city not in self.cache:
            self.cache[city] = self.remote.forecast(city)
        return self.cache[city]

def run_example() -> str:
    return CachedWeatherProxy(RemoteWeatherClient()).forecast("Taipei")
