"""Tool для анализа ситуации с работами через WorkAnalyzer."""
from typing import Dict, Any
import json


# Определение функции в формате OpenAI
TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "analyze_work_situation",
        "description": "Вызывает WorkAnalyzer через LLM для анализа ситуации с запланированными работами. Проверяет соответствие работ погодным условиям и регламенту.",
        "parameters": {
            "type": "object",
            "properties": {
                "work_schedule": {
                    "type": "object",
                    "description": "План-график работ"
                },
                "regulations": {
                    "type": "object",
                    "description": "Регламент проведения работ"
                },
                "weather": {
                    "type": "string",
                    "description": "Метеорологическая сводка"
                },
                "date": {
                    "type": "string",
                    "description": "Дата выполнения работ"
                }
            },
            "required": ["work_schedule", "regulations", "weather", "date"]
        }
    }
}


def execute(work_schedule: Dict[str, Any], regulations: Dict[str, Any], weather: str, date: str,
            work_analyzer=None) -> Dict[str, Any]:
    """
    Анализирует ситуацию с работами через WorkAnalyzer.
    
    Args:
        work_schedule: План-график работ
        regulations: Регламент проведения работ
        weather: Метеорологическая сводка
        date: Дата выполнения работ
        work_analyzer: Экземпляр WorkAnalyzer агента (dependency injection)
    
    Returns:
        Результат анализа с решением о разрешенности работ (результат check_work_permissibility)
    """
    if work_analyzer is None:
        raise ValueError("WorkAnalyzer не передан. Требуется dependency injection.")
    
    # Получаем planned_works из work_schedule
    planned_works = work_schedule.get("planned_works", {})
    
    # Вызываем check_work_permissibility через WorkAnalyzer
    # WorkAnalyzer должен иметь метод process или использовать свою функцию
    try:
        # WorkAnalyzer должен зарегистрировать check_work_permissibility и вызывать ее через LLM
        result = work_analyzer.analyze(planned_works, regulations, weather)
        return result
    except Exception as e:
        raise RuntimeError(f"Ошибка при анализе ситуации с работами: {e}")

