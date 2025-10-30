"""Координатор строительных работ (ConstructionManager).

Оркестрирует анализ допустимости работ и генерацию документов, используя
`WorkAnalyzer`, `PermitWriter`, `ReportWriter` через dependency injection.
"""

from typing import Dict, Any, List

from logger import get_logger
from ai_agents.helpers.work_analyzer import WorkAnalyzer
from ai_agents.helpers.permit_writer import PermitWriter
from ai_agents.helpers.report_writer import ReportWriter


class ConstructionManager:
    """Координатор полного цикла: анализ → документы."""

    def __init__(self, name: str = "ConstructionManager") -> None:
        self.logger = get_logger(name)
        self.work_analyzer = WorkAnalyzer()
        self.permit_generator = PermitWriter()
        self.report_writer = ReportWriter()

    def process(
        self,
        work_schedule: Dict[str, Any],
        regulations: Dict[str, Any],
        weather: str,
        date: str,
    ) -> List[str]:
        """Выполняет анализ и генерирует необходимые документы.

        Возвращает список путей к созданным документам.
        """
        self.logger.info("Старт обработки AIConstructionManager")

        # 1) Анализ допустимости
        planned_works = work_schedule.get("planned_works", {})
        analysis = self.work_analyzer.analyze(
            planned_works=planned_works,
            regulations=regulations,
            weather=weather,
        )

        allowed_works = analysis.get("allowed_works", [])
        blocked_works = analysis.get("blocked_works", [])

        # 2) Решение по документам
        need_work_permit = len(allowed_works) > 0
        need_report = len(blocked_works) > 0

        generated_paths: List[str] = []

        # 3) Генерация наряда-допуска (если есть допустимые работы)
        if need_work_permit:
            path = self.permit_generator.generate_permit(
                allowed_works=allowed_works,
                date=date,
                weather=weather,
            )
            generated_paths.append(path)

        # 4) Генерация докладной (если есть заблокированные работы)
        if need_report:
            path = self.report_writer.generate_report(
                date=date,
                weather=weather,
                blocked_works=blocked_works,
                work_schedule=work_schedule,
                regulations=regulations,
            )
            generated_paths.append(path)

        self.logger.info("Обработка AIConstructionManager завершена")
        return generated_paths


