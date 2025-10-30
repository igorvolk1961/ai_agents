"""Tool для получения текущей даты."""
import json
import sys
from pathlib import Path

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agents.date_simulator import DateSimulator

# Глобальный экземпляр симулятора (singleton pattern)
_date_simulator: DateSimulator = None


# Определение функции в формате OpenAI
TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "get_current_date",
        "description": "Получает текущую дату из конфигурационного файла. Используется для формирования документов с указанием даты выполнения работ.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}


def execute() -> str:
    """
    Реализация функции получения текущей даты.
    
    Returns:
        Текущая дата в формате строки, или JSON с ошибкой если дата недоступна
    """
    global _date_simulator
    
    if _date_simulator is None:
        _date_simulator = DateSimulator()
    
    try:
        return _date_simulator.process()
    except Exception as e:
        return json.dumps({
            "error": "date_unavailable",
            "message": f"Невозможно получить текущую дату: {e}"
        })

