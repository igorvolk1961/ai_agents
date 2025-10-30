"""Тесты для получения метеосводки через ai_agents.tools.get_weather."""
import unittest
import os
from ai_agents.tools.get_weather import execute as get_weather


class TestWeatherSimulator(unittest.TestCase):
    """Тесты для get_weather tool."""
    
    def test_weather_in_valid_options(self):
        """Тест, что возвращаемая погода входит в список допустимых значений."""
        valid_options = ["ясно", "дождь", "сильный ветер"]
        weather = get_weather()
        self.assertIn(weather, valid_options)
    
    def test_weather_randomness(self):
        """Тест случайности выбора погоды (проверка множества результатов)."""
        # Отключаем переопределение
        if "WEATHER_OVERRIDE" in os.environ:
            del os.environ["WEATHER_OVERRIDE"]
        results = set()
        for _ in range(100):
            results.add(get_weather())
        
        # Должны получить хотя бы 2 разных результата (вероятность очень высокая)
        self.assertGreater(len(results), 1)
    
    def test_weather_type(self):
        """Тест, что возвращается строка."""
        weather = get_weather()
        self.assertIsInstance(weather, str)
        self.assertGreater(len(weather), 0)


if __name__ == '__main__':
    unittest.main()

