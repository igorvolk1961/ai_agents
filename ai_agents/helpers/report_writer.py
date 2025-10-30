"""Сервис генерации и сохранения докладной записки (ReportWriter).

Генерирует текст докладной об отклонении и сохраняет документ.
Использует агент `GenerateDeviationReportAgent` и tool `save_report`.
"""

from typing import List, Dict, Any

from logger import get_logger
from ai_agents.generate_deviation_report_agent import GenerateDeviationReportAgent
from ai_agents.tools import save_report_execute


class ReportWriter:
    """Сервис: генерирует и сохраняет докладную записку."""

    def __init__(self, name: str = "ReportWriter") -> None:
        self.logger = get_logger(name)

    def generate_report(
        self,
        date: str,
        weather: str,
        blocked_works: List[str],
        work_schedule: Dict[str, Any],
        regulations: Dict[str, Any],
    ) -> str:
        """Генерирует и сохраняет докладную записку.

        Args:
            date: дата работ
            weather: метеорологическая сводка
            blocked_works: список заблокированных работ
            work_schedule: план-график работ
            regulations: регламент

        Returns:
            Путь к сохраненному файлу
        """
        if not blocked_works:
            raise ValueError("Нет заблокированных работ — докладная не требуется.")

        self.logger.info("Генерация докладной записки начата")
        self.logger.debug(f"Заблокированные работы: {blocked_works}")

        # 1) Генерация текста докладной через отдельного AI-агента
        try:
            generator = GenerateDeviationReportAgent()
            report_text = generator.process(
                date=date,
                weather=weather,
                blocked_works=blocked_works,
                planned_works=work_schedule,
                regulations=regulations,
            )
        except TypeError as e:
            self.logger.error(f"Не удалось создать агент GenerateDeviationReportAgent: {e}")
            raise

        # 2) Сохранение документа
        filename = f"deviation_report_{date}"
        path = save_report_execute(
            document_text=report_text,
            filename=filename,
        )

        self.logger.info(f"Докладная записка сохранена: {path}")
        return path


