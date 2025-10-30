"""Tool для получения текущей даты."""
import json
import sys
from pathlib import Path

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from typing import Optional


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


def _read_date_from_config(config_path: Path) -> str:
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    return cfg.get("current_date", "")


def execute() -> str:
    """
    Реализация функции получения текущей даты.
    
    Returns:
        Текущая дата в формате строки, или JSON с ошибкой если дата недоступна
    """
    try:
        # Ищем конфиг сначала в рабочей директории теста, затем в data/
        cwd = Path.cwd()
        candidates = [
            cwd / "test_data" / "config.json",
            cwd / "data" / "config.json",
            Path(__file__).parent.parent.parent / "data" / "config.json",
        ]
        for path in candidates:
            if path.exists():
                return _read_date_from_config(path)
        raise FileNotFoundError("config.json not found in test_data/ or data/")
    except Exception as e:
        return json.dumps({
            "error": "date_unavailable",
            "message": f"Невозможно получить текущую дату: {e}"
        })

