"""Tool для получения метеорологической сводки."""
import json
import sys
from pathlib import Path

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agents.weather_simulator import WeatherSimulator

# Глобальный экземпляр симулятора (singleton pattern)
_weather_simulator: WeatherSimulator = None


# Определение функции в формате OpenAI
TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Получает метеорологическую сводку на завтрашний день. Используется для проверки возможности выполнения работ в соответствии с регламентом в зависимости от погодных условий.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}


def execute() -> str:
    """
    Реализация функции получения метеорологической сводки.
    
    Returns:
        Метеорологическая сводка ("ясно", "дождь", "сильный ветер"), 
        или JSON с ошибкой если погода недоступна
    """
    global _weather_simulator
    
    if _weather_simulator is None:
        _weather_simulator = WeatherSimulator()
    
    try:
        return _weather_simulator.process()
    except Exception as e:
        return json.dumps({
            "error": "weather_unavailable",
            "message": f"Невозможно получить метеосводку: {e}"
        })

