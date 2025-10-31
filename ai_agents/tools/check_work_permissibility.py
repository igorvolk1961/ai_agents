"""Tool для проверки допустимости работ согласно регламенту и погодным условиям."""
import json
from typing import Dict, Any

from ai_agents.tools.base_tool import BaseTool
from ai_agents.check_work_permissibility_agent import CheckWorkPermissibilityAgent
from logger import get_logger

_log = get_logger("tool.check_work_permissibility")


class CheckWorkPermissibilityTool(BaseTool):
    """Tool для проверки допустимости работ согласно регламенту и погодным условиям.
    
    Использует LLM для работы с произвольной структурой входных данных.
    """
    
    @property
    def definition(self) -> Dict[str, Any]:
        """Определение tool в формате OpenAI."""
        return {
            "type": "function",
            "function": {
                "name": "check_work_permissibility",
                "description": "Проверяет разрешенность каждого запланированного вида работ согласно регламенту и погодным условиям. Работает с произвольной структурой входных данных - анализирует структуру плана работ и регламента, извлекает информацию о запланированных работах и правилах, сравнивает с текущей погодой. Возвращает список разрешенных и заблокированных работ с обоснованием.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "planned_works": {
                            "type": "object",
                            "description": "Словарь или объект с запланированными работами (структура может быть произвольной)"
                        },
                        "regulations": {
                            "type": "object",
                            "description": "Регламент проведения работ с правилами для каждого типа работ (структура может быть произвольной)"
                        },
                        "weather": {
                            "type": "string",
                            "description": "Текущая метеорологическая сводка"
                        }
                    },
                    "required": ["planned_works", "regulations", "weather"]
                }
            }
        }
    
    def execute(self, planned_works: Dict[str, Any], regulations: Dict[str, Any], weather: str) -> Dict[str, Any]:
        """
        Проверяет разрешенность каждого запланированного вида работ с использованием LLM.
        
        Args:
            planned_works: Словарь или объект с запланированными работами (может иметь любую структуру)
            regulations: Регламент с правилами (может иметь любую структуру)
            weather: Метеорологическая сводка ("ясно", "дождь", "сильный ветер")
        
        Returns:
            Словарь с результатами проверки:
            {
                "work_status": [...],
                "allowed_works": list[str],
                "blocked_works": list[str],
                "has_blocked": bool,
                "reasoning": str
            }
        """
        try:
            # Создаем агента для анализа произвольной структуры данных
            agent = CheckWorkPermissibilityAgent()
            result = agent.process(
                planned_works=planned_works,
                regulations=regulations,
                weather=weather
            )
            return result
        except Exception as e:
            _log.error(f"Ошибка при проверке допустимости работ: {e}")
            raise RuntimeError(f"Ошибка при проверке допустимости работ: {e}")


# Для обратной совместимости - создаем экземпляр по умолчанию
_check_work_permissibility_tool = CheckWorkPermissibilityTool()

# Экспортируем для обратной совместимости
TOOL_DEFINITION = _check_work_permissibility_tool.definition
execute = _check_work_permissibility_tool.execute
