"""Tool для анализа ситуации с работами через WorkAnalyzer."""
from typing import Dict, Any
import json

from ai_agents.tools.base_tool import BaseTool


class AnalyzeWorkSituationTool(BaseTool):
    """Tool для анализа ситуации с работами через WorkAnalyzer."""
    
    @property
    def definition(self) -> Dict[str, Any]:
        """Определение tool в формате OpenAI."""
        return {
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
    
    def execute(self, work_schedule: Dict[str, Any], regulations: Dict[str, Any], weather: str, date: str,
                work_analyzer=None) -> Dict[str, Any]:
        """
        Анализирует ситуацию с работами через WorkAnalyzer.
        
        Args:
            work_schedule: План-график работ
            regulations: Регламент проведения работ
            weather: Метеорологическая сводка
            date: Дата выполнения работ
            work_analyzer: Экземпляр WorkAnalyzer агента (опционально, создается внутри)
        
        Returns:
            Результат анализа с решением о разрешенности работ (результат check_work_permissibility)
        """
        # WorkAnalyzer создается внутри или передается, в зависимости от реализации
        from ai_agents.helpers.work_analyzer import WorkAnalyzer
        
        try:
            analyzer = work_analyzer or WorkAnalyzer()
            planned_works = work_schedule.get("planned_works", {})
            result = analyzer.analyze(planned_works, regulations, weather)
            return result
        except Exception as e:
            raise RuntimeError(f"Ошибка при анализе ситуации с работами: {e}")


# Для обратной совместимости - создаем экземпляр по умолчанию
_analyze_work_situation_tool = AnalyzeWorkSituationTool()

# Экспортируем для обратной совместимости
TOOL_DEFINITION = _analyze_work_situation_tool.definition
execute = _analyze_work_situation_tool.execute
