"""Tool для получения документов из базы знаний."""
import json
import sys
from pathlib import Path
from typing import Dict, Any

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from ai_agents.tools.base_tool import BaseTool


def _read_json(path: Path):
    """Вспомогательная функция для чтения JSON файлов."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _read_template(path: Path) -> str:
    """Вспомогательная функция для чтения шаблонов."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


class GetDocumentTool(BaseTool):
    """Tool для получения документов из базы знаний."""
    
    @property
    def definition(self) -> Dict[str, Any]:
        """Определение tool в формате OpenAI."""
        return {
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
    
    def execute(self, document_type: str, template_name: str = None) -> Dict[str, Any] | str:
        """
        Получает документ из базы знаний.
        
        Args:
            document_type: Тип документа ("work_schedule", "regulations", "template")
            template_name: Имя шаблона (требуется только для document_type="template")
        
        Returns:
            Содержимое документа (dict для JSON, str для шаблонов),
            или dict с ошибкой если документ не найден
        """
        try:
            cwd = Path.cwd()
            data_dirs = [
                cwd / "test_data",
                cwd / "data",
                Path(__file__).parent.parent.parent / "data",
            ]

            if document_type == "work_schedule":
                for d in data_dirs:
                    p = d / "work_schedule.json"
                    if p.exists():
                        return _read_json(p)
                raise FileNotFoundError("work_schedule.json not found")

            if document_type == "regulations":
                for d in data_dirs:
                    p = d / "regulations.json"
                    if p.exists():
                        return _read_json(p)
                raise FileNotFoundError("regulations.json not found")

            if document_type == "template":
                if not template_name:
                    return {
                        "error": "document_not_found",
                        "document_type": document_type,
                        "message": "Для получения шаблона необходимо указать template_name",
                    }
                for d in data_dirs:
                    p = d / "templates" / template_name
                    if p.exists():
                        return _read_template(p)
                raise FileNotFoundError(f"template {template_name} not found")

            return {
                "error": "document_error",
                "document_type": document_type,
                "message": f"Неизвестный тип документа: {document_type}",
            }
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


# Для обратной совместимости - создаем экземпляр по умолчанию
_get_document_tool = GetDocumentTool()

# Экспортируем для обратной совместимости
TOOL_DEFINITION = _get_document_tool.definition
execute = _get_document_tool.execute
