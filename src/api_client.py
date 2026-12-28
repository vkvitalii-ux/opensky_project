import time
from abc import ABC, abstractmethod
import requests


class BaseAPI(ABC):
    """Абстрактный базовый класс для работы с внешними API."""

    @abstractmethod
    def get_data(self, *args, **kwargs):
        """Получает данные из внешнего источника."""
        pass


class NominatimAPI(BaseAPI):
    """Класс для получения координат границ стран через Nominatim API."""

    def __init__(self) -> None:
        """Инициализирует базовый URL и заголовки запроса."""
        self.url = "https://nominatim.openstreetmap.org/search"
        self.headers = {"User-Agent": "SkyproCourseWork/1.0"}

    def get_data(self, country: str) -> list | None:
        """Возвращает список координат boundingbox для заданной страны."""
        params = {"country": country, "format": "json", "limit": 1}
        response = requests.get(
            self.url, params=params, headers=self.headers, timeout=10
        )
        time.sleep(1)
        data = response.json()
        if not data:
            return None
        return data[0].get("boundingbox")


class OpenSkyAPI(BaseAPI):
    """Класс для получения данных о самолётах через OpenSky Network API."""

    def __init__(self) -> None:
        """Инициализирует базовый URL сервиса OpenSky."""
        self.url = "https://opensky-network.org/api/states/all"

    def get_data(self, bbox: list) -> list:
        """Возвращает список самолётов в пределах заданных координат."""
        params = {
            "lamin": bbox[0],
            "lamax": bbox[1],
            "lomin": bbox[2],
            "lomax": bbox[3],
        }
        response = requests.get(self.url, params=params, timeout=15)
        data = response.json()
        return data.get("states") or []
