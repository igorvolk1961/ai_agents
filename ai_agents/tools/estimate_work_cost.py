"""Фиктивный tool для оценки стоимости работ (для тестирования выбора релевантных функций)."""
from typing import Dict, Any

from ai_agents.tools.base_tool import BaseTool


class EstimateWorkCostTool(BaseTool):
    """Tool для оценки стоимости работ."""
    
    @property
    def definition(self) -> Dict[str, Any]:
        """Определение tool в формате OpenAI."""
        return {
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
    
    def execute(self, work_type: str, work_volume: float) -> Dict[str, Any]:
        """
        Оценивает стоимость работ.
        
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


# Для обратной совместимости - создаем экземпляр по умолчанию
_estimate_work_cost_tool = EstimateWorkCostTool()

# Экспортируем для обратной совместимости
TOOL_DEFINITION = _estimate_work_cost_tool.definition
execute = _estimate_work_cost_tool.execute
