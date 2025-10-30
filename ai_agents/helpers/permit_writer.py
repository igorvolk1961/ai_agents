"""Сервис генерации и сохранения наряда-допуска (PermitWriter).

Формирует текст наряда-допуска для всех допустимых работ и сохраняет документ.
Использует агент `GenerateWorkPermitAgent` и tool `save_work_permit`.
"""

from typing import List

from logger import get_logger
from ai_agents.generate_work_permit_agent import GenerateWorkPermitAgent
from ai_agents.tools import save_work_permit_execute


class PermitWriter:
    """Сервис: генерирует и сохраняет наряд-допуск."""

    def __init__(self, name: str = "PermitWriter") -> None:
        self.logger = get_logger(name)

    def generate_permit(self, allowed_works: List[str], date: str, weather: str) -> str:
        """Генерирует и сохраняет наряд-допуск.

        Args:
            allowed_works: список названий допустимых работ
            date: дата выполнения работ
            weather: метеорологическая сводка

        Returns:
            Путь к сохраненному файлу
        """
        if not allowed_works:
            raise ValueError("Список допустимых работ пуст — нечего включать в наряд-допуск.")

        self.logger.info("Генерация наряда-допуска начата")
        self.logger.debug(f"Допустимые работы: {allowed_works}")

        # 1) Генерация текста наряда через отдельного AI-агента
        try:
            generator = GenerateWorkPermitAgent()
            permit_text = generator.process(allowed_works=allowed_works, date=date, weather=weather)
        except TypeError as e:
            self.logger.error(f"Не удалось создать агент GenerateWorkPermitAgent: {e}")
            raise

        # 2) Сохранение документа
        filename = f"work_permit_{date}"
        path = save_work_permit_execute(
            document_text=permit_text,
            filename=filename,
        )

        self.logger.info(f"Наряд-допуск сохранен: {path}")
        return path


