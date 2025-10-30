"""Tool для получения метеорологической сводки."""
import json
import sys
from pathlib import Path

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import os
import random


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
    try:
        # Позволяем фиксировать погоду через переменную окружения для тестов
        override = os.getenv("WEATHER_OVERRIDE")
        if override:
            return override

        return random.choice(["ясно", "дождь", "сильный ветер"])
    except Exception as e:
        return json.dumps({
            "error": "weather_unavailable",
            "message": f"Невозможно получить метеосводку: {e}"
        })

