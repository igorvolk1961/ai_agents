"""Tool для получения метеорологической сводки."""
import json
import sys
from pathlib import Path

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import os
import random
from typing import Dict, Any

from ai_agents.tools.base_tool import BaseTool


class GetWeatherTool(BaseTool):
    """Tool для получения метеорологической сводки."""
    
    @property
    def definition(self) -> Dict[str, Any]:
        """Определение tool в формате OpenAI."""
        return {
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
    
    def execute(self) -> str:
        """
        Получает метеорологическую сводку.
        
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


# Для обратной совместимости - создаем экземпляр по умолчанию
_get_weather_tool = GetWeatherTool()

# Экспортируем для обратной совместимости
TOOL_DEFINITION = _get_weather_tool.definition
execute = _get_weather_tool.execute
