"""Пакет с определениями и реализациями всех tools для function calling."""

# Импортируем все tool классы
from .get_current_date import GetCurrentDateTool
from .get_weather import GetWeatherTool
from .get_document import GetDocumentTool
from .estimate_work_cost import EstimateWorkCostTool
from .analyze_and_process import AnalyzeAndProcessTool
from .check_work_permissibility import CheckWorkPermissibilityTool
from .generate_work_permit import GenerateWorkPermitTool
from .save_work_permit import SaveWorkPermitTool
from .generate_deviation_report import GenerateDeviationReportTool
from .save_report import SaveReportTool
from .analyze_work_situation import AnalyzeWorkSituationTool
from .decide_document_strategy import DecideDocumentStrategyTool
from .generate_required_documents import GenerateRequiredDocumentsTool

# Создаем экземпляры tools для использования (используем напрямую: tool.definition и tool как callable)
get_current_date = GetCurrentDateTool()
get_weather = GetWeatherTool()
get_document = GetDocumentTool()
estimate_work_cost = EstimateWorkCostTool()
analyze_and_process = AnalyzeAndProcessTool()
check_work_permissibility = CheckWorkPermissibilityTool()
generate_work_permit = GenerateWorkPermitTool()
save_work_permit = SaveWorkPermitTool()
generate_deviation_report = GenerateDeviationReportTool()
save_report = SaveReportTool()
analyze_work_situation = AnalyzeWorkSituationTool()
decide_document_strategy = DecideDocumentStrategyTool()
generate_required_documents = GenerateRequiredDocumentsTool()

# Экспортируем все определения tools для удобного использования
__all__ = [
    # Экземпляры tools (используем напрямую: tool.definition вместо промежуточных переменных)
    'get_current_date',
    'get_weather',
    'get_document',
    'estimate_work_cost',
    'analyze_and_process',
    'check_work_permissibility',
    'generate_work_permit',
    'save_work_permit',
    'generate_deviation_report',
    'save_report',
    'analyze_work_situation',
    'decide_document_strategy',
    'generate_required_documents',
]

# Списки всех tool определений по агентам (для удобной регистрации)
ORCHESTRATOR_TOOLS = [
    get_current_date.definition,
    get_weather.definition,
    get_document.definition,
    estimate_work_cost.definition,
    analyze_and_process.definition,
]

WORK_ANALYZER_TOOLS = [
    check_work_permissibility.definition,
]

PERMIT_GENERATOR_TOOLS = [
    generate_work_permit.definition,
    save_work_permit.definition,
]

REPORT_WRITER_TOOLS = [
    generate_deviation_report.definition,
    save_report.definition,
]

AICONSTRUCTION_MANAGER_TOOLS = [
    analyze_work_situation.definition,
    decide_document_strategy.definition,
    generate_required_documents.definition,
]
