"""Tool для сохранения наряда-допуска в файл."""
import sys
from pathlib import Path

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from typing import Dict, Any
from utils.document_saver import save_document
from ai_agents.tools.base_tool import BaseTool


class SaveWorkPermitTool(BaseTool):
    """Tool для сохранения наряда-допуска в файл."""
    
    @property
    def definition(self) -> Dict[str, Any]:
        """Определение tool в формате OpenAI."""
        return {
            "type": "function",
            "function": {
                "name": "save_work_permit",
                "description": "Сохраняет текст наряда-допуска в файл в директории documents.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "document_text": {
                            "type": "string",
                            "description": "Текст наряда-допуска для сохранения"
                        },
                        "filename": {
                            "type": "string",
                            "description": "Имя файла (без расширения .txt, оно добавится автоматически)"
                        }
                    },
                    "required": ["document_text", "filename"]
                }
            }
        }
    
    def execute(self, document_text: str, filename: str) -> str:
        """
        Сохраняет наряд-допуск в файл.
        
        Args:
            document_text: Текст наряда-допуска
            filename: Имя файла (без расширения)
        
        Returns:
            Путь к сохраненному файлу
        """
        return save_document(document_text, filename, documents_dir="documents")


# Для обратной совместимости - создаем экземпляр по умолчанию
_save_work_permit_tool = SaveWorkPermitTool()

# Экспортируем для обратной совместимости
TOOL_DEFINITION = _save_work_permit_tool.definition
execute = _save_work_permit_tool.execute
