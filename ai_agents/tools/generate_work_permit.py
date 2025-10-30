"""Tool для генерации текста наряда-допуска."""
from typing import List, Dict, Any, Optional
from ai_agents.generate_work_permit_agent import GenerateWorkPermitAgent
from logger import get_logger

_log = get_logger("tool.generate_work_permit")


# Определение функции в формате OpenAI
TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "generate_work_permit",
        "description": "Генерирует текст наряда-допуска для списка допустимых работ. Функция универсальная, работает с любым перечнем работ. Наряд-допуск формируется для всех переданных допустимых работ. Используется для любых работ, включая работы в помещении (если они допустимы по регламенту).",
        "parameters": {
            "type": "object",
            "properties": {
                "allowed_works": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    },
                    "description": "Список названий допустимых работ (из check_work_permissibility.allowed_works)"
                },
                "date": {
                    "type": "string",
                    "description": "Дата выполнения работ"
                },
                "weather": {
                    "type": "string",
                    "description": "Метеорологическая сводка"
                }
            },
            "required": ["allowed_works", "date", "weather"]
        }
    }
}


def execute(allowed_works: List[str], date: str, weather: str, llm_client=None) -> str:
    """
    Генерирует текст наряда-допуска для допустимых работ.
    
    Args:
        allowed_works: Список названий допустимых работ
        date: Дата выполнения работ
        weather: Метеорологическая сводка
        llm_client: Клиент LLM для генерации текста (dependency injection)
    
    Returns:
        Текст наряда-допуска
    """
    if llm_client is None:
        raise ValueError("LLM client не передан. Требуется dependency injection.")
    
    try:
        agent = GenerateWorkPermitAgent(llm_client=llm_client)
        return agent.process(allowed_works=allowed_works, date=date, weather=weather)
    except TypeError as e:
        _log.error(f"Не удалось создать агент GenerateWorkPermitAgent: {e}")
        raise
    except Exception as e:
        _log.error(f"Ошибка при генерации наряда-допуска: {e}")
        raise RuntimeError(f"Ошибка при генерации наряда-допуска: {e}")

