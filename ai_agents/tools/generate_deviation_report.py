"""Tool для генерации текста докладной записки об отклонении от графика."""
from typing import List, Dict, Any
from ai_agents.generate_deviation_report_agent import GenerateDeviationReportAgent
from logger import get_logger

_log = get_logger("tool.generate_deviation_report")


# Определение функции в формате OpenAI
TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "write_deviation_report",
        "description": "Генерирует текст докладной записки об отклонении от графика выполнения работ из-за неблагоприятных погодных условий.",
        "parameters": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Дата, на которую были запланированы работы"
                },
                "weather": {
                    "type": "string",
                    "description": "Метеорологическая сводка"
                },
                "blocked_works": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    },
                    "description": "Список заблокированных видов работ"
                },
                "planned_works": {
                    "type": "object",
                    "description": "План-график работ"
                },
                "regulations": {
                    "type": "object",
                    "description": "Регламент проведения работ"
                }
            },
            "required": ["date", "weather", "blocked_works", "planned_works", "regulations"]
        }
    }
}


def execute(date: str, weather: str, blocked_works: List[str], planned_works: Dict[str, Any], 
            regulations: Dict[str, Any], llm_client=None) -> str:
    """
    Генерирует текст докладной записки.
    
    Args:
        date: Дата работ
        weather: Метеорологическая сводка
        blocked_works: Список заблокированных работ
        planned_works: План-график работ
        regulations: Регламент проведения работ
        llm_client: Клиент LLM для генерации текста (dependency injection)
    
    Returns:
        Текст докладной записки
    """
    if llm_client is None:
        raise ValueError("LLM client не передан. Требуется dependency injection.")
    
    try:
        agent = GenerateDeviationReportAgent(llm_client=llm_client)
        return agent.process(
            date=date,
            weather=weather,
            blocked_works=blocked_works,
            planned_works=planned_works,
            regulations=regulations,
        )
    except TypeError as e:
        _log.error(f"Не удалось создать агент GenerateDeviationReportAgent: {e}")
        raise
    except Exception as e:
        _log.error(f"Ошибка при генерации докладной записки: {e}")
        raise RuntimeError(f"Ошибка при генерации докладной записки: {e}")

