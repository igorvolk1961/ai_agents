"""Имитатор RAG системы для получения данных из документов."""
import json
from pathlib import Path
from base_agent import BaseAgent


class RAGSimulator(BaseAgent):
    """Агент-имитатор RAG для получения данных из документов."""
    
    def __init__(self, data_dir: str = "data"):
        """
        Инициализация имитатора RAG.
        
        Args:
            data_dir: Директория с данными
        """
        super().__init__("RAGSimulator")
        self.data_dir = Path(data_dir)
    
    def process(self, document_type: str, **kwargs):
        """
        Получить документ по типу.
        
        Args:
            document_type: Тип документа ("work_schedule", "regulations", "template")
            **kwargs: Дополнительные параметры (для template нужен template_name)
        
        Returns:
            Содержимое документа
        """
        if document_type == "work_schedule":
            return self.get_work_schedule()
        elif document_type == "regulations":
            return self.get_regulations()
        elif document_type == "template":
            template_name = kwargs.get("template_name")
            if not template_name:
                raise ValueError("Для получения шаблона необходимо указать template_name")
            return self.get_template(template_name)
        else:
            raise ValueError(f"Неизвестный тип документа: {document_type}")
    
    def get_work_schedule(self) -> dict:
        """
        Получить план-график работ.
        
        Returns:
            Словарь с данными план-графика работ
        """
        schedule_path = self.data_dir / "work_schedule.json"
        
        if not schedule_path.exists():
            raise FileNotFoundError(f"Файл план-графика не найден: {schedule_path}")
        
        with open(schedule_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_regulations(self) -> dict:
        """
        Получить регламент проведения работ.
        
        Returns:
            Словарь с правилами регламента
        """
        regulations_path = self.data_dir / "regulations.json"
        
        if not regulations_path.exists():
            raise FileNotFoundError(f"Файл регламента не найден: {regulations_path}")
        
        with open(regulations_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_template(self, template_name: str) -> str:
        """
        Получить шаблон документа.
        
        Args:
            template_name: Имя файла шаблона (например, "work_permit.txt")
        
        Returns:
            Содержимое шаблона
        """
        template_path = self.data_dir / "templates" / template_name
        
        if not template_path.exists():
            raise FileNotFoundError(f"Шаблон не найден: {template_path}")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()

