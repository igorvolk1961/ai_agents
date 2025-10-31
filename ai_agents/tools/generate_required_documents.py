"""Tool для координации генерации документов через PermitGenerator и ReportWriter из helpers."""
from typing import Dict, Any, List

from ai_agents.tools.base_tool import BaseTool


class GenerateRequiredDocumentsTool(BaseTool):
    """Tool для координации генерации документов через PermitGenerator и ReportWriter."""
    
    @property
    def definition(self) -> Dict[str, Any]:
        """Определение tool в формате OpenAI."""
        return {
            "type": "function",
            "function": {
                "name": "generate_required_documents",
                "description": "Координирует генерацию документов через PermitGenerator и ReportWriter на основе стратегии и результатов анализа. Формирует наряд-допуск для допустимых работ и докладную записку для заблокированных работ.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "strategy": {
                            "type": "object",
                            "description": "Стратегия генерации документов (результат decide_document_strategy)"
                        },
                        "work_schedule": {
                            "type": "object",
                            "description": "План-график работ"
                        },
                        "regulations": {
                            "type": "object",
                            "description": "Регламент проведения работ"
                        },
                        "weather": {
                            "type": "string",
                            "description": "Метеорологическая сводка"
                        },
                        "date": {
                            "type": "string",
                            "description": "Дата выполнения работ"
                        },
                        "analysis_result": {
                            "type": "object",
                            "description": "Результат анализа допустимости работ"
                        }
                    },
                    "required": ["strategy", "work_schedule", "regulations", "weather", "date", "analysis_result"]
                }
            }
        }
    
    def execute(self, strategy: Dict[str, Any], work_schedule: Dict[str, Any], regulations: Dict[str, Any],
                weather: str, date: str, analysis_result: Dict[str, Any],
                permit_generator=None, report_writer=None) -> List[str]:
        """
        Координирует генерацию документов через PermitGenerator и ReportWriter.
        
        Args:
            strategy: Стратегия генерации документов (need_work_permit, need_report)
            work_schedule: План-график работ
            regulations: Регламент проведения работ
            weather: Метеорологическая сводка
            date: Дата выполнения работ
            analysis_result: Результат анализа допустимости работ
            permit_generator: Экземпляр PermitGenerator агента (опционально, создается внутри)
            report_writer: Экземпляр ReportWriter агента (опционально, создается внутри)
        
        Returns:
            Список путей к сгенерированным документам
        """
        from ai_agents.helpers.permit_writer import PermitWriter
        from ai_agents.helpers.report_writer import ReportWriter
        
        generated_documents = []
        
        # Генерируем наряд-допуск, если нужно
        if strategy.get("need_work_permit", False):
            permit_gen = permit_generator or PermitWriter()
            
            allowed_works = analysis_result.get("allowed_works", [])
            if allowed_works:
                try:
                    # Вызываем PermitGenerator для генерации и сохранения наряда-допуска
                    documents = permit_gen.generate_permit(allowed_works, date, weather)
                    if isinstance(documents, list):
                        generated_documents.extend(documents)
                    else:
                        generated_documents.append(documents)
                except Exception as e:
                    raise RuntimeError(f"Ошибка при генерации наряда-допуска: {e}")
        
        # Генерируем докладную записку, если нужно
        if strategy.get("need_report", False):
            report_wrt = report_writer or ReportWriter()
            
            blocked_works = analysis_result.get("blocked_works", [])
            if blocked_works:
                try:
                    # Вызываем ReportWriter для генерации и сохранения докладной
                    documents = report_wrt.generate_report(date, weather, blocked_works, work_schedule, regulations)
                    if isinstance(documents, list):
                        generated_documents.extend(documents)
                    else:
                        generated_documents.append(documents)
                except Exception as e:
                    raise RuntimeError(f"Ошибка при генерации докладной записки: {e}")
        
        return generated_documents


# Для обратной совместимости - создаем экземпляр по умолчанию
_generate_required_documents_tool = GenerateRequiredDocumentsTool()

# Экспортируем для обратной совместимости
TOOL_DEFINITION = _generate_required_documents_tool.definition
execute = _generate_required_documents_tool.execute
