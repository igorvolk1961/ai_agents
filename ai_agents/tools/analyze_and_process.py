"""Tool для анализа и обработки работ через ConstructionManager (внутренняя инициализация)."""
from typing import Dict, Any, List

from ai_agents.tools.base_tool import BaseTool


class AnalyzeAndProcessTool(BaseTool):
    """Tool для анализа и обработки работ через ConstructionManager."""
    
    @property
    def definition(self) -> Dict[str, Any]:
        """Определение tool в формате OpenAI."""
        return {
            "type": "function",
            "function": {
                "name": "analyze_and_process",
                "description": "Выполняет полный цикл анализа и генерации документов через ConstructionManager. Менеджер создаётся внутри инструмента.",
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
    
    def execute(self, work_schedule: Dict[str, Any], regulations: Dict[str, Any], weather: str, date: str) -> List[str]:
        """
        Выполняет анализ и генерацию документов, создавая ConstructionManager внутри.
        
        Args:
            work_schedule: План-график работ
            regulations: Регламент проведения работ
            weather: Метеорологическая сводка
            date: Дата выполнения работ
        
        Returns:
            Список путей к сгенерированным документам
        """
        # Создаём менеджер внутри инструмента
        from ai_agents.helpers.construction_manager_ai import ConstructionManager
        ai_construction_manager = ConstructionManager()
        
        try:
            # Полный цикл обработки
            result = ai_construction_manager.process(work_schedule, regulations, weather, date)
            return result
        except Exception as e:
            raise RuntimeError(f"Ошибка при анализе и обработке работ: {e}")


# Для обратной совместимости - создаем экземпляр по умолчанию
_analyze_and_process_tool = AnalyzeAndProcessTool()

# Экспортируем для обратной совместимости
TOOL_DEFINITION = _analyze_and_process_tool.definition
execute = _analyze_and_process_tool.execute
