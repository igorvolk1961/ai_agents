"""Пакет с определениями и реализациями всех tools для function calling."""

# Импортируем все tool определения и функции
from .get_current_date import TOOL_DEFINITION as GET_CURRENT_DATE_DEF, execute as get_current_date_execute
from .get_weather import TOOL_DEFINITION as GET_WEATHER_DEF, execute as get_weather_execute
from .get_document import TOOL_DEFINITION as GET_DOCUMENT_DEF, execute as get_document_execute
from .estimate_work_cost import TOOL_DEFINITION as ESTIMATE_WORK_COST_DEF, execute as estimate_work_cost_execute
from .check_work_permissibility import TOOL_DEFINITION as CHECK_WORK_PERMISSIBILITY_DEF, execute as check_work_permissibility_execute
from .generate_work_permit import TOOL_DEFINITION as GENERATE_WORK_PERMIT_DEF, execute as generate_work_permit_execute
from .save_work_permit import TOOL_DEFINITION as SAVE_WORK_PERMIT_DEF, execute as save_work_permit_execute
from .generate_deviation_report import TOOL_DEFINITION as WRITE_DEVIATION_REPORT_DEF, execute as write_deviation_report_execute
from .save_report import TOOL_DEFINITION as SAVE_REPORT_DEF, execute as save_report_execute
from .analyze_work_situation import TOOL_DEFINITION as ANALYZE_WORK_SITUATION_DEF, execute as analyze_work_situation_execute
from .decide_document_strategy import TOOL_DEFINITION as DECIDE_DOCUMENT_STRATEGY_DEF, execute as decide_document_strategy_execute
from .generate_required_documents import TOOL_DEFINITION as GENERATE_REQUIRED_DOCUMENTS_DEF, execute as generate_required_documents_execute
from .analyze_and_process import TOOL_DEFINITION as ANALYZE_AND_PROCESS_DEF, execute as analyze_and_process_execute

# Экспортируем все определения tools для удобного использования
__all__ = [
    # Определения для OrchestratorAgent (5 функций)
    'GET_CURRENT_DATE_DEF',
    'GET_WEATHER_DEF',
    'GET_DOCUMENT_DEF',
    'ESTIMATE_WORK_COST_DEF',
    'ANALYZE_AND_PROCESS_DEF',
    # Определения для WorkAnalyzer (1 функция)
    'CHECK_WORK_PERMISSIBILITY_DEF',
    # Определения для PermitGenerator (2 функции)
    'GENERATE_WORK_PERMIT_DEF',
    'SAVE_WORK_PERMIT_DEF',
    # Определения для ReportWriter (2 функции)
    'WRITE_DEVIATION_REPORT_DEF',
    'SAVE_REPORT_DEF',
    # Определения для AIConstructionManager (3 функции)
    'ANALYZE_WORK_SITUATION_DEF',
    'DECIDE_DOCUMENT_STRATEGY_DEF',
    'GENERATE_REQUIRED_DOCUMENTS_DEF',
    # Функции execute
    'get_current_date_execute',
    'get_weather_execute',
    'get_document_execute',
    'estimate_work_cost_execute',
    'check_work_permissibility_execute',
    'generate_work_permit_execute',
    'save_work_permit_execute',
    'write_deviation_report_execute',
    'save_report_execute',
    'analyze_work_situation_execute',
    'decide_document_strategy_execute',
    'generate_required_documents_execute',
    'analyze_and_process_execute',
]

# Списки всех tool определений по агентам (для удобной регистрации)
ORCHESTRATOR_TOOLS = [
    GET_CURRENT_DATE_DEF,
    GET_WEATHER_DEF,
    GET_DOCUMENT_DEF,
    ESTIMATE_WORK_COST_DEF,
    ANALYZE_AND_PROCESS_DEF,
]

WORK_ANALYZER_TOOLS = [
    CHECK_WORK_PERMISSIBILITY_DEF,
]

PERMIT_GENERATOR_TOOLS = [
    GENERATE_WORK_PERMIT_DEF,
    SAVE_WORK_PERMIT_DEF,
]

REPORT_WRITER_TOOLS = [
    WRITE_DEVIATION_REPORT_DEF,
    SAVE_REPORT_DEF,
]

AICONSTRUCTION_MANAGER_TOOLS = [
    ANALYZE_WORK_SITUATION_DEF,
    DECIDE_DOCUMENT_STRATEGY_DEF,
    GENERATE_REQUIRED_DOCUMENTS_DEF,
]
