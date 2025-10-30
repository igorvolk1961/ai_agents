"""Утилита для сохранения документов."""
import sys
from pathlib import Path
from datetime import datetime

# Добавляем корневую директорию в путь для импорта
sys.path.insert(0, str(Path(__file__).parent.parent))

from logger import get_logger

logger = get_logger("DocumentSaver")


def save_document(document_text: str, filename: str, documents_dir: str = "documents") -> str:
    """
    Сохраняет документ в файл.
    
    Args:
        document_text: Текст документа для сохранения
        filename: Имя файла (без расширения, расширение .txt добавится автоматически)
        documents_dir: Директория для сохранения документов
    
    Returns:
        Путь к сохраненному файлу
    """
    documents_path = Path(documents_dir)
    documents_path.mkdir(exist_ok=True)
    
    # Убедимся, что у файла есть расширение .txt
    if not filename.endswith('.txt'):
        filename = f"{filename}.txt"
    
    # Добавляем timestamp к имени файла для уникальности
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name_without_ext = filename[:-4] if filename.endswith('.txt') else filename
    final_filename = f"{name_without_ext}_{timestamp}.txt"
    
    filepath = documents_path / final_filename
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(document_text)
        
        logger.info(f"Документ сохранен: {filepath}")
        return str(filepath)
    except Exception as e:
        logger.error(f"Ошибка при сохранении документа {filename}: {e}")
        raise

