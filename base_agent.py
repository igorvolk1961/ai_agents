"""Базовый класс для всех агентов в системе."""
from abc import ABC, abstractmethod
from logger import get_logger


class BaseAgent(ABC):
    """Абстрактный базовый класс для всех агентов."""
    
    def __init__(self, name: str):
        """
        Инициализация агента.
        
        Args:
            name: Имя агента для идентификации
        """
        self.name = name
        self.logger = get_logger(name)
        self.logger.info(f"Инициализирован агент: {name}")
    
    @abstractmethod
    def process(self, *args, **kwargs):
        """
        Основной метод обработки задачи агентом.
        
        Должен быть реализован в каждом конкретном агенте.
        
        Returns:
            Результат обработки задачи (зависит от конкретной реализации)
        """
        pass

