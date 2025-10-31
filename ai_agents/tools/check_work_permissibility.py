"""Tool для проверки допустимости работ согласно регламенту и погодным условиям."""
from typing import Dict, Any, List

from ai_agents.tools.base_tool import BaseTool


class CheckWorkPermissibilityTool(BaseTool):
    """Tool для проверки допустимости работ согласно регламенту и погодным условиям."""
    
    @property
    def definition(self) -> Dict[str, Any]:
        """Определение tool в формате OpenAI."""
        return {
            "type": "function",
            "function": {
                "name": "check_work_permissibility",
                "description": "Проверяет разрешенность каждого запланированного вида работ согласно регламенту и погодным условиям. Анализирует каждый тип запланированных работ на соответствие правилам безопасности. Логика проверки единообразна для всех видов работ: проверка, что текущая погода входит в список разрешенных погод из регламента для данного типа работ. Особый статус каких-либо видов работ определяется только регламентом, а не специальной логикой в коде.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "planned_works": {
                            "type": "object",
                            "description": "Словарь с запланированными работами (ключи - типы работ, значения - bool)"
                        },
                        "regulations": {
                            "type": "object",
                            "description": "Регламент проведения работ с правилами для каждого типа работ"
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
    
    def execute(self, planned_works: Dict[str, bool], regulations: Dict[str, Any], weather: str) -> Dict[str, Any]:
        """
        Проверяет разрешенность каждого запланированного вида работ.
        
        Args:
            planned_works: Словарь с запланированными работами (например, {"earth_works": True, "height_works": False})
            regulations: Регламент с правилами (например, {"rules": {"earth_works": ["ясно", "сильный ветер"]}})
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
        work_status = []
        allowed_works = []
        blocked_works = []
        
        rules = regulations.get("rules", {})
        
        # Маппинг типов работ на русские названия (можно расширить)
        work_names = {
            "earth_works": "земляные работы",
            "height_works": "высотные работы",
            "indoor_works": "работы в помещении"
        }
        
        # Проверяем каждый запланированный вид работ
        for work_type, is_planned in planned_works.items():
            if not is_planned:
                continue  # Пропускаем незапланированные работы
            
            work_name = work_names.get(work_type, work_type)
            
            # Получаем список разрешенных погод для данного типа работ из регламента
            allowed_weathers = rules.get(work_type, [])
            
            # Проверяем, разрешена ли текущая погода
            is_allowed = weather in allowed_weathers
            
            if is_allowed:
                reason = f"Работы разрешены при погоде: {weather}"
                allowed_works.append(work_name)
            else:
                reason = f"Работы запрещены при погоде: {weather}. Разрешенные погоды: {', '.join(allowed_weathers)}"
                blocked_works.append(work_name)
            
            work_status.append({
                "work_type": work_type,
                "work_name": work_name,
                "allowed": is_allowed,
                "reason": reason
            })
        
        has_blocked = len(blocked_works) > 0
        
        reasoning = f"Проверено видов работ: {len(work_status)}. "
        if has_blocked:
            reasoning += f"Заблокировано: {', '.join(blocked_works)}. "
        if allowed_works:
            reasoning += f"Разрешено: {', '.join(allowed_works)}."
        
        return {
            "work_status": work_status,
            "allowed_works": allowed_works,
            "blocked_works": blocked_works,
            "has_blocked": has_blocked,
            "reasoning": reasoning
        }


# Для обратной совместимости - создаем экземпляр по умолчанию
_check_work_permissibility_tool = CheckWorkPermissibilityTool()

# Экспортируем для обратной совместимости
TOOL_DEFINITION = _check_work_permissibility_tool.definition
execute = _check_work_permissibility_tool.execute
