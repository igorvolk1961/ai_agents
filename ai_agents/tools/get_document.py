"""Tool для получения документов из базы знаний."""
import json
import sys
from pathlib import Path
from typing import Dict, Any

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agents.rag_simulator import RAGSimulator

# Глобальный экземпляр симулятора (singleton pattern)
_rag_simulator: RAGSimulator = None


# Определение функции в формате OpenAI
TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "get_document",
        "description": "Получает документ из базы знаний. Доступные типы: 'work_schedule' (план-график работ), 'regulations' (регламент проведения работ), 'template' (шаблон документа). Если документ не найден в базе знаний, возвращает ошибку - задачу выполнить невозможно.",
        "parameters": {
            "type": "object",
            "properties": {
                "document_type": {
                    "type": "string",
                    "description": "Тип документа: 'work_schedule', 'regulations', или 'template'",
                    "enum": ["work_schedule", "regulations", "template"]
                },
                "template_name": {
                    "type": "string",
                    "description": "Имя файла шаблона (требуется только для document_type='template')"
                }
            },
            "required": ["document_type"]
        }
    }
}


def execute(document_type: str, template_name: str = None) -> Dict[str, Any] | str:
    """
    Реализация функции получения документа из базы знаний.
    
    Args:
        document_type: Тип документа ("work_schedule", "regulations", "template")
        template_name: Имя шаблона (требуется только для document_type="template")
    
    Returns:
        Содержимое документа (dict для JSON, str для шаблонов),
        или dict с ошибкой если документ не найден
    """
    global _rag_simulator
    
    if _rag_simulator is None:
        _rag_simulator = RAGSimulator()
    
    try:
        kwargs = {}
        if document_type == "template":
            if not template_name:
                return {
                    "error": "document_not_found",
                    "document_type": document_type,
                    "message": "Для получения шаблона необходимо указать template_name"
                }
            kwargs["template_name"] = template_name
        
        result = _rag_simulator.process(document_type, **kwargs)
        return result
    except FileNotFoundError as e:
        return {
            "error": "document_not_found",
            "document_type": document_type,
            "message": f"Документ {document_type} не найден в базе знаний"
        }
    except Exception as e:
        return {
            "error": "document_error",
            "document_type": document_type,
            "message": f"Ошибка при получении документа: {e}"
        }

