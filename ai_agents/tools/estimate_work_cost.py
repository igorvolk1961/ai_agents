"""Фиктивный tool для оценки стоимости работ (для тестирования выбора релевантных функций)."""
from typing import Dict, Any


# Определение функции в формате OpenAI
TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "estimate_work_cost",
        "description": "Оценивает стоимость выполнения работ указанного типа для заданного объема. Используется для финансового планирования, составления сметы и расчета бюджета работ.",
        "parameters": {
            "type": "object",
            "properties": {
                "work_type": {
                    "type": "string",
                    "description": "Тип работ"
                },
                "work_volume": {
                    "type": "number",
                    "description": "Объем работ"
                }
            },
            "required": ["work_type", "work_volume"]
        }
    }
}


def execute(work_type: str, work_volume: float) -> Dict[str, Any]:
    """
    Фиктивная реализация функции оценки стоимости работ.
    
    Args:
        work_type: Тип работ
        work_volume: Объем работ
    
    Returns:
        Словарь с оценкой стоимости:
        {
            "estimated_cost": float,
            "currency": str
        }
    """
    # Фиктивная логика: просто умножаем объем на константу
    return {
        "estimated_cost": work_volume * 1000.0,
        "currency": "RUB"
    }

