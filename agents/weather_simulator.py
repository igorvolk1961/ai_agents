"""Имитатор метеорологической сводки."""
import random
from base_agent import BaseAgent


class WeatherSimulator(BaseAgent):
    """Агент-имитатор для предоставления метеорологической сводки."""
    
    WEATHER_OPTIONS = ["ясно", "дождь", "сильный ветер"]
    
    def __init__(self):
        """Инициализация имитатора метеосводки."""
        super().__init__("WeatherSimulator")
    
    def process(self) -> str:
        """
        Получить случайную метеорологическую сводку.
        
        Returns:
            Один из вариантов: "ясно", "дождь", "сильный ветер"
        """
        return random.choice(self.WEATHER_OPTIONS)

