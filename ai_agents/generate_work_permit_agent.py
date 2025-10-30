from typing import List

from logger import get_logger
from ai_agents.base_ai_agent import BaseAIAgent


class GenerateWorkPermitAgent(BaseAIAgent):
    """AI-агент для генерации текста наряда-допуска."""

    def __init__(self, name: str = "GenerateWorkPermitAgent") -> None:
        super().__init__(name=name)
        self.logger = get_logger(name)
        self._system_prompt = (
            "Ты помогаешь формировать официальные документы - наряды-допуски на строительные работы. "
            "Используй деловой стиль."
        )

    # Реализация абстрактного метода BaseAgent
    def process(self, allowed_works: List[str], date: str, weather: str) -> str:  # type: ignore[override]
        works_description = ", ".join(allowed_works)
        prompt = (
            f"Сформируй наряд-допуск на выполнение следующих работ:\n"
            f"Дата: {date}\n"
            f"Погода: {weather}\n"
            f"Допустимые работы: {works_description}\n\n"
            f"Формат: краткий и деловой стиль, указать все допустимые работы."
        )
        try:
            return self.llm_client.process(prompt, system_prompt=self._system_prompt)
        except Exception as e:
            raise RuntimeError(f"Ошибка при генерации наряда-допуска: {e}")
