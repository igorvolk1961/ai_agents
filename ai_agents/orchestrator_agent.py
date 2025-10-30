"""OrchestratorAgent: LLM-оркестратор с function calling.

Цели:
- Определять, какие инструменты нужны, анализируя задачу и descriptions функций
- Вызывать только релевантные функции: get_current_date, get_weather, get_document
- Иметь в списке лишний инструмент (estimate_work_cost) и не вызывать его без надобности
- Если данных/документов не получить — сообщать о невозможности выполнения
- Передавать полученные данные в `ConstructionManager` через tool `analyze_and_process`
"""

import json
from typing import Dict, Any, List

from logger import get_logger
from ai_agents.base_ai_agent import BaseAIAgent
 
from ai_agents.tools import (
    # Определения
    ORCHESTRATOR_TOOLS,
    GET_CURRENT_DATE_DEF,
    GET_WEATHER_DEF,
    GET_DOCUMENT_DEF,
    ESTIMATE_WORK_COST_DEF,
    ANALYZE_AND_PROCESS_DEF,
    # Исполнители
    get_current_date_execute,
    get_weather_execute,
    get_document_execute,
    estimate_work_cost_execute,
    analyze_and_process_execute,
)


class OrchestratorAgent(BaseAIAgent):
    """LLM-оркестратор задач с выбором инструментов по описанию."""

    def __init__(
        self,
        name: str = "OrchestratorAgent",
    ) -> None:
        super().__init__(name=name)
        self.logger = get_logger(name)

        # Координатор создаётся внутри инструмента analyze_and_process

        # Доступные инструменты оркестратора (стандартный список)
        self.available_tool_defs = ORCHESTRATOR_TOOLS

        # Регистрация функций для function calling
        # Базовые источники данных
        self.register_function(get_current_date_execute, GET_CURRENT_DATE_DEF)
        self.register_function(get_weather_execute, GET_WEATHER_DEF)
        self.register_function(get_document_execute, GET_DOCUMENT_DEF)
        # Фиктивный инструмент (не должен вызываться без надобности)
        self.register_function(estimate_work_cost_execute, ESTIMATE_WORK_COST_DEF)

        # Инструмент сам создаёт ConstructionManager внутри
        self.register_function(analyze_and_process_execute, ANALYZE_AND_PROCESS_DEF)

    def process(self, task_description: str) -> Dict[str, Any]:
        """Запускает задачу. Возвращает результат или ошибку невозможности выполнения.

        Поведение:
        - LLM анализирует descriptions доступных инструментов и выбирает релевантные
        - Если необходимых инструментов (по описанию) нет среди доступных, LLM должен вернуть отказ
        - После вызовов функций итоговое решение формируется через analyze_and_process
        """
        system_prompt = (
            "Ты оркестратор. Не выдумывай данных. Используй только доступные функции. "
            "Если какой-то вход (дата, погода, регламент, план работ) недоступен из инструментов, "
            "верни понятный отказ: почему задачу выполнить невозможно. Для итоговой обработки "
            "используй analyze_and_process только после получения всех необходимых входов."
        )

        loop_result = self.run_function_call_loop(
            system_prompt=system_prompt,
            user_prompt=task_description,
            tools=self.available_tool_defs,
            max_steps=None,
        )
        tool_results_messages = loop_result.get("tool_results_messages", [])

        # Проверим, были ли ошибки "document_not_found" и пр.
        for m in tool_results_messages:
            if m.get("role") == "tool":
                try:
                    payload = json.loads(m.get("content", "{}"))
                except json.JSONDecodeError:
                    payload = {}
                if isinstance(payload, dict) and payload.get("error") in {"document_not_found", "date_unavailable", "weather_unavailable"}:
                    return {"error": payload.get("error"), "message": payload.get("message")}

        # Если ошибок нет, предполагаем, что LLM вызвал analyze_and_process, и он вернул пути к документам
        # Находим последний результат от analyze_and_process
        generated_docs: List[str] = []
        for m in tool_results_messages:
            if m.get("role") == "tool" and m.get("name") == "analyze_and_process":
                try:
                    data = json.loads(m.get("content", "[]"))
                except json.JSONDecodeError:
                    data = []
                if isinstance(data, list):
                    generated_docs = data

        if not generated_docs:
            self.logger.warning("Итоговые документы не получены от инструментов")
            return {"error": "no_result", "message": "Инструменты не вернули итоговых документов"}

        return {"documents": generated_docs}


