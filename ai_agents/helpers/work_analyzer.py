"""Сервис анализа работ (WorkAnalyzer).

Задача: проверить допустимость каждого из запланированных видов работ
согласно регламенту и текущей погоде. Использует tool `check_work_permissibility`.
"""

from typing import Dict, Any

from logger import get_logger
from ai_agents.tools import (
    CHECK_WORK_PERMISSIBILITY_DEF,
    check_work_permissibility_execute,
)


class WorkAnalyzer:
    """AI агент, предоставляющий функцию анализа допустимости работ.

    Примечание: Логика проверки единообразна для любых видов работ;
    особые статусы определяются только регламентом.
    """

    def __init__(self, name: str = "WorkAnalyzer") -> None:
        self.logger = get_logger(name)

    def analyze(self, planned_works: Dict[str, bool], regulations: Dict[str, Any], weather: str) -> Dict[str, Any]:
        """Проверяет допустимость работ.

        Args:
            planned_works: словарь запланированных работ {work_type: bool}
            regulations: регламент с правилами
            weather: текущая метеосводка

        Returns:
            Результат `check_work_permissibility.execute(...)`.
        """
        self.logger.info("Начат анализ допустимости работ")
        self.logger.debug(f"План работ: {planned_works}")
        self.logger.debug(f"Погода: {weather}")

        result = check_work_permissibility_execute(
            planned_works=planned_works,
            regulations=regulations,
            weather=weather,
        )

        self.logger.info("Завершен анализ допустимости работ")
        self.logger.debug(f"Результат анализа: {result}")
        return result


