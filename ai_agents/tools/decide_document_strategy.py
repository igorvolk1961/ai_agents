"""Tool для принятия решения о типах документов для генерации."""
from typing import Dict, Any
import json

from ai_agents.tools.base_tool import BaseTool


class DecideDocumentStrategyTool(BaseTool):
    """Tool для принятия решения о типах документов для генерации."""
    
    @property
    def definition(self) -> Dict[str, Any]:
        """Определение tool в формате OpenAI."""
        return {
            "type": "function",
            "function": {
                "name": "decide_document_strategy",
                "description": "Принимает решение о типах документов для генерации на основе результата проверки допустимости работ. Определяет, какие документы нужно сформировать: наряд-допуск (если есть допустимые работы) и докладная записка (если есть заблокированные работы).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "analysis_result": {
                            "type": "object",
                            "description": "Результат анализа допустимости работ от check_work_permissibility"
                        }
                    },
                    "required": ["analysis_result"]
                }
            }
        }
    
    def execute(self, analysis_result: Dict[str, Any], llm_client=None) -> Dict[str, Any]:
        """
        Принимает решение о типах документов для генерации.
        
        Args:
            analysis_result: Результат анализа допустимости работ (от check_work_permissibility)
            llm_client: Клиент LLM для принятия решения (опционально)
        
        Returns:
            Словарь с решением:
            {
                "need_work_permit": bool,
                "need_report": bool,
                "reasoning": str
            }
        """
        # Получаем данные из результата анализа
        allowed_works = analysis_result.get("allowed_works", [])
        blocked_works = analysis_result.get("blocked_works", [])
        has_blocked = analysis_result.get("has_blocked", False)
        
        # Логика принятия решения
        need_work_permit = len(allowed_works) > 0
        need_report = has_blocked
        
        reasoning_parts = []
        if need_work_permit:
            reasoning_parts.append(f"Есть допустимые работы: {', '.join(allowed_works)}")
        if need_report:
            reasoning_parts.append(f"Есть заблокированные работы: {', '.join(blocked_works)}")
        
        reasoning = ". ".join(reasoning_parts) if reasoning_parts else "Все работы заблокированы"
        
        # Можно использовать LLM для более сложной логики, но базовая логика проста
        if llm_client:
            prompt = f"""На основе результата анализа работ определи, какие документы нужно сформировать.

Допустимые работы: {', '.join(allowed_works) if allowed_works else 'нет'}
Заблокированные работы: {', '.join(blocked_works) if blocked_works else 'нет'}

Ответь в формате JSON:
{{
    "need_work_permit": true/false,
    "need_report": true/false,
    "reasoning": "объяснение решения"
}}"""
            
            try:
                response = llm_client.process(prompt)
                # Парсим JSON ответ
                if response.strip().startswith("{"):
                    return json.loads(response)
            except:
                pass  # Fallback к простой логике
        
        return {
            "need_work_permit": need_work_permit,
            "need_report": need_report,
            "reasoning": reasoning
        }


# Для обратной совместимости - создаем экземпляр по умолчанию
_decide_document_strategy_tool = DecideDocumentStrategyTool()

# Экспортируем для обратной совместимости
TOOL_DEFINITION = _decide_document_strategy_tool.definition
execute = _decide_document_strategy_tool.execute
