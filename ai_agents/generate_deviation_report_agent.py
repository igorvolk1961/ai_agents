from typing import List, Dict, Any

from logger import get_logger
from ai_agents.base_ai_agent import BaseAIAgent


class GenerateDeviationReportAgent(BaseAIAgent):
    """AI-агент для генерации текста докладной записки."""

    def __init__(self, name: str = "GenerateDeviationReportAgent") -> None:
        super().__init__(name=name)
        self.logger = get_logger(name)
        self._system_prompt = (
            "Ты помогаешь формировать официальные документы - докладные записки. "
            "Используй деловой официальный стиль."
        )

    # Реализация абстрактного метода BaseAgent
    def process(  # type: ignore[override]
        self,
        date: str,
        weather: str,
        blocked_works: List[str],
        planned_works: Dict[str, Any],
        regulations: Dict[str, Any],
    ) -> str:
        blocked_works_str = ", ".join(blocked_works)
        prompt = (
            "Напиши докладную записку руководству об отклонении от графика выполнения работ.\n\n"
            f"Дата: {date}\n"
            f"Погода: {weather}\n"
            f"Заблокированные работы: {blocked_works_str}\n\n"
            "Причина блокировки: погодные условия не соответствуют требованиям регламента безопасности.\n\n"
            "Формат: официальный деловой стиль, указать какие работы заблокированы и почему."
        )
        try:
            return self.llm_client.process(prompt, system_prompt=self._system_prompt)
        except Exception as e:
            raise RuntimeError(f"Ошибка при генерации докладной записки: {e}")
