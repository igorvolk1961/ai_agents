"""Имитатор текущей даты."""
import json
from pathlib import Path
from base_agent import BaseAgent


class DateSimulator(BaseAgent):
    """Агент-имитатор для получения текущей даты из конфигурационного файла."""
    
    def __init__(self, config_path: str = "data/config.json"):
        """
        Инициализация имитатора даты.
        
        Args:
            config_path: Путь к конфигурационному файлу
        """
        super().__init__("DateSimulator")
        self.config_path = Path(config_path)
    
    def process(self) -> str:
        """
        Получить текущую дату из конфигурационного файла.
        
        Returns:
            Текущая дата в виде строки
        """
        self.logger.info(f"Чтение даты из конфигурационного файла: {self.config_path}")
        
        if not self.config_path.exists():
            self.logger.error(f"Конфигурационный файл не найден: {self.config_path}")
            raise FileNotFoundError(f"Конфигурационный файл не найден: {self.config_path}")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        date = config.get("current_date", "")
        self.logger.info(f"Дата успешно получена: {date}")
        
        return date
    
    # def get_date_format(self) -> str:
    #     """
    #     Получить формат даты из конфигурации.
        
    #     Returns:
    #         Формат даты (например, "%Y-%m-%d")
    #     """
    #     if not self.config_path.exists():
    #         return "%Y-%m-%d"
        
    #     with open(self.config_path, 'r', encoding='utf-8') as f:
    #         config = json.load(f)
        
    #     return config.get("date_format", "%Y-%m-%d")

