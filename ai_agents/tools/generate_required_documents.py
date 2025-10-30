"""Tool для координации генерации документов через PermitGenerator и ReportWriter из helpers."""
from typing import Dict, Any, List


# Определение функции в формате OpenAI
TOOL_DEFINITION = {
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


def execute(strategy: Dict[str, Any], work_schedule: Dict[str, Any], regulations: Dict[str, Any],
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
        permit_generator: Экземпляр PermitGenerator агента (dependency injection)
        report_writer: Экземпляр ReportWriter агента (dependency injection)
    
    Returns:
        Список путей к сгенерированным документам
    """
    generated_documents = []
    
    # Генерируем наряд-допуск, если нужно
    if strategy.get("need_work_permit", False):
        if permit_generator is None:
            raise ValueError("PermitGenerator не передан. Требуется dependency injection.")
        
        allowed_works = analysis_result.get("allowed_works", [])
        if allowed_works:
            try:
                # Вызываем PermitGenerator для генерации и сохранения наряда-допуска
                documents = permit_generator.generate_permit(allowed_works, date, weather)
                if isinstance(documents, list):
                    generated_documents.extend(documents)
                else:
                    generated_documents.append(documents)
            except Exception as e:
                raise RuntimeError(f"Ошибка при генерации наряда-допуска: {e}")
    
    # Генерируем докладную записку, если нужно
    if strategy.get("need_report", False):
        if report_writer is None:
            raise ValueError("ReportWriter не передан. Требуется dependency injection.")
        
        blocked_works = analysis_result.get("blocked_works", [])
        if blocked_works:
            try:
                # Вызываем ReportWriter для генерации и сохранения докладной
                documents = report_writer.generate_report(date, weather, blocked_works, work_schedule, regulations)
                if isinstance(documents, list):
                    generated_documents.extend(documents)
                else:
                    generated_documents.append(documents)
            except Exception as e:
                raise RuntimeError(f"Ошибка при генерации докладной записки: {e}")
    
    return generated_documents

