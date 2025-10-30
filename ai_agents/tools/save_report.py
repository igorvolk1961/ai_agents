"""Tool для сохранения докладной записки в файл."""
import sys
from pathlib import Path

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.document_saver import save_document


# Определение функции в формате OpenAI
TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "save_report",
        "description": "Сохраняет текст докладной записки в файл в директории documents.",
        "parameters": {
            "type": "object",
            "properties": {
                "document_text": {
                    "type": "string",
                    "description": "Текст докладной записки для сохранения"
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


def execute(document_text: str, filename: str) -> str:
    """
    Сохраняет докладную записку в файл.
    
    Args:
        document_text: Текст докладной записки
        filename: Имя файла (без расширения)
    
    Returns:
        Путь к сохраненному файлу
    """
    return save_document(document_text, filename, documents_dir="documents")

