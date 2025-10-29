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
        self.logger.info(f"Запрос документа типа: {document_type}")
        
        if document_type == "work_schedule":
            result = self.get_work_schedule()
            self.logger.info("План-график работ успешно получен")
            return result
        elif document_type == "regulations":
            result = self.get_regulations()
            self.logger.info("Регламент работ успешно получен")
            return result
        elif document_type == "template":
            template_name = kwargs.get("template_name")
            if not template_name:
                self.logger.error("Не указано имя шаблона")
                raise ValueError("Для получения шаблона необходимо указать template_name")
            result = self.get_template(template_name)
            self.logger.info(f"Шаблон '{template_name}' успешно получен")
            return result
        else:
            self.logger.error(f"Неизвестный тип документа: {document_type}")
            raise ValueError(f"Неизвестный тип документа: {document_type}")
    
    def get_work_schedule(self) -> dict:
        """
        Получить план-график работ.
        
        Returns:
            Словарь с данными план-графика работ
        """
        schedule_path = self.data_dir / "work_schedule.json"
        
        if not schedule_path.exists():
            self.logger.error(f"Файл план-графика не найден: {schedule_path}")
            raise FileNotFoundError(f"Файл план-графика не найден: {schedule_path}")
        
        self.logger.debug(f"Чтение план-графика из: {schedule_path}")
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
            self.logger.error(f"Файл регламента не найден: {regulations_path}")
            raise FileNotFoundError(f"Файл регламента не найден: {regulations_path}")
        
        self.logger.debug(f"Чтение регламента из: {regulations_path}")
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
            self.logger.error(f"Шаблон не найден: {template_path}")
            raise FileNotFoundError(f"Шаблон не найден: {template_path}")
        
        self.logger.debug(f"Чтение шаблона из: {template_path}")
        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()

