"""Тесты для имитатора метеосводки."""
import unittest
from agents.weather_simulator import WeatherSimulator


class TestWeatherSimulator(unittest.TestCase):
    """Тесты для WeatherSimulator."""
    
    def setUp(self):
        """Создание экземпляра имитатора."""
        self.weather_simulator = WeatherSimulator()
    
    def test_weather_in_valid_options(self):
        """Тест, что возвращаемая погода входит в список допустимых значений."""
        valid_options = ["ясно", "дождь", "сильный ветер"]
        weather = self.weather_simulator.process()
        self.assertIn(weather, valid_options)
    
    def test_weather_randomness(self):
        """Тест случайности выбора погоды (проверка множества результатов)."""
        results = set()
        # Запускаем много раз, чтобы проверить случайность
        for _ in range(100):
            results.add(self.weather_simulator.process())
        
        # Должны получить хотя бы 2 разных результата (вероятность очень высокая)
        self.assertGreater(len(results), 1)
    
    def test_weather_type(self):
        """Тест, что возвращается строка."""
        weather = self.weather_simulator.process()
        self.assertIsInstance(weather, str)
        self.assertGreater(len(weather), 0)


if __name__ == '__main__':
    unittest.main()

